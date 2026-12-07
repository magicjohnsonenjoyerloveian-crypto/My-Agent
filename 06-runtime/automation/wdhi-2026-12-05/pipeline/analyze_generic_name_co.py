#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读分析：找出所有与书《世纪》同类的「短通用名词 label 被普通名词用法误连」的共现边。

思路：
1) 从当前 graph-data.json 统计每张卡的共现(co)边度数，度数异常高的短 label 卡 = 嫌疑；
2) 加载全部卡片 label/alt/type，把「work 且 label 短(<=4字)」的卡单独列出；
3) 对每个嫌疑 label，扫描全部证据文本，统计其出现上下文：
   - 书名语境：《X》/〈X〉或 The X 等专名用法
   - 普通名词语境：其余（如「的城市」「木家具」「20世纪」）
   普通名词占绝大多数 => 该卡的共现边基本都是误连；
4) 专门核验用户举例的「家具」「城市」。

不修改任何文件。
"""
import json
import pathlib
import re
import collections
import importlib.util

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[4]
GD = ROOT / "05-outputs/graph/force/graph-data.json"

# 复用 build_force_graph 的 evidence_texts，保证口径一致
spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
bfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bfg)


def load_cards():
    cards = []
    for p in ROOT.glob("04-knowledge/*/*.yaml"):
        try:
            d = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("unit_id"):
            cards.append(d)
    return cards


def main():
    g = json.loads(GD.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in g["nodes"]}
    # 共现度数
    deg = collections.Counter()
    for e in g["edges"]:
        if e.get("k") != "co":
            continue
        deg[e["s"]] += e.get("w", 1)
        deg[e["t"]] += e.get("w", 1)

    cards = load_cards()
    by_id = {str(c["unit_id"]): c for c in cards}

    print("卡片数:", len(cards), "| 共现边:", sum(1 for e in g["edges"] if e.get("k") == "co"))
    print("\n=== 共现度数 TOP 40（高度数短 label = 嫌疑）===")
    rows = []
    for uid, w in deg.most_common(40):
        n = nodes.get(uid, {})
        lab = n.get("label", "?")
        rows.append((uid, n.get("type", "?"), lab, w))
        print("  %-10s %-6s %-24s co_deg=%d" % (uid, n.get("type", "?"), lab[:24], w))

    # work 类型且 label 短
    print("\n=== work 卡中 label<=4 字 且 co_deg>=3 的（重点嫌疑）===")
    susp = []
    for uid, w in deg.items():
        n = nodes.get(uid, {})
        lab = n.get("label", "")
        if n.get("type") == "work" and 2 <= len(lab) <= 4 and w >= 3:
            susp.append((uid, lab, w))
    for uid, lab, w in sorted(susp, key=lambda x: -x[2]):
        print("  %-10s %-12s co_deg=%d" % (uid, lab, w))
    print("  小计:", len(susp))

    # 专门核验用户举例
    print("\n=== 专门核验：家具 / 城市 / 世纪 的 label 卡 ===")
    targets = {"家具", "城市", "世纪"}
    for uid, n in nodes.items():
        if n.get("label") in targets:
            print("  %-10s %-6s label=%-8s co_deg=%d alt=%s" % (
                uid, n.get("type", "?"), n.get("label"), deg[uid], n.get("alt")))


if __name__ == "__main__":
    main()
