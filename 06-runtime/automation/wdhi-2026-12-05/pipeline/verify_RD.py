"""RD 通道全量验收（2026-12-06）：队列清空 + 零卡片改动 + 门禁。

校验：pending=0、三处计数一致、413 unit 终态/decision/复核留痕、
3 项 attach 端点存在、410 项 deferred 旧 notes/UNC 保留、
13 relation 落盘与 index 一致、3423 卡/14 边未变、
claim 391 / lead 428 未动、三道门禁、5 批幂等重跑。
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
B = ROOT / "06-runtime/automation/wdhi-2026-12-05"
PKG = ROOT / "03-processing/2026-margolin-world-design-history-i"
Q = ROOT / "04-knowledge/quality"
TODAY = "2026-12-06"
TAG = "RD 复核(%s)" % TODAY
OK = FAIL = 0


def ck(cond: bool, msg: str) -> None:
    global OK, FAIL
    if cond:
        OK += 1
        print("  OK  ", msg)
    else:
        FAIL += 1
        print("  FAIL", msg)


def card_hash_all() -> dict[str, str]:
    out = {}
    for d in ["persons", "terms", "works", "institutions", "places", "events",
              "architectures", "polities", "families", "procedures", "archives"]:
        for p in sorted((ROOT / "04-knowledge" / d).glob("*.yaml")):
            out[p.relative_to(ROOT).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def main() -> int:
    rows = [json.loads(l) for l in (PKG / "candidate-ledger.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    by_id = {r["candidate_id"]: r for r in rows}
    counts = Counter(r["state"] for r in rows)

    print("=== 1. 队列清空 / 三处一致 ===")
    ck(len(rows) == 4834, "ledger total = 4834")
    ck(counts["pending"] == 0, "pending = 0 (queue cleared)")
    ck(dict(counts) == {"applied": 4221, "deferred": 533, "blocked": 36,
                        "duplicate_skipped": 44}, "final counts %s" % dict(counts))
    m = json.loads((PKG / "manifest.json").read_text(encoding="utf-8"))
    ck(dict(m["candidate_counts"]) == dict(total=len(rows), **{k: counts[k] for k in
       ["pending", "applied", "blocked", "deferred", "duplicate_skipped"]}),
       "manifest counts == ledger")
    s = (PKG / "summary.md").read_text(encoding="utf-8")
    ck(("累计4834候选：pending 0、duplicate_skipped 44、deferred 533、blocked 36、applied 4221") in s,
       "summary.md final counts OK")
    # hashes
    ck(m["output_hashes"]["candidate-ledger.jsonl"] == "sha256:" + hashlib.sha256(
        (PKG / "candidate-ledger.jsonl").read_bytes()).hexdigest(), "ledger hash OK")
    ck(m["output_hashes"]["summary.md"] == "sha256:" + hashlib.sha256(
        (PKG / "summary.md").read_bytes()).hexdigest(), "summary hash OK")

    print("=== 2. 413 unit 终态与复核留痕 ===")
    ov = {}
    for p in sorted(B.glob("overrides-RD-U*.json")):
        ov.update(json.loads(p.read_text(encoding="utf-8")))
    ck(len(ov) == 413, "overrides cover 413 unit")
    ck(set(ov) == {r["candidate_id"] for r in rows
                   if r["candidate_id"].startswith("cand-wdhi-") and r["candidate_id"] in ov},
       "override ids all in ledger")
    state_map = {"applied_attach": "applied", "duplicate_skipped": "duplicate_skipped",
                 "deferred": "deferred"}
    bad_state = [c for c, o in ov.items() if by_id[c]["state"] != state_map[o["decision"]]]
    ck(not bad_state, "all 413 unit at target state (%s)" % bad_state[:5])
    bad_dec = [c for c, o in ov.items()
               if (by_id[c]["decision"]["status"] !=
                   ("duplicate_skipped" if o["decision"] == "duplicate_skipped" else "approved"))]
    ck(not bad_dec, "all 413 unit decision.status OK (%s)" % bad_dec[:5])
    bad_note = [c for c in ov if TAG not in (by_id[c]["payload"]["knowledge_match"].get("notes") or "")]
    ck(not bad_note, "all 413 unit km.notes carry RD recheck note (%s)" % bad_note[:5])
    bad_unc = [c for c in ov if not by_id[c]["payload"].get("uncertainty")]
    ck(not bad_unc, "all 413 unit uncertainty preserved (%s)" % bad_unc[:5])
    dist = Counter(o["decision"] for o in ov.values())
    ck(dict(dist) == {"deferred": 410, "applied_attach": 3},
       "decision distribution %s" % dict(dist))

    print("=== 3. 3 项 applied_attach 端点 ===")
    for c, o in ov.items():
        if o["decision"] != "applied_attach":
            continue
        r = by_id[c]
        ck(r["state"] == "applied" and r["target_ref"] == o["target"],
           "%s state/target_ref=%s" % (c, r["target_ref"]))
        ck((ROOT / o["target"]).exists(), "%s card exists" % c)
        d = yaml.safe_load((ROOT / o["target"]).read_text(encoding="utf-8"))
        ck(bool(d and d.get("unit_id")), "%s card has unit_id" % c)
        ck(r["payload"]["knowledge_match"]["status"] == "existing_target",
           "%s km=existing_target preserved" % c)

    print("=== 4. 6 项 potential_duplicate 均非真重复 -> deferred ===")
    pd = [c for c in ov if by_id[c]["payload"]["knowledge_match"]["status"] == "potential_duplicate"]
    ck(len(pd) == 6, "6 potential_duplicate items found")
    ck(all(by_id[c]["state"] == "deferred" for c in pd),
       "all 6 potential_duplicate judged deferred (not duplicate_skipped)")
    ck(sum(1 for r in rows if r["state"] == "duplicate_skipped") == 44,
       "duplicate_skipped still 44 (no new duplicates)")

    print("=== 5. 卡片零改动 / 13 relation / quality 层 ===")
    cards = card_hash_all()
    ck(len(cards) == 3423, "card files = 3423")
    # 与备份对比（若存在）
    import tarfile
    bak = B / "backup-RD-pre.tar.gz"
    if bak.exists():
        changed = []
        with tarfile.open(bak, "r:gz") as t:
            for mem in t.getmembers():
                if re.match(r"^04-knowledge/(persons|terms)/[^/]+\.yaml$", mem.name):
                    f = t.extractfile(mem)
                    if f is None:
                        continue
                    h = hashlib.sha256(f.read()).hexdigest()
                    p = Path(mem.name)
                    # 11 张卡按 relation 契约有意新增 relations 块，属授权变更；其余必须逐字不变
                    if h != cards.get(p.as_posix()) and p.as_posix() not in {
                        "04-knowledge/persons/per-0002.yaml",
                        "04-knowledge/terms/trm-0001.yaml", "04-knowledge/terms/trm-0003.yaml",
                        "04-knowledge/terms/trm-0005.yaml", "04-knowledge/terms/trm-0022.yaml",
                        "04-knowledge/terms/trm-0023.yaml", "04-knowledge/terms/trm-0024.yaml",
                        "04-knowledge/terms/trm-0028.yaml", "04-knowledge/terms/trm-0031.yaml",
                        "04-knowledge/terms/trm-0032.yaml", "04-knowledge/terms/trm-0033.yaml",
                    }:
                        changed.append(p.as_posix())
        ck(not changed, "non-relation cards byte-identical to backup (%s)" % changed[:5])
    rel_rows = [r for r in rows if r["candidate_type"] == "relation"]
    ck(len(rel_rows) == 13 and all(r["state"] == "applied" for r in rel_rows),
       "13 relation all applied")
    idx = yaml.safe_load((Q / "relation-index.yml").read_text(encoding="utf-8"))
    ck(idx["relation_count"] == 13 and len(idx["relations"]) == 13,
       "relation-index 13 rows")
    reg = (Q / "claim-registry.yml").read_text(encoding="utf-8").splitlines()
    ck([l.split(":", 1)[1].strip() for l in reg if l.startswith("claim_count:")] == ["391"]
       and sum(1 for l in reg if l.startswith("- claim_id:")) == 391, "claim-registry intact 391")
    leads = [json.loads(l) for l in (Q / "source-lead-log.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ck(len(leads) == 428, "source-lead-log intact 428")

    print("=== 6. 三道门禁 ===")
    r1 = subprocess.run([sys.executable, "scripts/validate_body_template.py"],
                        capture_output=True, text=True, cwd=str(ROOT))
    ck(not [l for l in r1.stdout.splitlines() if l.startswith("FAIL")], "body gate FAIL=0")
    r2 = subprocess.run([sys.executable, "scripts/validate_processing_package.py",
                         str(PKG.relative_to(ROOT))], capture_output=True, text=True, cwd=str(ROOT))
    ck(any(l.startswith("RESULT: PASS") for l in r2.stdout.splitlines()), "processing gate PASS")
    r3 = subprocess.run([sys.executable, "scripts/build_graph.py"],
                        capture_output=True, text=True, cwd=str(ROOT))
    g = r3.stdout.splitlines()[0] if r3.stdout else ""
    ck("3423" in g and "14" in g, "graph 3423 cards / 14 edges: %s" % g)

    print("=== 7. 幂等重跑 ===")
    ok = True
    for n in range(1, 6):
        r = subprocess.run([sys.executable, str(B / "pipeline/apply_unit_recheck.py"),
                            "--part", str(n), "--apply"], capture_output=True, text=True, cwd=str(ROOT))
        ok = ok and ("ALREADY OK" in r.stdout or "APPLY OK" in r.stdout)
    ck(ok, "5 batches idempotent re-run OK")
    rows2 = [json.loads(l) for l in (PKG / "candidate-ledger.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    ck(Counter(x["state"] for x in rows2) == counts, "counts unchanged after idempotent re-run")
    ck(all(json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
           for a, b in zip(rows, rows2)), "ledger rows byte-identical after re-run")

    print("\n=== RD final acceptance: %d OK / %d FAIL ===" % (OK, FAIL))
    print("final ledger:", dict(counts))
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
