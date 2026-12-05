#!/usr/bin/env python3
"""Mechanical gate for a compact-v4 processing package.

Usage:
    python scripts/validate_processing_package.py 03-processing/<doc-id>
    python scripts/validate_processing_package.py <path> --json
    python scripts/validate_processing_package.py <path> --skip-images

The gate checks source fingerprints, scope, line/block coverage, candidate
closure, bidirectional references, manifest counters, output hashes and the
honesty fields in manifest/summary. It does NOT perform semantic acceptance;
that still requires an Agent decision recorded in manifest.semantic_acceptance.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = [
    "manifest.json",
    "source-map.jsonl",
    "semantic-units.jsonl",
    "candidate-ledger.jsonl",
    "summary.md",
]
CLOSED_STATES = {"pending", "applied", "blocked", "deferred", "duplicate_skipped"}
KM_STATUSES = {
    "novel",
    "existing_target",
    "potential_duplicate",
    "potential_conflict",
    "undetermined",
}
CANDIDATE_TYPES = {"unit", "claim", "evidence", "relation", "structure"}
KNOWN_TYPES = {
    "person", "family", "institution", "place", "polity", "civilization",
    "architecture", "archive", "work", "publication", "term", "procedure", "event",
}
ACCEPTANCE_FIELDS = {
    "reread_status", "reviewer_kind", "reviewer_id", "reviewed_at",
    "source_version", "omission_count", "acceptance_boundary",
}


def sha256(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path.name}:{lineno}: invalid JSON: {exc}") from exc
    return rows


class Report:
    def __init__(self, package: Path) -> None:
        self.package = package
        self.ok: list[str] = []
        self.warnings: list[str] = []
        self.errors: list[str] = []

    def ok_(self, message: str) -> None:
        self.ok.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def error(self, message: str) -> None:
        self.errors.append(message)

    def as_dict(self) -> dict[str, Any]:
        return {
            "package": str(self.package),
            "status": "PASS" if not self.errors else "FAIL",
            "ok": self.ok,
            "warnings": self.warnings,
            "errors": self.errors,
        }

    def print(self) -> None:
        print(f"PACKAGE: {self.package}")
        print(f"RESULT: {'PASS' if not self.errors else 'FAIL'} "
              f"(ok={len(self.ok)}, warn={len(self.warnings)}, error={len(self.errors)})")
        for section, label in ((self.ok, "OK"), (self.warnings, "WARN"), (self.errors, "ERROR")):
            if not section:
                continue
            print(f"{label}:")
            for item in section:
                print(f"  - {item}")


def resolve_package(raw: str | None) -> Path:
    if raw:
        candidate = Path(raw)
        return candidate if candidate.is_absolute() else ROOT / candidate
    default = ROOT / "03-processing/2026-margolin-world-design-history-i"
    return default


def asset_bytes(asset: dict[str, Any], mode: str) -> bytes:
    path = ROOT / asset["path"]
    raw = path.read_bytes()
    if mode == "text_crlf_to_lf_v1":
        return raw.replace(b"\r\n", b"\n")
    if mode in {"raw", "binary_v1"}:
        return raw
    raise ValueError(f"unknown fingerprint_mode: {mode}")


def validate_manifest_shape(manifest: dict[str, Any], rep: Report) -> None:
    required = [
        "doc_id", "processing_profile", "fingerprint_mode", "source_assets",
        "processing_scope", "input_fingerprint", "input_fingerprint_serialization",
        "registration", "coverage", "semantic_acceptance", "candidate_counts",
        "output_hashes",
    ]
    missing = [k for k in required if k not in manifest]
    if missing:
        rep.error(f"manifest missing keys: {', '.join(missing)}")
    else:
        rep.ok_(f"manifest shape OK ({len(required)} required keys)")


def validate_sources(manifest: dict[str, Any], rep: Report) -> None:
    mode = manifest.get("fingerprint_mode")
    assets = manifest.get("source_assets", [])
    if not assets:
        rep.error("source_assets is empty")
        return
    bad_hash: list[str] = []
    bad_raw_hash: list[str] = []
    bad_size: list[str] = []
    bad_lines: list[str] = []
    for asset in assets:
        path_str = asset.get("path", "")
        path = ROOT / path_str
        if not path.exists():
            rep.error(f"missing source asset: {path_str}")
            continue
        try:
            data = asset_bytes(asset, mode)
        except ValueError as exc:
            rep.error(str(exc))
            return
        if sha256(data) != asset.get("sha256"):
            bad_hash.append(path_str)
        if "raw_sha256" in asset:
            if sha256(path.read_bytes()) != asset["raw_sha256"]:
                bad_raw_hash.append(path_str)
        if "bytes" in asset and len(path.read_bytes()) != asset["bytes"]:
            bad_size.append(path_str)
        if "line_count" in asset:
            actual_lines = len(data.decode("utf-8").splitlines())
            if actual_lines != asset["line_count"]:
                bad_lines.append(f"{path_str}: {actual_lines} vs {asset['line_count']}")
    if bad_hash:
        rep.error(f"source fingerprint mismatch ({len(bad_hash)}): {bad_hash[:5]}")
    if bad_raw_hash:
        rep.error(f"raw_sha256 mismatch ({len(bad_raw_hash)}): {bad_raw_hash[:5]}")
    if bad_size:
        rep.error(f"bytes mismatch ({len(bad_size)}): {bad_size[:5]}")
    if bad_lines:
        rep.error(f"line_count mismatch ({len(bad_lines)}): {bad_lines[:5]}")
    if not (bad_hash or bad_raw_hash or bad_size or bad_lines):
        rep.ok_(f"source fingerprints and asset metadata OK ({len(assets)} assets)")

    fp_items = [
        {"path": a["path"], "sha256": a["sha256"]}
        for a in assets if "path" in a and "sha256" in a
    ]
    fp_items.sort(key=lambda x: x["path"])
    expected_fp = sha256(json.dumps(
        {"fingerprint_mode": mode, "assets": fp_items},
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8"))
    if expected_fp != manifest.get("input_fingerprint"):
        rep.error("input_fingerprint mismatch")
    else:
        rep.ok_("input_fingerprint OK")

    scope = manifest.get("processing_scope", {}).get("assets", [])
    asset_paths = {a.get("path") for a in assets}
    outside = [p for p in scope if p not in asset_paths]
    if outside:
        rep.error(f"processing_scope.assets outside source_assets: {outside[:5]}")
    else:
        rep.ok_(f"processing_scope subset OK ({len(scope)} assets)")

    reg = manifest.get("registration", {})
    expected_reg = {
        "files_total": len(assets),
        "files_copied": sum(1 for a in assets if a.get("registration") == "copied"),
        "files_reused": sum(
            1 for a in assets
            if a.get("registration") in {"reused", "reused_existing"}
        ),
        "hash_verified": len(assets),
    }
    reg_bad = {k: (reg.get(k), v) for k, v in expected_reg.items() if reg.get(k) != v}
    if reg_bad:
        rep.error(f"registration counters mismatch: {reg_bad}")
    else:
        rep.ok_("registration counters OK")


def validate_coverage(
    manifest: dict[str, Any], blocks: list[dict[str, Any]],
    units: list[dict[str, Any]], rep: Report,
) -> None:
    cov = manifest.get("coverage", {})
    block_ids = [b.get("block_id") for b in blocks]
    if len(block_ids) != len(set(block_ids)):
        rep.error("duplicate block_id in source-map.jsonl")
    else:
        rep.ok_(f"block_id uniqueness OK ({len(blocks)} blocks)")

    by_file: dict[str, list[tuple[int, int]]] = collections.defaultdict(list)
    line_counts = {a.get("path"): a.get("line_count", 0) for a in manifest.get("source_assets", [])}
    span_errors: list[str] = []
    for b in blocks:
        source = b.get("source_file")
        start, end = b.get("line_start"), b.get("line_end")
        if source not in line_counts:
            span_errors.append(f"{b.get('block_id')}: unknown source {source}")
            continue
        if not isinstance(start, int) or not isinstance(end, int) or start < 1 or end < start:
            span_errors.append(f"{b.get('block_id')}: bad span {start}-{end}")
            continue
        if end > line_counts[source]:
            span_errors.append(f"{b.get('block_id')}: span beyond line_count {end}>{line_counts[source]}")
            continue
        by_file[source].append((start, end))
    for source, total in line_counts.items():
        spans = sorted(by_file.get(source, []))
        cursor = 1
        for start, end in spans:
            if start > cursor:
                span_errors.append(f"gap in {source}: {cursor}-{start - 1}")
            elif start < cursor:
                span_errors.append(f"overlap in {source}: {start}-{end}")
            cursor = max(cursor, end + 1)
        if cursor - 1 != total:
            span_errors.append(f"line end mismatch in {source}: {cursor - 1} vs {total}")
    if span_errors:
        rep.error(f"source span coverage errors ({len(span_errors)}): {span_errors[:5]}")
    else:
        rep.ok_(f"source span coverage OK ({len(line_counts)} assets)")

    read_blocks = sum(1 for b in blocks if b.get("read_status") == "read")
    reviewed = sum(1 for b in blocks if b.get("candidate_review_status") == "reviewed")
    unread = len(blocks) - read_blocks
    no_review = len(blocks) - reviewed
    read_lines = sum(end - start + 1 for spans in by_file.values() for start, end in spans)
    total_lines = sum(line_counts.values())
    files_read = sum(
        1 for source, total in line_counts.items()
        if sorted(by_file.get(source, [])) and read_lines >= total
    )
    # Compute per-file read coverage instead of a global sum shortcut.
    files_read = 0
    for source, total in line_counts.items():
        spans = sorted(by_file.get(source, []))
        if not spans:
            continue
        covered = 0
        cursor = 1
        complete = True
        for start, end in spans:
            if start > cursor:
                complete = False
                break
            covered += end - max(start, cursor) + 1
            cursor = max(cursor, end + 1)
        if complete and cursor - 1 == total:
            files_read += 1

    expected_cov = {
        "source_blocks_total": len(blocks),
        "source_blocks_mapped": len(blocks),
        "source_blocks_reviewed": reviewed,
        "unread_blocks": unread,
        "blocks_without_candidate_review": no_review,
        "source_lines_total": total_lines,
        "source_lines_read": read_lines,
        "source_lines_unread": total_lines - read_lines,
        "files_read": files_read,
        "files_total": len(line_counts),
    }
    cov_bad = {k: (cov.get(k), v) for k, v in expected_cov.items() if cov.get(k) != v}
    if cov_bad:
        rep.error(f"coverage counters mismatch: {cov_bad}")
    else:
        rep.ok_(f"coverage counters OK ({read_lines}/{total_lines} lines, {reviewed}/{len(blocks)} blocks reviewed)")

    unit_ids = [u.get("semantic_unit_id") for u in units]
    if len(unit_ids) != len(set(unit_ids)):
        rep.error("duplicate semantic_unit_id in semantic-units.jsonl")
    if len(units) != len(blocks):
        rep.warn(f"semantic unit count {len(units)} differs from block count {len(blocks)}")

    status_allowed = {"read", "unread", "excluded"}
    bad_read = sorted({b.get("read_status") for b in blocks} - status_allowed)
    if bad_read:
        rep.error(f"unexpected read_status values: {bad_read}")
    review_allowed = {"reviewed", "pending", "excluded"}
    bad_review = sorted({b.get("candidate_review_status") for b in blocks} - review_allowed)
    if bad_review:
        rep.error(f"unexpected candidate_review_status values: {bad_review}")


def validate_references(
    blocks: list[dict[str, Any]], units: list[dict[str, Any]],
    ledger: list[dict[str, Any]], rep: Report,
) -> None:
    block_map = {b.get("block_id"): b for b in blocks}
    unit_map = {u.get("semantic_unit_id"): u for u in units}
    candidate_ids = [c.get("candidate_id") for c in ledger]
    candidate_set = set(candidate_ids)
    if len(candidate_ids) != len(candidate_set):
        rep.error("duplicate candidate_id in candidate-ledger.jsonl")
    else:
        rep.ok_(f"candidate_id uniqueness OK ({len(ledger)} candidates)")

    errors: list[str] = []
    for b in blocks:
        for ref in b.get("candidate_refs", []) or []:
            if ref not in candidate_set:
                errors.append(f"{b.get('block_id')}: dangling candidate ref {ref}")
        for ref in b.get("semantic_unit_refs", []) or []:
            if ref not in unit_map:
                errors.append(f"{b.get('block_id')}: dangling semantic unit ref {ref}")
        if not b.get("candidate_refs") and not b.get("no_candidate_reason"):
            errors.append(f"{b.get('block_id')}: no candidate refs and no no_candidate_reason")
        if not b.get("semantic_unit_refs"):
            errors.append(f"{b.get('block_id')}: no semantic unit refs")
    for u in units:
        for ref in u.get("source_block_refs", []) or []:
            if ref not in block_map:
                errors.append(f"{u.get('semantic_unit_id')}: dangling block ref {ref}")
    for c in ledger:
        payload = c.get("payload", {}) or {}
        for ref in payload.get("source_block_refs", []) or []:
            if ref not in block_map:
                errors.append(f"{c.get('candidate_id')}: dangling block ref {ref}")
        for ref in payload.get("semantic_unit_refs", []) or []:
            if ref not in unit_map:
                errors.append(f"{c.get('candidate_id')}: dangling semantic unit ref {ref}")
    if errors:
        rep.error(f"reference closure errors ({len(errors)}): {errors[:5]}")
    else:
        rep.ok_("bidirectional references OK")

    bad_status = sorted({
        str((c.get("payload", {}).get("knowledge_match") or {}).get("status"))
        for c in ledger
    } - KM_STATUSES)
    if bad_status:
        rep.error(f"unexpected knowledge_match.status values: {bad_status}")
    else:
        rep.ok_("knowledge_match.status values OK")

    bad_type = sorted({c.get("candidate_type") for c in ledger} - CANDIDATE_TYPES)
    if bad_type:
        rep.error(f"unexpected candidate_type values: {bad_type}")
    else:
        rep.ok_("candidate_type values OK")

    bad_unit_type = sorted({
        str((c.get("payload", {}).get("unit_type")))
        for c in ledger
        if c.get("payload", {}).get("unit_type") is not None
    } - KNOWN_TYPES)
    if bad_unit_type:
        rep.error(f"unexpected payload.unit_type values: {bad_unit_type}")


def validate_candidate_counts(
    manifest: dict[str, Any], ledger: list[dict[str, Any]], rep: Report,
) -> None:
    counts = collections.Counter(c.get("state") for c in ledger)
    bad_state = sorted(set(counts) - CLOSED_STATES)
    if bad_state:
        rep.error(f"candidate state outside closed five values: {bad_state}")
    declared = manifest.get("candidate_counts", {})
    expected = {
        "total": len(ledger),
        "pending": counts.get("pending", 0),
        "applied": counts.get("applied", 0),
        "blocked": counts.get("blocked", 0),
        "deferred": counts.get("deferred", 0),
        "duplicate_skipped": counts.get("duplicate_skipped", 0),
    }
    mismatches = {k: (declared.get(k), v) for k, v in expected.items() if declared.get(k) != v}
    if mismatches:
        rep.error(f"candidate_counts mismatch: {mismatches}")
    else:
        rep.ok_(f"candidate_counts OK: {dict(counts)}")

    decisions = collections.Counter(
        str((c.get("decision") or {}).get("status")) for c in ledger
    )
    unknown_decisions = sorted(set(decisions) - CLOSED_STATES - {"approved"})
    if unknown_decisions:
        rep.error(f"decision.status values outside allowed set: {unknown_decisions}")
    applied = counts.get("applied", 0)
    if applied > 0 and not manifest.get("semantic_acceptance"):
        rep.error("applied candidates exist while semantic_acceptance is null")
    if manifest.get("status") == "completed" and not manifest.get("semantic_acceptance"):
        rep.error("manifest status is completed while semantic_acceptance is null")


def validate_semantic_acceptance(manifest: dict[str, Any], rep: Report) -> None:
    acc = manifest.get("semantic_acceptance")
    if acc is None:
        rep.warn("semantic_acceptance is null: mechanical gate only; package status must remain running")
        return
    if not isinstance(acc, dict):
        rep.error("semantic_acceptance must be an object or null")
        return
    missing = sorted(ACCEPTANCE_FIELDS - set(acc))
    if missing:
        rep.error(f"semantic_acceptance missing fields: {missing}")
    if acc.get("reread_status") not in {"accepted", "accepted_with_findings"}:
        rep.error("semantic_acceptance.reread_status must be accepted or accepted_with_findings")
    if acc.get("reread_status") == "accepted" and acc.get("omission_count") != 0:
        rep.error("accepted reread_status requires omission_count = 0")
    if acc.get("reviewer_kind") != "agent":
        rep.error("semantic_acceptance.reviewer_kind must be 'agent'")
    if not acc.get("acceptance_boundary"):
        rep.error("semantic_acceptance.acceptance_boundary is empty")
    if not missing:
        rep.ok_("semantic_acceptance shape OK")


def validate_output_hashes(package: Path, manifest: dict[str, Any], rep: Report) -> None:
    hashes = manifest.get("output_hashes", {})
    if not hashes:
        rep.error("output_hashes is empty")
        return
    bad: list[str] = []
    for name, expected in hashes.items():
        path = package / name
        if not path.exists():
            bad.append(f"{name}: missing")
        elif sha256(path.read_bytes()) != expected:
            bad.append(f"{name}: hash mismatch")
    if bad:
        rep.error(f"output hash errors: {bad}")
    else:
        rep.ok_(f"output_hashes OK ({len(hashes)} files)")


def validate_summary(package: Path, ledger: list[dict[str, Any]], rep: Report) -> None:
    path = package / "summary.md"
    if not path.exists():
        rep.error("summary.md missing")
        return
    text = path.read_text(encoding="utf-8")
    counts = collections.Counter(c.get("state") for c in ledger)
    matches = re.findall(
        r"累计\s*(\d+)\s*候选.*?pending\s*(\d+).*?duplicate_skipped\s*(\d+).*?"
        r"deferred\s*(\d+).*?blocked\s*(\d+).*?applied\s*(\d+)",
        text, flags=re.S,
    )
    if matches:
        total, pending, dup, deferred, blocked, applied = map(int, matches[-1])
        expected = (
            len(ledger), counts.get("pending", 0), counts.get("duplicate_skipped", 0),
            counts.get("deferred", 0), counts.get("blocked", 0), counts.get("applied", 0),
        )
        if (total, pending, dup, deferred, blocked, applied) != expected:
            rep.error(f"summary.md final candidate counts mismatch: got {(total, pending, dup, deferred, blocked, applied)}, expected {expected}")
        else:
            rep.ok_("summary.md final candidate counts OK")
    else:
        rep.warn("summary.md final candidate count line not found")

    stale_phrases = [
        ("正式候选构造、逐对象去重/冲突筛查、类型化写回与语义验收均未完成", "candidate review marked unfinished"),
        ("validate_processing_package.py不存在", "claims validate_processing_package.py missing"),
        ("agent_guard.py仍缺失", "claims agent_guard.py missing"),
        ("agent_guard.py 尚未创建", "claims agent_guard.py not created"),
    ]
    for phrase, label in stale_phrases:
        if phrase in text:
            rep.warn(f"summary.md stale phrase: {label}")


def validate_images(manifest: dict[str, Any], rep: Report) -> None:
    entries = manifest.get("supplementary_visual_review", []) or []
    if not entries:
        rep.ok_("no supplementary image hashes declared")
        return
    missing: list[str] = []
    bad_hash: list[str] = []
    for entry in entries:
        image_path = Path(entry.get("image_path", ""))
        if not image_path.exists():
            missing.append(str(image_path))
            continue
        expected = entry.get("sha256") or entry.get("raw_sha256")
        if expected and sha256(image_path.read_bytes()) != expected:
            bad_hash.append(str(image_path))
    if missing:
        rep.error(f"declared images missing ({len(missing)}): {missing[:5]}")
    if bad_hash:
        rep.error(f"declared image hash mismatch ({len(bad_hash)}): {bad_hash[:5]}")
    if not missing and not bad_hash:
        rep.ok_(f"supplementary image hashes OK ({len(entries)} entries)")


def run(package: Path, skip_images: bool = False) -> Report:
    rep = Report(package)
    if not package.is_dir():
        rep.error(f"package directory not found: {package}")
        return rep
    missing_files = [name for name in REQUIRED_FILES if not (package / name).is_file()]
    if missing_files:
        rep.error(f"required files missing: {missing_files}")
        return rep
    rep.ok_(f"required files present ({len(REQUIRED_FILES)})")

    try:
        manifest = load_json(package / "manifest.json")
        blocks = load_jsonl(package / "source-map.jsonl")
        units = load_jsonl(package / "semantic-units.jsonl")
        ledger = load_jsonl(package / "candidate-ledger.jsonl")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        rep.error(f"failed to load package artifacts: {exc}")
        return rep

    validate_manifest_shape(manifest, rep)
    validate_sources(manifest, rep)
    validate_coverage(manifest, blocks, units, rep)
    validate_references(blocks, units, ledger, rep)
    validate_candidate_counts(manifest, ledger, rep)
    validate_semantic_acceptance(manifest, rep)
    validate_output_hashes(package, manifest, rep)
    validate_summary(package, ledger, rep)
    if not skip_images:
        validate_images(manifest, rep)
    else:
        rep.warn("image hash checks skipped by --skip-images")
    return rep


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", nargs="?", help="processing package path")
    parser.add_argument("--json", action="store_true", help="emit JSON report")
    parser.add_argument("--skip-images", action="store_true", help="skip supplementary image hash checks")
    args = parser.parse_args(argv)

    package = resolve_package(args.package)
    report = run(package, skip_images=args.skip_images)
    if args.json:
        print(json.dumps(report.as_dict(), ensure_ascii=False, indent=2))
    else:
        report.print()
    return 1 if report.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
