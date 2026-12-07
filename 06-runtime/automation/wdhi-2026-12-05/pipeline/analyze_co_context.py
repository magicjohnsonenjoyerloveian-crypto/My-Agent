#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读深度分析：对高共现度数的书卡(work)，判断其共现边是「书名用法」还是「普通名词用法」。

对每张目标卡 label L：
- 读 graph-data.json 拿到该卡的全部共现边（相连卡）；
- 在每张相连卡的证据文本里找 L 的出现，判断语境：
    * 书名语境：《L》/〈L〉（成对书名号）或命中该卡 alt（如 The City / 世纪（The Century））
    * 普通名词：其余（「木家具」「的城市」「玻璃制品」「20世纪」…）
- 统计书名/普通名词次数，普通名词占绝对多数 => 该卡共现边基本是误连。

同时区分「专名卡」（威廉·莫里斯、维也纳等，高热度属正当）与「通用名词卡」。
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

spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
bfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bfg)


def load_cards():
    out = {}
    for p in ROOT.glob("04-knowledge/*/*.yaml"):
        try:
            d = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("unit_id"):
            out[str(d["unit_id"])] = d
    return out


def classify(label, text, i, alts):
    """判断 label 在 text[i:] 的这次出现是书名/专名语境还是普通名词。"""
    prev = text[i - 1] if i > 0 else "^"
    nxt = text[i + len(label)] if i + len(label) < len(text) else "$"
    # 完整书名号成对
    if prev in ("《", "〈") and nxt in ("》", "〉"):
        return "书名《》"
    # 别名语境：任一个 alt 在附近出现（专名/外文名）
    win = text[max(0, i - 12): i + len(label) + 12]
    for a in alts:
        if a and len(a) > len(label) and a in win:
            return "别名/外文名"
    # 英文专名
    if label in ("世纪", "城市", "家具", "生活", "新闻", "美术", "玻璃"):
        eng = {"世纪": "Century", "城市": "City", "家具": "Furniture",
               "生活": "Life", "新闻": "News", "美术": "Fine Art", "玻璃": "Glass"}
        if eng.get(label, "") in win:
            return "别名/外文名"
    return "普通名词"


def main():
    g = json.loads(GD.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in g["nodes"]}
    cards = load_cards()

    # 共现邻接
    adj = collections.defaultdict(list)
    for e in g["edges"]:
        if e.get("k") != "co":
            continue
        adj[e["s"]].append((e["t"], e.get("w", 1)))
        adj[e["t"]].append((e["s"], e.get("w", 1)))

    # 目标：work 卡中 co_deg>=10 的（通用名词高风险）
    targets = []
    for uid, n in nodes.items():
        if n.get("type") != "work":
            continue
        deg = sum(w for _, w in adj[uid])
        if deg >= 10:
            targets.append((uid, n.get("label", ""), deg, n.get("alt", [])))
    targets.sort(key=lambda x: -x[2])

    print("=== 高共现 work 卡：书名用法 vs 普通名词用法 ===")
    print("%-10s %-12s %6s %6s %6s %7s" % ("id", "label", "边数", "书名", "别名", "普通名词"))
    high_risk = []
    for uid, label, deg, alts in targets:
        cnt = collections.Counter()
        samples = collections.defaultdict(list)
        for other, w in adj[uid]:
            c = cards.get(other)
            if not c:
                continue
            for kind, text in bfg.evidence_texts(c):
                i = text.find(label)
                while i >= 0:
                    k = classify(label, text, i, alts)
                    cnt[k] += 1
                    if len(samples[k]) < 2:
                        samples[k].append((other, text[max(0, i - 10): i + len(label) + 8]))
                    i = text.find(label, i + 1)
        total = sum(cnt.values()) or 1
        ratio = cnt["普通名词"] / total
        flag = "  <== 高风险" if ratio > 0.8 and cnt["普通名词"] >= 20 else ""
        print("%-10s %-12s %6d %6d %6d %7d%s" % (
            uid, label[:12], len(adj[uid]), cnt["书名《》"], cnt["别名/外文名"], cnt["普通名词"], flag))
        if ratio > 0.8 and cnt["普通名词"] >= 20:
            high_risk.append((uid, label, len(adj[uid]), cnt, samples))

    print("\n=== 高风险卡的误连样例（普通名词用法）===")
    for uid, label, deg, cnt, samples in high_risk[:12]:
        print("--- %s %s | 边=%d 普通名词=%d 书名=%d 别名=%d" % (
            uid, label, deg, cnt["普通名词"], cnt["书名《》"], cnt["别名/外文名"]))
        for other, s in samples["普通名词"]:
            print("     %-10s %s" % (other, repr(s)))

    print("\n高风险卡数:", len(high_risk))


if __name__ == "__main__":
    main()
