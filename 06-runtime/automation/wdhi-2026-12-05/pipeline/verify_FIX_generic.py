#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收：通用名词书卡共现误连修复（A 类 11 张 + 世纪）。"""
import json
import pathlib
import collections
import importlib.util

ROOT = pathlib.Path(__file__).resolve().parents[4]
GD = ROOT / "05-outputs/graph/force/graph-data.json"
BAK = ROOT / "06-runtime/automation/wdhi-2026-12-05/backup-force-graph-A/graph-data.json"
STRICT = {
    "wrk-0458", "wrk-0032", "wrk-0379", "wrk-0979", "wrk-0160", "wrk-0701",
    "wrk-0551", "wrk-0762", "wrk-0926", "wrk-0774", "wrk-0764", "wrk-0759",
}
ok = fail = 0


def ck(cond, msg):
    global ok, fail
    if cond:
        ok += 1
        print("  OK  ", msg)
    else:
        fail += 1
        print("  FAIL", msg)


def cokeys(d):
    return {(e["s"], e["t"], e["k"]) for e in d["edges"]}


def main():
    new = json.loads(GD.read_text(encoding="utf-8"))
    old = json.loads(BAK.read_text(encoding="utf-8"))
    o, n = cokeys(old), cokeys(new)
    removed, added = o - n, n - o

    print("=== 通用名词书卡共现修复验收 ===")
    ck(bool(removed), "检测到删除边 %d 条" % len(removed))
    ck(not added, "零新增边（新增 %d）" % len(added))
    bad = [(a, b, k) for a, b, k in removed if a not in STRICT and b not in STRICT]
    ck(not bad, "删除边全部涉及受控书卡（例外 %d）" % len(bad))

    # 11 张新书卡边数大幅下降
    def deg(d):
        c = collections.Counter()
        for e in d["edges"]:
            if e["k"] == "co":
                c[e["s"]] += e["w"]
                c[e["t"]] += e["w"]
        return c
    do, dn = deg(old), deg(new)
    new11 = STRICT - {"wrk-0458"}
    ck(all(do[u] > dn[u] for u in new11), "11 张新书卡边数全部下降")
    ck(sum(do[u] - dn[u] for u in new11) >= 1300, "11 张书卡合计删除权重 >=1300")

    # C/D 类及术语卡不受影响
    for uid in ("wrk-0028", "trm-0025", "ach-0023", "wrk-0291", "wrk-0388"):
        ck(do[uid] == dn[uid], "%s 边数不变 (%d)" % (uid, dn[uid]))

    # 规则单测
    spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    ck(m.name_allowed("家具", "一套家具", 2, {"wrk-0032"}) is False, "家具·普通名词被拦")
    ck(m.name_allowed("家具", "《家具》", 1, {"wrk-0032"}) is True, "家具·书名保留")
    ck(m.name_allowed("城市", "大城市", 1, {"wrk-0979"}) is False, "城市·普通名词被拦")
    ck(m.name_allowed("工业设计", "玻璃工业设计", 3, {"wrk-0028", "trm-0062"}) is True, "混合label放行")
    ck(m.name_allowed("玻璃", "玻璃制品", 0, {"trm-0025"}) is True, "术语卡放行")

    # 三份产物一致 + 账本未动
    js = (GD.parent / "graph-data.js").read_text(encoding="utf-8")
    import re
    mm = re.search(r"window\.__KG__=(\{.*\});?\s*$", js, re.S)
    ck(bool(mm) and len(json.loads(mm.group(1))["edges"]) == len(new["edges"]), "json/js 边数一致")
    rows = [json.loads(l) for l in (ROOT / "03-processing/2026-margolin-world-design-history-i/candidate-ledger.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    c = collections.Counter(r["state"] for r in rows)
    ck(c["applied"] == 4221 and c["deferred"] == 533 and c["pending"] == 0, "账本未动 (applied 4221/deferred 533/pending 0)")
    cards = list((ROOT / "04-knowledge").glob("*/*.yaml"))
    ck(len(cards) == 3424, "卡片数 3424 未动")

    print("\n=== FIX-generic acceptance: %d OK / %d FAIL ===" % (ok, fail))


if __name__ == "__main__":
    main()
