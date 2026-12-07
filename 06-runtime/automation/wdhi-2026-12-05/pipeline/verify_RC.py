"""RC evidence 通道验收（16 项 → 精确解析修正为 17 项）。

校验：账本/manifest/summary 三处一致、408 项 RC evidence 全部 applied+approved+
target_ref、220 项 undetermined 的 km 复核留痕、source-lead-log.jsonl 428 行的
id 唯一 / kind 合法 / notice 统一 / statement 非空 / AK-CE 基线 20 行逐字保留、
claim-registry 391 条未受改动、三道门禁。
"""
import collections
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
Q = ROOT / "04-knowledge/quality"
LEDGER = PKG / "candidate-ledger.jsonl"

ok, bad = [], []


def ck(cond, msg):
    (ok if cond else bad).append(msg)


def main():
    rows = [json.loads(l) for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip()]
    byid = {r["candidate_id"]: r for r in rows}
    st = collections.Counter(r["state"] for r in rows)
    ck(dict(st) == {"pending": 426, "applied": 4205, "blocked": 36,
                     "deferred": 123, "duplicate_skipped": 44}, "ledger states %s" % dict(st))

    man = json.loads((PKG / "manifest.json").read_text(encoding="utf-8"))
    ck(man["candidate_counts"] == dict(total=4834, pending=426, applied=4205,
                                       blocked=36, deferred=123, duplicate_skipped=44),
       "manifest candidate_counts == ledger")
    sm = (PKG / "summary.md").read_text(encoding="utf-8")
    ck("pending 426、duplicate_skipped 44、deferred 123、blocked 36、applied 4205" in sm,
       "summary.md count line == ledger")

    # 408 RC evidence
    allids = []
    for n in range(1, 5):
        allids += [l.strip() for l in (B / ("ids-RC-%d.txt" % n)).read_text(encoding="utf-8").splitlines() if l.strip()]
    allids += [l.strip() for l in (B / "ids-RC-5-evidence.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
    ck(len(allids) == 408 and len(set(allids)) == 408, "408 unique RC evidence ids")
    ck(all(byid[c]["state"] == "applied" for c in allids), "all RC evidence state=applied")
    ck(all((byid[c].get("decision") or {}).get("status") == "approved" for c in allids),
       "all RC evidence decision.status=approved")
    ck(all(byid[c].get("target_ref") == "04-knowledge/quality/source-lead-log.jsonl" for c in allids),
       "all RC evidence target_ref = source-lead-log.jsonl")
    rc = [c for c in allids if "RC 复核(2026-12-06)" in ((byid[c]["payload"].get("knowledge_match") or {}).get("notes") or "")]
    ck(len(rc) == 220, "220 undetermined km-rechecked with retained note (got %d)" % len(rc))

    # lead log
    leads = [json.loads(l) for l in (Q / "source-lead-log.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ck(len(leads) == 428, "lead rows = 428 (baseline 20 + RC 408), got %d" % len(leads))
    ck(len({l["lead_id"] for l in leads}) == 428, "lead_id unique")
    ck(len({l["candidate_id"] for l in leads}) == 428, "candidate_id unique")
    ck(all(l["kind"] in {"bibliographic_hint", "source_claim", "basic_fact"} for l in leads), "kind in controlled vocab")
    ck(all(l["notice"] == "源文出处线索留痕，非 verify 证据包；未跑外部核验。" for l in leads), "notice fixed")
    ck(all(l["state"] == "applied" for l in leads), "lead state=applied")
    ck(all((l.get("statement_zh") or "").strip() for l in leads), "all statement_zh non-empty (ledger原文)")
    base = [json.loads(l) for l in (B / "source-lead-log-AKCE-baseline.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ck(leads[:20] == base, "AK-CE baseline 20 rows preserved verbatim")

    # claim-registry 未被 RC 通道改动：精确按行解析
    reg_lines = (Q / "claim-registry.yml").read_text(encoding="utf-8").splitlines()
    cc = [l.split(":", 1)[1].strip() for l in reg_lines if l.startswith("claim_count:")]
    n_claim = sum(1 for l in reg_lines if l.startswith("- claim_id:"))
    ck(cc == ["391"] and n_claim == 391, "claim-registry intact: claim_count=%s, claims=%d" % (cc, n_claim))

    # 三道门禁
    g = []
    r1 = subprocess.run([sys.executable, "scripts/validate_body_template.py"], capture_output=True, text=True, cwd=str(ROOT))
    g.append(("body", not [l for l in r1.stdout.splitlines() if l.startswith("FAIL")]))
    r2 = subprocess.run([sys.executable, "scripts/validate_processing_package.py", str(PKG.relative_to(ROOT))],
                        capture_output=True, text=True, cwd=str(ROOT))
    g.append(("processing", any(l.startswith("RESULT: PASS") for l in r2.stdout.splitlines())))
    r3 = subprocess.run([sys.executable, "scripts/build_graph.py"], capture_output=True, text=True, cwd=str(ROOT))
    g.append(("graph", bool(r3.stdout.splitlines()) and "3423" in r3.stdout.splitlines()[0]))
    for name, passed in g:
        ck(passed, "gate %s PASS" % name)

    print("=== RC evidence acceptance: %d OK / %d FAIL ===" % (len(ok), len(bad)))
    for m in bad:
        print("  FAIL:", m)
    print("lead kinds:", dict(collections.Counter(l["kind"] for l in leads)))
    print("ledger    :", dict(st))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
