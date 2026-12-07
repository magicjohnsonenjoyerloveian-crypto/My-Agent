#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读分析：trm-0076「法家」共现边里，「书法家」子串误命中 vs 真实法家用法。

图里没有「书法家」卡，裸词面匹配会在「书法家」的第 2 字命中「法家」，
把书法史人物/字体/作品误连到先秦法家学派卡。
本脚本只统计、不改任何文件。
"""
import collections
import importlib.util
import json
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[4]
GD = ROOT / "05-outputs/graph/force/graph-data.json"
spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
bfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bfg)

TARGET = "trm-0076"
LABEL = "法家"
TRAPS = ("书法家",)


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


def occurrences(text, needle):
    i = text.find(needle)
    while i >= 0:
        yield i
        i = text.find(needle, i + 1)


def classify(text, i):
    for w in TRAPS:
        off = w.find(LABEL)
        if off > 0 and i >= off and text[i - off:i - off + len(w)] == w:
            return "书法家内部", text[max(0, i - off - 4):i - off + len(w) + 4]
    return "法家本义", text[max(0, i - 6):i + len(LABEL) + 6]


def main():
    g = json.loads(GD.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in g["nodes"]}
    cards = load_cards()

    name2ids = collections.defaultdict(set)
    for uid, c in cards.items():
        v = str(c.get("label") or "").strip()
        if v:
            name2ids[v].add(uid)
        for a in (c.get("label_alt") or []):
            v = a.get("value") if isinstance(a, dict) else a
            if v:
                name2ids[str(v).strip()].add(uid)
    print("=== 名字索引检查 ===")
    for nm in ("书法家", "书法", "法家"):
        print("  %-6s -> %s" % (nm, sorted(name2ids.get(nm, ()))))

    edges = [e for e in g["edges"] if e.get("k") == "co" and TARGET in (e["s"], e["t"])]
    print("\n=== trm-0076「法家」共现边 %d 条 ===" % len(edges))

    buckets = {"纯误连": [], "混合": [], "合法": [], "无文本证据": []}
    for e in edges:
        other = e["t"] if e["s"] == TARGET else e["s"]
        c = cards.get(other)
        if not c:
            buckets["无文本证据"].append((other, "?", e["w"], {}, {}))
            continue
        cnt = collections.Counter()
        samples = collections.defaultdict(list)
        for kind, text in bfg.evidence_texts(c):
            for i in occurrences(text, LABEL):
                k, ctx = classify(text, i)
                cnt[k] += 1
                if len(samples[k]) < 2:
                    samples[k].append((kind, ctx))
        if not cnt:
            buckets["无文本证据"].append((other, nodes.get(other, {}).get("label", "?"), e["w"], {}, {}))
        elif cnt["书法家内部"] and not cnt["法家本义"]:
            buckets["纯误连"].append((other, nodes.get(other, {}).get("label", "?"), e["w"], dict(cnt), samples))
        elif cnt["书法家内部"] and cnt["法家本义"]:
            buckets["混合"].append((other, nodes.get(other, {}).get("label", "?"), e["w"], dict(cnt), samples))
        else:
            buckets["合法"].append((other, nodes.get(other, {}).get("label", "?"), e["w"], dict(cnt), samples))

    for k in ("纯误连", "混合", "合法", "无文本证据"):
        print("\n--- %s: %d 条 ---" % (k, len(buckets[k])))
        for other, label, w, cnt, samples in buckets[k]:
            print("  %-10s %-28s w=%d %s" % (other, str(label)[:28], w, cnt))
            for kind, ctx in samples.get("书法家内部", [])[:1]:
                print("      误: [%s] %s" % (kind, repr(ctx)))
            for kind, ctx in samples.get("法家本义", [])[:1]:
                print("      正: [%s] %s" % (kind, repr(ctx)))


if __name__ == "__main__":
    main()
