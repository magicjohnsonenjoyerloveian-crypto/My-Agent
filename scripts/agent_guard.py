#!/usr/bin/env python3
"""Agent action guard for My-Agent.

Two surfaces:

1. `classify --command "..."` applies .agents/settings.json allow/confirm/deny
   patterns. Exit codes: allow=0, confirm=10, deny=2.
2. `check --package ... --action apply|edit|inspect` applies the repository
   gates to a concrete write-back/edit request. It never mutates files.

Exit codes for `check`: allow=0, deny=2.

The guard deliberately refuses to manufacture approval. A typed write-back
needs a real semantic acceptance record, an explicitly approved candidate
decision, a defined type contract, and a target path compatible with
04-knowledge/types.yaml.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_processing_package import resolve_package, run as validate_package  # noqa: E402

SETTINGS = ROOT / ".agents/settings.json"
TYPES_FILE = ROOT / "04-knowledge/types.yaml"
RELATIONS_FILE = (
    ROOT / ".agents/skills/01-intake/ingest/references/relation-types.yml"
)
PROTECTED_PATHS = [
    "02-sources/",
    "04-knowledge/_quarantine/",
    ".agents/skills/01-intake/ingest/references/body-template.md",
    ".agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md",
    "01-domain/00-naming-and-envelope.md",
    "04-knowledge/types.yaml",
]
CLOSED_STATES = {"pending", "applied", "blocked", "deferred", "duplicate_skipped"}
BLOCKED_KM = {"undetermined", "potential_conflict"}


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path} did not parse to a mapping")
    return data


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


def pattern_to_regex(pattern: str) -> re.Pattern[str]:
    inner = pattern
    if inner.startswith("Bash(") and inner.endswith(")"):
        inner = inner[5:-1]
    escaped = re.escape(inner).replace(r"\*", ".*")
    return re.compile(r"^" + escaped + r"$")


def classify_command(command: str) -> tuple[str, list[str]]:
    if not SETTINGS.exists():
        return "DENY", [f"settings file missing: {SETTINGS}"]
    policy = load_json(SETTINGS).get("permissions", {})
    raw = command.strip()
    variants = {raw}
    for prefix in ("python3 ", "python "):
        if raw.startswith(prefix):
            variants.add(raw[len(prefix):])
    for level in ("deny", "confirm", "allow"):
        for pattern in policy.get(level, []):
            regex = pattern_to_regex(pattern)
            if any(regex.match(v) for v in variants):
                notes = [f"matched {level} policy: {pattern}"]
                if level == "confirm":
                    notes.append("command requires explicit user confirmation")
                return level.upper(), notes
    return "CONFIRM", ["no policy match; treat as requiring explicit user confirmation"]


def type_registry() -> dict[str, dict[str, Any]]:
    data = load_yaml(TYPES_FILE)
    return {t["name"]: t for t in data.get("types", [])}


def relation_registry() -> dict[str, Any]:
    return load_yaml(RELATIONS_FILE)


def read_candidate_ids(path: Path | None) -> list[str]:
    if path is None:
        return []
    ids: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        if value.startswith("{"):
            obj = json.loads(value)
            value = str(obj.get("candidate_id", ""))
        if value:
            ids.append(value)
    return ids


def check_target(target: str | None, type_info: dict[str, Any] | None) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    if not target:
        return False, ["typed write-back requires an explicit --target path"]
    rel = Path(target)
    if rel.is_absolute():
        try:
            rel = rel.resolve().relative_to(ROOT.resolve())
        except ValueError:
            return False, [f"target outside repository: {target}"]
    rel_str = rel.as_posix()
    for protected in PROTECTED_PATHS:
        if rel_str == protected.rstrip("/") or rel_str.startswith(protected):
            return False, [f"target is protected: {rel_str}"]
    if not rel_str.startswith("04-knowledge/"):
        reasons.append(f"target is outside 04-knowledge/: {rel_str}")
    if type_info:
        expected_dir = "04-knowledge/" + type_info.get("dir", "").rstrip("/")
        if not rel_str.startswith(expected_dir + "/"):
            reasons.append(f"target dir does not match type dir {expected_dir}")
        prefix = type_info.get("prefix")
        if prefix and not rel.name.startswith(f"{prefix}-"):
            reasons.append(f"filename must start with '{prefix}-'")
        if rel.suffix != ".yaml":
            reasons.append(f"knowledge unit files must be .yaml, got {rel.suffix or 'no suffix'}")
    return not reasons, reasons


def check_apply(
    package: Path,
    candidate_ids: list[str],
    unit_type: str | None,
    target: str | None,
    skip_images: bool,
) -> tuple[bool, list[str], list[str]]:
    allowed = True
    reasons: list[str] = []
    warnings: list[str] = []

    report = validate_package(package, skip_images=skip_images)
    for error in report.errors:
        allowed = False
        reasons.append(f"package gate: {error}")
    warnings.extend(f"package warning: {w}" for w in report.warnings)

    manifest_path = package / "manifest.json"
    ledger_path = package / "candidate-ledger.jsonl"
    if not manifest_path.exists() or not ledger_path.exists():
        return False, ["manifest or candidate ledger missing"], warnings
    manifest = load_json(manifest_path)
    if manifest.get("semantic_acceptance") is None:
        allowed = False
        reasons.append("semantic_acceptance is null; stage A semantic acceptance not recorded")
    if manifest.get("status") != "completed":
        allowed = False
        reasons.append(f"package status is {manifest.get('status')!r}, not 'completed'")

    ledger = load_jsonl(ledger_path)
    by_id = {c.get("candidate_id"): c for c in ledger}
    if not candidate_ids:
        return False, ["explicit --candidate-id or --candidate-list is required; bulk apply is blocked"], warnings

    types = type_registry()
    relations = relation_registry()
    controlled_relations = set(relations.get("types", []))
    inverse = relations.get("inverse", {}) or {}

    for cand_id in candidate_ids:
        candidate = by_id.get(cand_id)
        if candidate is None:
            allowed = False
            reasons.append(f"unknown candidate: {cand_id}")
            continue
        state = candidate.get("state")
        if state != "pending":
            allowed = False
            reasons.append(f"{cand_id}: state is {state!r}, expected 'pending'")
        decision_status = (candidate.get("decision") or {}).get("status")
        if decision_status != "approved":
            allowed = False
            reasons.append(f"{cand_id}: decision.status is {decision_status!r}, expected 'approved'")
        km_status = (candidate.get("payload", {}).get("knowledge_match") or {}).get("status")
        if km_status in BLOCKED_KM:
            allowed = False
            reasons.append(f"{cand_id}: knowledge_match.status={km_status}; route to verify/reconcile")
        provenance = candidate.get("payload", {}).get("provenance", []) or []
        if not any(p.get("quote") or p.get("paraphrase") for p in provenance):
            allowed = False
            reasons.append(f"{cand_id}: no provenance entry with quote/paraphrase")

        candidate_type = candidate.get("candidate_type")
        payload_type = candidate.get("payload", {}).get("unit_type")
        effective_type = unit_type or payload_type
        type_info: dict[str, Any] | None = None
        if candidate_type == "unit":
            if not effective_type:
                allowed = False
                reasons.append(f"{cand_id}: unit type missing")
            elif effective_type not in types:
                allowed = False
                reasons.append(f"{cand_id}: type {effective_type!r} not registered in types.yaml")
            else:
                type_info = types[effective_type]
                if type_info.get("fields") != "defined":
                    allowed = False
                    reasons.append(
                        f"{cand_id}: type {effective_type!r} has fields={type_info.get('fields')!r}; "
                        "field contract is not defined"
                    )
                ok_target, target_reasons = check_target(target, type_info)
                if not ok_target:
                    allowed = False
                    reasons.extend(f"{cand_id}: {r}" for r in target_reasons)
        elif candidate_type == "relation":
            rtype = (candidate.get("payload", {}).get("relation_type")
                     or candidate.get("target_ref"))
            if rtype not in controlled_relations:
                allowed = False
                reasons.append(f"{cand_id}: relation_type {rtype!r} outside controlled vocabulary")
            if not candidate.get("payload", {}).get("evidence_ref") and not candidate.get("evidence_refs"):
                allowed = False
                reasons.append(f"{cand_id}: relation has no evidence_ref/claim_id binding")
            expected_inverse = inverse.get(rtype)
            if expected_inverse and candidate.get("payload", {}).get("inverse_relation_type") not in (None, expected_inverse):
                allowed = False
                reasons.append(f"{cand_id}: inverse_relation_type must be {expected_inverse!r}")
        elif candidate_type in {"claim", "evidence"}:
            ok_target, target_reasons = check_target(target, None)
            if not ok_target:
                allowed = False
                reasons.extend(f"{cand_id}: {r}" for r in target_reasons)
        else:
            allowed = False
            reasons.append(f"{cand_id}: unsupported candidate_type {candidate_type!r}")

    if len(candidate_ids) > 1:
        warnings.append("multi-candidate apply requested; verify batch size <=100 and per-batch backup")
    return allowed, reasons, warnings


def check_edit(target: str | None) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    if not target:
        return False, ["edit check requires --target"]
    rel = Path(target)
    if rel.is_absolute():
        try:
            rel = rel.resolve().relative_to(ROOT.resolve())
        except ValueError:
            return False, [f"target outside repository: {target}"]
    rel_str = rel.as_posix()
    for protected in PROTECTED_PATHS:
        if rel_str == protected.rstrip("/") or rel_str.startswith(protected):
            reasons.append(f"target is protected by guard policy: {rel_str}")
    return not reasons, reasons


def print_result(kind: str, allowed: bool, reasons: list[str], warnings: list[str]) -> None:
    verdict = "ALLOW" if allowed else "DENY"
    print(f"{kind}: {verdict}")
    if reasons:
        print("REASONS:")
        for item in reasons:
            print(f"  - {item}")
    if warnings:
        print("WARNINGS:")
        for item in warnings:
            print(f"  - {item}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)

    classify = sub.add_parser("classify", help="classify a command by settings.json policy")
    classify.add_argument("--command", required=True)
    classify.add_argument("--json", action="store_true")

    check = sub.add_parser("check", help="check a concrete apply/edit/inspect request")
    check.add_argument("--package")
    check.add_argument("--action", choices=["inspect", "apply", "edit"], default="inspect")
    check.add_argument("--candidate-id", action="append", default=[])
    check.add_argument("--candidate-list", type=Path)
    check.add_argument("--unit-type")
    check.add_argument("--target")
    check.add_argument("--skip-images", action="store_true")
    check.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)

    if args.mode == "classify":
        level, notes = classify_command(args.command)
        if args.json:
            print(json.dumps({"command": args.command, "decision": level, "notes": notes}, ensure_ascii=False, indent=2))
        else:
            print(f"CLASSIFY: {level}")
            for note in notes:
                print(f"  - {note}")
        return {"ALLOW": 0, "CONFIRM": 10, "DENY": 2}[level]

    package = resolve_package(args.package)
    warnings: list[str] = []
    if args.action == "apply":
        ids = list(args.candidate_id)
        if args.candidate_list:
            ids.extend(read_candidate_ids(args.candidate_list))
        allowed, reasons, warnings = check_apply(
            package, ids, args.unit_type, args.target, args.skip_images
        )
    elif args.action == "edit":
        allowed, reasons = check_edit(args.target)
        report = validate_package(package, skip_images=args.skip_images)
        warnings.extend(f"package warning: {w}" for w in report.warnings)
        if report.errors:
            allowed = False
            reasons.extend(f"package gate: {e}" for e in report.errors)
    else:
        report = validate_package(package, skip_images=args.skip_images)
        allowed = not report.errors
        reasons = list(report.errors)
        warnings = list(report.warnings)

    if args.json:
        print(json.dumps({
            "action": args.action,
            "package": str(package),
            "allowed": allowed,
            "reasons": reasons,
            "warnings": warnings,
        }, ensure_ascii=False, indent=2))
    else:
        print_result(f"CHECK[{args.action}]", allowed, reasons, warnings)
    return 0 if allowed else 2


if __name__ == "__main__":
    raise SystemExit(main())
