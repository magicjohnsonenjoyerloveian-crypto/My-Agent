"""RD relation 通道验收脚本（2026-12-06）。

校验：账本 13 项 applied+approved+target_ref、三处计数一致、
relation-index.yml 投影形状与受控词表、11 张源卡 relations 块与投影一致、
端点存在、3423 卡/14 边未变、claim/lead 层未动、三道门禁、幂等。
"""
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[4]
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
Q = ROOT / "04-knowledge/quality"
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
TARGET = "04-knowledge/quality/relation-index.yml"
VOCAB = ROOT / ".agents/skills/01-intake/ingest/references/relation-types.yml"
REPORT = []

OK = FAIL = 0


def ck(cond: bool, msg: str) -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print("  OK  ", msg)
    else:
        FAIL += 1
        print("  FAIL", msg)
    REPORT.append(("OK" if cond else "FAIL", msg))


def read_cards() -> dict[str, dict]:
    out = {}
    for p in sorted((ROOT / "04-knowledge").glob("*/*.yaml")):
        try:
            d = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("unit_id"):
            out[d["unit_id"]] = {"path": p.relative_to(ROOT).as_posix(), "doc": d}
    return out


def main() -> int:
    rows = [json.loads(l) for l in (PKG / "candidate-ledger.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rels = [r for r in rows if r["candidate_type"] == "relation"]
    counts = Counter(r["state"] for r in rows)
    types, inverse = (lambda d: (set(d["types"]), dict(d.get("inverse", {}) or {})))(
        yaml.safe_load(VOCAB.read_text(encoding="utf-8")))

    print("=== 1. ledger ===")
    ck(len(rels) == 13, "relation candidates = 13")
    ck(all(r["state"] == "applied" for r in rels), "all 13 relation state=applied")
    ck(all((r.get("decision") or {}).get("status") == "approved" for r in rels),
       "all 13 decision.status=approved")
    ck(all(r.get("target_ref") == TARGET for r in rels), "all 13 target_ref=relation-index.yml")
    ck(len({r["candidate_id"] for r in rels}) == 13, "relation candidate_id unique")

    m = json.loads((PKG / "manifest.json").read_text(encoding="utf-8"))
    ck(dict(m["candidate_counts"]) == dict(total=len(rows), pending=counts["pending"],
                                          applied=counts["applied"], blocked=counts["blocked"],
                                          deferred=counts["deferred"],
                                          duplicate_skipped=counts["duplicate_skipped"]),
       "manifest counts == ledger (%s)" % dict(counts))
    s = (PKG / "summary.md").read_text(encoding="utf-8")
    ck(("累计%d候选：pending %d、duplicate_skipped %d、deferred %d、blocked %d、applied %d"
        % (len(rows), counts["pending"], counts["duplicate_skipped"],
           counts["deferred"], counts["blocked"], counts["applied"])) in s,
       "summary.md final counts OK")

    print("=== 2. relation-index.yml ===")
    idx = yaml.safe_load((Q / "relation-index.yml").read_text(encoding="utf-8"))
    ck(idx["version"] == 1, "index version=1")
    ck("R2 projection" in idx["authority"] and "source of truth" in idx["authority"],
       "index declares rebuildable projection, not fact source")
    ck(idx["relation_count"] == 13 and len(idx["relations"]) == 13,
       "relation_count=13 == relations[] length")
    ck(idx["derived_edge_count"] == 7 and len(idx["derived_edges"]) == 7,
       "derived_edge_count=7 == derived_edges[] length")
    ck(len({x["candidate_id"] for x in idx["relations"]}) == 13, "index candidate_id unique")
    ck(all(x["relation_type"] in types for x in idx["relations"]), "all relation_type in controlled vocabulary")
    ck(all(x["state"] == "applied" for x in idx["relations"]), "all index rows state=applied")
    ck(all(x.get("derived") is True for x in idx["derived_edges"]), "derived edges flagged derived=true")
    bad_inv = [x["candidate_id"] for x in idx["relations"]
               if inverse.get(x["relation_type"]) and x.get("inverse_relation_type") not in (None, inverse[x["relation_type"]])]
    ck(not bad_inv, "inverse_relation_type matches relation-types.yml (%s)" % bad_inv)

    print("=== 3. cards / endpoints ===")
    cards = read_cards()
    for x in idx["relations"]:
        ck(x["source_ref"] in cards, "source endpoint %s exists" % x["source_ref"])
        ck(x["target_ref"] in cards, "target endpoint %s exists" % x["target_ref"])
    by_src = {}
    for x in idx["relations"]:
        by_src.setdefault(x["source_path"], []).append(x)
    ck(len(by_src) == 11, "11 source cards carry relations")
    ck(len(cards) == 3424, "card count 3423 + 1 quarantine = 3424 (unchanged)")
    for path, expected in sorted(by_src.items()):
        d = yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))
        items = d.get("relations") or []
        ck(len(items) == len(expected), "%s relations count=%d" % (path, len(items)))
        for it in items:
            ck(it["relation_type"] in types, "%s relation_type %s controlled" % (path, it["relation_type"]))
            ck(bool(it.get("evidence_ref")), "%s evidence_ref bound" % path)
            ck(it["target"] in cards, "%s target %s exists" % (path, it["target"]))

    print("=== 4. untouched layers ===")
    reg = (Q / "claim-registry.yml").read_text(encoding="utf-8").splitlines()
    cc = [l.split(":", 1)[1].strip() for l in reg if l.startswith("claim_count:")]
    n_claim = sum(1 for l in reg if l.startswith("- claim_id:"))
    ck(cc == ["391"] and n_claim == 391, "claim-registry intact: 391")
    leads = [json.loads(l) for l in (Q / "source-lead-log.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ck(len(leads) == 428, "source-lead-log intact: 428 rows")

    print("=== 5. gates + idempotency ===")
    r1 = subprocess.run([sys.executable, "scripts/validate_body_template.py"],
                        capture_output=True, text=True, cwd=str(ROOT))
    fails = [l for l in r1.stdout.splitlines() if l.startswith("FAIL")]
    ck(not fails, "body gate FAIL=0")
    r2 = subprocess.run([sys.executable, "scripts/validate_processing_package.py",
                         str(PKG.relative_to(ROOT))], capture_output=True, text=True, cwd=str(ROOT))
    ck(any(l.startswith("RESULT: PASS") for l in r2.stdout.splitlines()), "processing gate PASS")
    r3 = subprocess.run([sys.executable, "scripts/build_graph.py"],
                        capture_output=True, text=True, cwd=str(ROOT))
    g = r3.stdout.splitlines()[0] if r3.stdout else ""
    ck("3423" in g and "14" in g, "graph unchanged: 3423 cards / 14 edges -> %s" % g)
    r4 = subprocess.run([sys.executable, str(B / "pipeline/apply_relations.py"), "--dry-run"],
                        capture_output=True, text=True, cwd=str(ROOT))
    ck("cards to change=0" in r4.stdout, "apply_relations.py dry-run idempotent (0 changes)")

    print("\n=== RD relation acceptance: %d OK / %d FAIL ===" % (OK, FAIL))
    print("ledger:", dict(counts))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
