"""Apply claim/evidence decisions for one AK part (changeset AK).

Flow (mirrors apply_decisions.py):
  1. set decision=approved + state=pending for this part's ids, sync counts
  2. agent_guard check_apply per target (must ALLOW)
  3. full-rebuild claim-registry.yml / source-lead-log.jsonl from the ACCUMULATED
     confirmed set (parts 1..N), so every rerun is idempotent
  4. set final states + target_ref, sync counts
  5. body / processing / graph gates

Suggested types in proposal-AK.jsonl are CLUES only; final values come from
overrides-AK-1..N.json (Agent per-item review).
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
LEDGER = PKG / "candidate-ledger.jsonl"
MANIFEST = PKG / "manifest.json"
SUMMARY = PKG / "summary.md"
GUARD = ROOT / "scripts/agent_guard.py"
REGISTRY = ROOT / "04-knowledge/quality/claim-registry.yml"
LEADLOG = ROOT / "04-knowledge/quality/source-lead-log.jsonl"
PROPOSAL = B / "proposal-AK.jsonl"
TARGET_CLAIM = "04-knowledge/quality/claim-registry.yml"
TARGET_LEAD = "04-knowledge/quality/source-lead-log.jsonl"

NOTICE = "本登记表为源文命题留痕，未经外部核验，不构成已验证断言。verify 链路未启用。"
LEAD_NOTICE = "源文出处线索留痕，非 verify 证据包；未跑外部核验。"
SCOPE = {
    "factual_claim": "basic_fact",
    "interpretive_claim": "interpretive_claim",
    "synthetic_claim": "synthetic_claim",
    "evaluative_claim": "evaluative_claim",
    "contested_claim": "contested_claim",
    "historiographic_claim": "historiographic_claim",
}
DECISION = {
    "status": "approved",
    "reason": "Agent 逐条语义裁决（changeset AK：claim_type / lead_kind）",
    "decided_by": "Agent",
    "decided_at": "2026-12-05",
}


def sha(p: Path) -> str:
    return "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()


def sync_counts(rows: list[dict], manifest: dict) -> dict:
    counts = Counter(r["state"] for r in rows)
    manifest["candidate_counts"].update({
        "total": len(rows),
        **{k: counts.get(k, 0) for k in ["pending", "applied", "blocked", "deferred", "duplicate_skipped"]},
    })
    t = SUMMARY.read_text(encoding="utf-8")
    pattern = r"累计\s*\d+\s*候选[:：]\s*pending \d+、duplicate_skipped \d+、deferred \d+、blocked \d+、applied \d+"
    new = (f'累计{len(rows)}候选：pending {counts.get("pending",0)}、duplicate_skipped {counts.get("duplicate_skipped",0)}、'
           f'deferred {counts.get("deferred",0)}、blocked {counts.get("blocked",0)}、applied {counts.get("applied",0)}')
    t, _ = re.subn(pattern, new, t)
    SUMMARY.write_text(t, encoding="utf-8", newline="\n")
    manifest["output_hashes"]["candidate-ledger.jsonl"] = sha(LEDGER)
    manifest["output_hashes"]["summary.md"] = sha(SUMMARY)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return manifest["candidate_counts"]


def doc_id_from(locator: str | None) -> str | None:
    s = (locator or "").replace("\\", "/")
    if "02-sources/" in s:
        return s.split("02-sources/", 1)[1].split("/")[0]
    return None


def load_ids(part: int) -> list[str]:
    return [l.strip() for l in (B / ("ids-AK-%d.txt" % part)).read_text(encoding="utf-8").splitlines() if l.strip()]


def load_overrides(part: int) -> dict:
    merged = {}
    for n in range(1, part + 1):
        p = B / ("overrides-AK-%d.json" % n)
        if p.exists():
            merged.update(json.loads(p.read_text(encoding="utf-8")))
    return merged


def build_entries(confirmed: list[str], overrides: dict, by_id: dict):
    claims, leads = [], []
    for cid in confirmed:
        d = by_id[cid]
        ov = overrides.get(cid, {})
        if ov.get("state_target", "applied") != "applied":
            continue
        prov = []
        for p in d["provenance"]:
            prov.append({
                "citation": p.get("citation"),
                "locator": p.get("locator"),
                "quote": p.get("quote"),
                "paraphrase": p.get("paraphrase"),
                "evidence_ref": p.get("evidence_ref"),
            })
        src = {
            "doc_id": doc_id_from(d["locator"]),
            "locator": d["locator"],
            "source_block_refs": d["source_block_refs"],
            "semantic_unit_refs": d["semantic_unit_refs"],
        }
        if d["candidate_type"] == "claim":
            t = ov.get("claim_type") or d["suggested_type"]
            assert t in SCOPE, "%s: bad claim_type %r" % (cid, t)
            claims.append({
                "claim_id": "",  # assigned below
                "candidate_id": cid,
                "claim_type": t,
                "scope": SCOPE[t],
                "statement_zh": d["statement_zh"],
                "statement_en": None,
                "source": src,
                "provenance": prov,
                "uncertainty": d["uncertainty"],
                "evidence_status": "source_backed",
                "notes": ov.get("note") or "源文无英文原文，本项目不外部核验。",
                "supports": [],
                "supported_by": [],
            })
        else:
            k = ov.get("lead_kind") or d["suggested_kind"]
            leads.append({
                "lead_id": "",  # assigned below
                "candidate_id": cid,
                "kind": k,
                "statement_zh": d["statement_zh"],
                "locator": d["locator"],
                "related_unit_refs": ov.get("related_unit_refs", []),
                "uncertainty": d["uncertainty"],
                "notice": LEAD_NOTICE,
                "state": "applied",
            })
    for i, c in enumerate(claims, 1):
        c["claim_id"] = "clm-%04d" % i
    for i, l in enumerate(leads, 1):
        l["lead_id"] = "sll-%04d" % i
    return claims, leads


def render(claims, leads, dry_run: bool):
    import yaml
    doc = {
        "version": 1,
        "authority": "source-backed claim log (intake stage)",
        "notice": NOTICE,
        "claim_count": len(claims),
        "claims": claims,
    }
    reg_text = yaml.safe_dump(doc, allow_unicode=True, sort_keys=False, default_flow_style=False)
    lead_text = "\n".join(json.dumps(l, ensure_ascii=False) for l in leads) + ("\n" if leads else "")
    if dry_run:
        (B / "render-AK-preview.yml").write_text(reg_text, encoding="utf-8", newline="\n")
        if leads:
            (B / "render-AK-preview-leads.jsonl").write_text(lead_text, encoding="utf-8", newline="\n")
        print("dry-run: preview written, nothing committed")
        return
    REGISTRY.write_text(reg_text, encoding="utf-8", newline="\n")
    if leads:
        LEADLOG.write_text(lead_text, encoding="utf-8", newline="\n")
    print("registry: claim_count=%d | lead log: %d rows" % (len(claims), len(leads)))


def run_guard(ids: list[str], target: str) -> bool:
    if not ids:
        return True
    lst = B / "guard-ids-AK-tmp.txt"
    lst.write_text("\n".join(ids) + "\n", encoding="utf-8", newline="\n")
    cmd = [sys.executable, str(GUARD), "check", "--action", "apply",
           "--candidate-list", str(lst), "--target", target, "--json"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
    try:
        out = json.loads(r.stdout)
    except Exception:
        print("guard parse failed:", r.stdout, r.stderr)
        return False
    print("guard[%s]: %s (%d ids)" % (target.split("/")[-1], "ALLOW" if out["allowed"] else "DENY", len(ids)))
    if not out["allowed"]:
        for x in out["reasons"]:
            print("   -", x)
    return out["allowed"]


def gates():
    r1 = subprocess.run([sys.executable, "scripts/validate_body_template.py"], capture_output=True, text=True, cwd=str(ROOT))
    fails = [l for l in r1.stdout.splitlines() if l.startswith("FAIL")]
    r2 = subprocess.run([sys.executable, "scripts/validate_processing_package.py", str(PKG.relative_to(ROOT))],
                        capture_output=True, text=True, cwd=str(ROOT))
    res = next((l for l in r2.stdout.splitlines() if l.startswith("RESULT")), "RESULT: ?")
    r3 = subprocess.run([sys.executable, "scripts/build_graph.py"], capture_output=True, text=True, cwd=str(ROOT))
    graph = r3.stdout.splitlines()[0] if r3.stdout else "?"
    print("body FAIL=%d | %s | %s" % (len(fails), res, graph))
    return len(fails) == 0 and res.startswith("RESULT: PASS") and bool(graph)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, required=True)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    part = args.part

    proposal = [json.loads(l) for l in PROPOSAL.read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {d["candidate_id"]: d for d in proposal}
    overrides = load_overrides(part)
    confirmed = []
    for n in range(1, part + 1):
        confirmed += load_ids(n)
    claims, leads = build_entries(confirmed, overrides, by_id)
    print("part %d: confirmed=%d | applied claims=%d leads=%d | overrides=%d"
          % (part, len(confirmed), len(claims), len(leads), len(overrides)))

    if args.dry_run:
        render(claims, leads, True)
        return 0

    ids = load_ids(part)
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    ledger_by_id = {r["candidate_id"]: r for r in rows}
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))

    # idempotency
    def target_state(cid):
        return overrides.get(cid, {}).get("state_target", "applied")
    if all(ledger_by_id[c]["state"] == target_state(c) for c in ids):
        print("idempotent: all %d ids already at target state; rebuilding + gates only" % len(ids))
        sync_counts(rows, manifest)
        render(claims, leads, False)
        ok = gates()
        return 0 if ok else 1

    # Step 1: approved + pending
    for cid in ids:
        ledger_by_id[cid]["decision"] = dict(DECISION)
        ledger_by_id[cid]["state"] = "pending"
    LEDGER.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8", newline="\n")
    sync_counts(rows, manifest)

    # Step 2: guard
    c_ids = [c for c in ids if by_id[c]["candidate_type"] == "claim" and target_state(c) == "applied"]
    l_ids = [c for c in ids if by_id[c]["candidate_type"] == "evidence" and target_state(c) == "applied"]
    if not (run_guard(c_ids, TARGET_CLAIM) and run_guard(l_ids, TARGET_LEAD)):
        print("ABORT: guard DENY, ledger left at pending/approved (recoverable)")
        return 2

    # Step 3: full rebuild
    render(claims, leads, False)

    # Step 4: final states
    for cid in ids:
        r = ledger_by_id[cid]
        r["state"] = target_state(cid)
        r["target_ref"] = TARGET_CLAIM if by_id[cid]["candidate_type"] == "claim" else TARGET_LEAD
    LEDGER.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8", newline="\n")
    final = sync_counts(rows, manifest)
    print("ledger:", dict(final))

    # Step 5: gates
    return 0 if gates() else 1


if __name__ == "__main__":
    raise SystemExit(main())
