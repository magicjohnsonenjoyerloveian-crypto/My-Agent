#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收：柯达/斯柯达、图拉/福图拉共现误连修复。

对比 backup-force-graph-kodak-tula/graph/graph-data.json（修复前，法家已修）
与当前 graph-data.json，断言：
1. 节点 3423 张、id 集合与静态属性零变化；
2. 只删边 7 条、零新增；删除边恰为两份清单（柯达 2 + 图拉 5），且全为 co 边；
3. trm-0472 保留 3 条真实边、plc-0089 保留 10 条真实边；
4. 共有边权重零变化；meta 计数 10038→10031 / 9993→9986；
5. match_ids 单测：斯柯达/福图拉内部拦截，柯达/图拉真实用法放行，既有规则不回退；
6. 三份产物一致；04-knowledge 零改动（外部 git 校验）。
"""
import importlib.util
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[4]
OLD = ROOT / "06-runtime/automation/wdhi-2026-12-05/backup-force-graph-kodak-tula/graph/graph-data.json"
NEW = ROOT / "05-outputs/graph/force/graph-data.json"
OUT = ROOT / "05-outputs/graph/force"

EXPECTED_REMOVED = {
    ("ins-0146", "trm-0472"),   # 斯柯达厂 ↔ 柯达
    ("trm-0416", "trm-0472"),   # 民族复兴 ↔ 柯达（同段斯柯达文本）
    ("ins-0180", "plc-0089"),   # 德布茨学校 ↔ 图拉（福图拉文本）
    ("per-0821", "plc-0089"),   # 威廉·凡·德布茨
    ("per-0822", "plc-0089"),   # 索菲亚·陶柏
    ("per-0823", "plc-0089"),   # 汉斯·阿尔普
    ("plc-0089", "wrk-0370"),   # 艾克曼体范例
}
EXPECTED_KODAK = {"per-0875", "ins-0211", "trm-0473"}
EXPECTED_TULA = {
    "ins-0127", "per-0659", "per-0660", "per-0661", "per-0662",
    "per-0663", "per-0664", "per-0665", "trm-0345", "wrk-0897",
}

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

    print("\n=== 2. 边差集 ===")
    oe = {ek(e): e for e in old["edges"]}
    ne = {ek(e): e for e in new["edges"]}
    removed = set(oe) - set(ne)
    added = set(ne) - set(oe)
    check(len(removed) == 7, "删除 7 条边（实际 %d）" % len(removed))
    check(not added, "新增 0 条边（实际 %d）" % len(added))
    check(removed == EXPECTED_REMOVED, "删除边恰为预期 7 条（差异 +%s -%s）" % (
        sorted(removed - EXPECTED_REMOVED), sorted(EXPECTED_REMOVED - removed)))
    check(all(oe[k]["k"] == "co" for k in removed), "删除边全部为共现边")

    print("\n=== 3. 两卡真实边保留 ===")
    kodak = {ek(e) for e in new["edges"] if e["k"] == "co" and "trm-0472" in (e["s"], e["t"])}
    tula = {ek(e) for e in new["edges"] if e["k"] == "co" and "plc-0089" in (e["s"], e["t"])}
    kodak_ids = {k[0] if k[1] == "trm-0472" else k[1] for k in kodak}
    tula_ids = {k[0] if k[1] == "plc-0089" else k[1] for k in tula}
    check(kodak_ids == EXPECTED_KODAK, "柯达保留 3 条真实边：%s" % sorted(kodak_ids))
    check(tula_ids == EXPECTED_TULA, "图拉保留 10 条真实边（实际 %d）" % len(tula_ids))

    print("\n=== 4. 权重与计数 ===")
    changed = [k for k in set(oe) & set(ne) if oe[k].get("w") != ne[k].get("w")]
    check(not changed, "共有边权重零变化（差异 %d 条）" % len(changed))
    check(old["meta"]["edge_count"] - new["meta"]["edge_count"] == 7, "总边 10038 → 10031")
    check(old["meta"]["co_count"] - new["meta"]["co_count"] == 7, "共现 9993 → 9986")
    check(new["meta"]["card_count"] == 3423, "卡片计数仍为 3423")

    print("\n=== 5. match_ids 单测 ===")
    spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
    bfg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bfg)
    K, T, F = {"trm-0472"}, {"plc-0089"}, {"trm-0076"}
    cases = [
        ("柯达", "斯柯达厂(Škoda)", 1, K, set(), "斯柯达内部拦截"),
        ("柯达", "艾米·瑞特·凡·斯柯达", 9, K, set(), "人名斯柯达内部拦截"),
        ("柯达", "伊士曼柯达公司(Eastman Kodak)", 3, K, K, "伊士曼柯达真实放行"),
        ("柯达", "他想出了一个名字—柯达", 9, K, K, "柯达本义放行"),
        ("图拉", "福图拉字体", 1, T, set(), "福图拉内部拦截"),
        ("图拉", "图拉泛京工厂", 0, T, T, "图拉城真实放行"),
        ("法家", "书法家王羲之", 1, F, set(), "法家/书法家规则未回退"),
        ("法家", "法家学说", 0, F, F, "法家本义未回退"),
    ]
    for nm, text, i, ids, exp, desc in cases:
        got = bfg.match_ids(nm, text, i, ids)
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
