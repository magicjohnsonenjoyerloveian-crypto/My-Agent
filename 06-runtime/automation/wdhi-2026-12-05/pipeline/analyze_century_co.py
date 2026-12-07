#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读分析：书《世纪》(wrk-0458, label=世纪) 的共现边是怎么被「年份世纪」误触发的。

不修改任何文件，只统计「世纪」二字在所有证据文本里的上下文，
判断哪些是时间单位用法（公元前10世纪 / 19世纪 / 中世纪），
哪些是真正的书名用法（《世纪》/ The Century）。
"""
import pathlib
import re
import collections

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[4]

# 与 build_force_graph.py::evidence_texts 保持一致
def evidence_texts(card):
    out = []
    for p in (card.get("provenance") or []):
        if not isinstance(p, dict):
            continue
        for f in ("quote", "paraphrase"):
            v = p.get(f)
            if v:
                out.append((f, str(v)))
    for f in ("summary", "definition"):
        v = card.get(f)
        if v:
            out.append((f, str(v)))
    return out


# 前置字符：构成「年份世纪 / 时间单位」的标记
PRE_TIME = set("0123456789０１２３４５６７８９十百千零〇两三四五六七八九前元中近现晚早古上下")
PRE_BOOK = set("《〈")


def classify(prev):
    if prev in PRE_BOOK:
        return "书名《世纪》"
    if prev in PRE_TIME:
        return "年份/时间单位"
    return "其他"


def main():
    cards = []
    for p in ROOT.glob("04-knowledge/*/*.yaml"):
        try:
            d = yaml.safe_load(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and d.get("unit_id"):
            cards.append(d)

    ctx = collections.Counter()
    samples = collections.defaultdict(list)
    for card in cards:
        for kind, text in evidence_texts(card):
            for mt in re.finditer("世纪", text):
                i = mt.start()
                prev = text[i - 1] if i > 0 else "^"
                nxt = text[i + 2] if i + 2 < len(text) else "$"
                c = classify(prev)
                ctx[c] += 1
                if len(samples[c]) < 10:
                    samples[c].append(
                        (card["unit_id"], kind, text[max(0, i - 10): i + 8])
                    )

    print("卡片数:", len(cards))
    print("=== 「世纪」二字在全部证据文本中的上下文分布 ===")
    for k, v in ctx.most_common():
        print("  %-14s %d" % (k, v))
    for k in ctx:
        print("\n--- %s 样例 ---" % k)
        for uid, kind, s in samples[k]:
            print("  %-10s %-10s %s" % (uid, kind, repr(s)))


if __name__ == "__main__":
    main()
