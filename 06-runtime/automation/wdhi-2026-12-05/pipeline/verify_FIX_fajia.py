#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收：法家/书法家共现误连修复。

对比 backup-force-graph-fajia/graph/graph-data.json（修复前）与当前
05-outputs/graph/force/graph-data.json（修复后），断言：
1. 节点集合与节点静态属性零变化；
2. 只删边、不增边；删除 54 条且全部涉及 trm-0076；
3. trm-0076 保留的共现边恰好是秦朝/儒家/道家 3 条真实法家学派关系；
4. 其余所有边（含权重）逐字不变；
5. match_ids 单测：书法家内部拦截、法家本义放行、STRICT_BOOKS 规则未回退；
6. 三份图谱产物（json/js/html）meta 计数一致。
"""
import importlib.util
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
OLD = ROOT / "06-runtime/automation/wdhi-2026-12-05/backup-force-graph-fajia/graph/graph-data.json"
NEW = ROOT / "05-outputs/graph/force/graph-data.json"
OUT = ROOT / "05-outputs/graph/force"

ok = fail = 0


def check(cond, msg):
    global ok, fail
    if cond:
        ok += 1
        print("  OK   " + msg)
    else:
        fail += 1
        print("  FAIL " + msg)


def edge_key(e):
    return (tuple(sorted((e["s"], e["t"]))), e["k"], e.get("p"))


def main():
    old = json.loads(OLD.read_text(encoding="utf-8"))
    new = json.loads(NEW.read_text(encoding="utf-8"))

    print("=== 1. 节点零变化 ===")
    on = {n["id"]: n for n in old["nodes"]}
    nn = {n["id"]: n for n in new["nodes"]}
    check(len(on) == len(nn) == 3423, "节点数 3423 保持不变（old=%d new=%d）" % (len(on), len(nn)))
    check(set(on) == set(nn), "节点 id 集合完全一致")
    static = ("label", "type", "chapter", "summary", "alt", "ev", "ver", "cit", "file", "chapters")
    diff = [uid for uid in on if uid in nn and any(on[uid].get(k) != nn[uid].get(k) for k in static)]
    check(not diff, "节点静态属性零变化（差异 %d 张）" % len(diff))

    print("\n=== 2. 边差集：只删不增 ===")
    oe = {edge_key(e): e for e in old["edges"]}
    ne = {edge_key(e): e for e in new["edges"]}
    removed = set(oe) - set(ne)
    added = set(ne) - set(oe)
    check(len(removed) == 54, "删除 54 条边（实际 %d）" % len(removed))
    check(not added, "新增 0 条边（实际 %d）" % len(added))
    check(all("trm-0076" in k[0] for k in removed), "删除边全部涉及 trm-0076")
    check(all(oe[k]["k"] == "co" for k in removed), "删除边全部是共现边")

    print("\n=== 3. 法家剩余边 ===")
    remain = [e for e in new["edges"] if "trm-0076" in (e["s"], e["t"])]
    ids = sorted(e["t"] if e["s"] == "trm-0076" else e["s"] for e in remain)
    check(ids == ["pol-0001", "trm-0074", "trm-0075"], "仅保留秦朝/儒家/道家 3 条：%s" % ids)
    check(all(e["k"] == "co" for e in remain), "保留边均为共现边")

    print("\n=== 4. 其余边权重零变化 ===")
    changed = []
    for k in set(oe) & set(ne):
        if oe[k].get("w") != ne[k].get("w"):
            changed.append(k)
    check(not changed, "共有边权重零变化（差异 %d 条）" % len(changed))
    check(old["meta"]["co_count"] - new["meta"]["co_count"] == 54, "共现边计数 10047 → 9993")
    check(old["meta"]["edge_count"] - new["meta"]["edge_count"] == 54, "总边数 10092 → 10038")
    check(new["meta"]["card_count"] == 3423, "卡片计数仍为 3423")

    print("\n=== 5. match_ids 单测 ===")
    spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
    bfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bfg)
    T = {"trm-0076"}
    B = {"wrk-0458"}
    cases = [
        ("法家", "战国时有儒家、道家、法家，认为严刑", 10, T, "法家本义（学派并列）放行"),
        ("法家", "书法家王羲之", 1, set(), "「书法家」内部拦截"),
        ("法家", "书法家、法家学者", 1, set(), "书法家拦截"),
        ("法家", "书法家、法家学者", 4, T, "同句法家本义仍放行"),
        ("法家", "著名书法家", 3, set(), "句尾书法家拦截"),
        ("法家", "法家思想", 0, T, "「法家思想」放行"),
        ("世纪", "《世纪》", 1, B, "STRICT_BOOKS 书名号仍放行"),
        ("世纪", "公元前10世纪", 5, set(), "STRICT_BOOKS 年份仍拦截"),
    ]
    for nm, text, i, exp, desc in cases:
        got = bfg.match_ids(nm, text, i, T if nm == "法家" else B)
        check(text.startswith(nm, i) and got == exp, "%s → %s" % (desc, sorted(got)))

    print("\n=== 6. 三份产物一致 ===")
    js = (OUT / "graph-data.js").read_text(encoding="utf-8")
    html = (OUT / "index.html").read_text(encoding="utf-8")
    payload = json.dumps(new, ensure_ascii=False, separators=(",", ":"))
    check(js == "window.__KG__=" + payload.replace("</", "<\\/") + ";\n", "graph-data.js 与 json 一致")
    check(payload.replace("</", "<\\/") in html, "index.html 内嵌快照与 json 一致")

    print("\n=== 合计 %d OK / %d FAIL ===" % (ok, fail))
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
