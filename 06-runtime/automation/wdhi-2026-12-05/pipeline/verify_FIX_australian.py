#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收：《澳大利亚人》报的两阶段修复。

阶段1（ALT_TRAPS）：屏蔽别名 Australian，删 4 条普通形容词误命中边（10031→10027）。
阶段2（STRICT_BOOKS）：label「澳大利亚人」按书名号收紧，删 6 条歧义边（10027→10021）。

对比 backup-force-graph-australian/graph（阶段1前，10031 边）与当前：
1. 节点 3423 张零变化；
2. 只删边 10 条、零新增；删除边恰为两阶段预期集合、全为 co 边；
3. wrk-0548 最终仅保留 wrk-0549 一条真实共现；
4. 共有边权重零变化；meta 10031→10021 / 9993→9976；
5. 单测：别名屏蔽、书名号边界、既有 SUBSTRING_TRAPS 与 STRICT_BOOKS 规则不回退；
6. 三份产物一致；04-knowledge 零改动（外部 git 校验）。
"""
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
OLD = ROOT / "06-runtime/automation/wdhi-2026-12-05/backup-force-graph-australian/graph/graph-data.json"
NEW = ROOT / "05-outputs/graph/force/graph-data.json"
OUT = ROOT / "05-outputs/graph/force"

# 阶段1：Australian 别名误命中（4 条）
STAGE1 = {
    ("ins-0251", "wrk-0548"),  # Australian Glass Company
    ("wrk-0547", "wrk-0548"),  # Australian Art
    ("per-0922", "wrk-0548"),  # Australian Art（同段）
    ("wrk-0548", "wrk-0682"),  # Australian Exhibitions
}
# 阶段2：label「澳大利亚人」歧义（6 条）
STAGE2 = {
    ("per-0893", "wrk-0548"),  # 澳大利亚人弗兰克（指人）
    ("per-0894", "wrk-0548"),  # 同上
    ("per-0912", "wrk-0548"),  # 澳大利亚人口（切词）
    ("wrk-0548", "wrk-0579"),  # 《澳大利亚人生活中的…》书名片段
    ("wrk-0548", "wrk-0583"),  # 同上
    ("wrk-0548", "wrk-0588"),  # 同上
}
EXPECTED_REMOVED = STAGE1 | STAGE2

ok = fail = 0


def check(cond, msg):
    global ok, fail
    if cond:
        ok += 1
        print("  OK   " + msg)
    else:
        fail += 1
        print("  FAIL " + msg)


def ek(e):
    return tuple(sorted((e["s"], e["t"])))


def main():
    old = json.loads(OLD.read_text(encoding="utf-8"))
    new = json.loads(NEW.read_text(encoding="utf-8"))

    print("=== 1. 节点零变化 ===")
    on = {n["id"]: n for n in old["nodes"]}
    nn = {n["id"]: n for n in new["nodes"]}
    check(len(on) == len(nn) == 3423, "节点数 3423（old=%d new=%d）" % (len(on), len(nn)))
    check(set(on) == set(nn), "节点 id 集合完全一致")
    static = ("label", "type", "chapter", "summary", "alt", "ev", "ver", "cit", "file", "chapters")
    diff = [u for u in on if u in nn and any(on[u].get(k) != nn[u].get(k) for k in static)]
    check(not diff, "节点静态属性零变化（差异 %d 张）" % len(diff))

    print("\n=== 2. 边差集（两阶段共 10 条）===")
    oe = {ek(e): e for e in old["edges"]}
    ne = {ek(e): e for e in new["edges"]}
    removed = set(oe) - set(ne)
    added = set(ne) - set(oe)
    check(len(removed) == 10, "删除 10 条边（实际 %d）" % len(removed))
    check(not added, "新增 0 条边（实际 %d）" % len(added))
    check(removed == EXPECTED_REMOVED, "删除边恰为预期（+%s -%s）" % (
        sorted(removed - EXPECTED_REMOVED), sorted(EXPECTED_REMOVED - removed)))
    check(len(removed & STAGE1) == 4 and len(removed & STAGE2) == 6,
          "阶段1=4条 / 阶段2=6条")
    check(all(oe[k]["k"] == "co" for k in removed), "删除边全部为共现边")

    print("\n=== 3. wrk-0548 最终只剩真实边 ===")
    keep = [e for e in new["edges"] if e["k"] == "co" and "wrk-0548" in (e["s"], e["t"])]
    keep_ids = sorted(e["t"] if e["s"] == "wrk-0548" else e["s"] for e in keep)
    check(keep_ids == ["wrk-0549"], "仅保留 Sydney Herald 真实提及：%s" % keep_ids)

    print("\n=== 4. 权重与计数 ===")
    changed = [k for k in set(oe) & set(ne) if oe[k].get("w") != ne[k].get("w")]
    check(not changed, "共有边权重零变化（差异 %d 条）" % len(changed))
    check(old["meta"]["edge_count"] - new["meta"]["edge_count"] == 10, "总边 10031 → 10021")
    check(old["meta"]["co_count"] - new["meta"]["co_count"] == 10, "共现 9993 → 9976")
    check(new["meta"]["card_count"] == 3423, "卡片计数仍为 3423")

    print("\n=== 5. 规则单测 ===")
    spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
    bfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bfg)
    A = {"wrk-0548"}
    K = {"trm-0472"}
    F = {"trm-0076"}
    B = {"wrk-0458"}
    # 别名黑名单：建索引时 Australian 不为该卡加入 name2ids
    check("Australian" in bfg.ALT_TRAPS.get("wrk-0548", ()), "ALT_TRAPS 含 Australian")
    # 书名号收紧：wrk-0548 已入 STRICT_BOOKS
    check("wrk-0548" in bfg.STRICT_BOOKS, "wrk-0548 已入 STRICT_BOOKS")
    cases = [
        ("澳大利亚人", "1824年，《澳大利亚人》(Australian）出现", A, A, "书名号内报名放行"),
        ("澳大利亚人", "一位澳大利亚人弗兰克", A, set(), "指人用法拦截"),
        ("澳大利亚人", "澳大利亚人口稀少", A, set(), "切词用法拦截"),
        ("澳大利亚人", "《澳大利亚人生活中的维勒威", A, set(), "书名片段拦截"),
        ("柯达", "斯柯达厂", K, set(), "斯柯达规则未回退"),
        ("柯达", "伊士曼柯达公司", K, K, "柯达真实用法未回退"),
        ("法家", "书法家王羲之", F, set(), "法家规则未回退"),
        ("世纪", "《世纪》", B, B, "世纪书名号规则未回退"),
    ]
    for nm, text, ids, exp, desc in cases:
        i = text.find(nm)
        got = bfg.match_ids(nm, text, i, ids)
        check(i >= 0 and got == exp, "%s → %s" % (desc, sorted(got)))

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
