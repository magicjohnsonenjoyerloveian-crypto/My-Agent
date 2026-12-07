#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第二轮筛选：从 434 张候选里找真正类似「法家/书法家」的高集中度前缀误切。

判据（需同时满足）：
- 被命中卡的 label 长度为 2（最容易错切）；
- 前缀附着命中 ≥5 次，且单个「前字+label」三字词占前缀命中的 ≥50%；
- 该三字词的语义中心与 label 不同（人工判读）。
输出按集中度排序，并标注该三字词是否恰好是另一张卡的 label。
只读，不修改任何文件。
"""
import collections
import importlib.util
import json
import pathlib
import re

import yaml

ROOT = pathlib.Path(__file__).resolve().parents[4]
GD = ROOT / "05-outputs/graph/force/graph-data.json"
spec = importlib.util.spec_from_file_location("bfg", ROOT / "scripts/build_force_graph.py")
bfg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bfg)
HAN_RE = re.compile(r"[\u4e00-\u9fff]")

PARTICLES = set("的地得在是有和与为以于而之其这那被把从对向给让使也都很就还只不无后前后当从到")


def is_han(c):
    return bool(c) and bool(HAN_RE.match(c))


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


def positions(text, needle):
    i = text.find(needle)
    while i >= 0:
        yield i
        i = text.find(needle, i + 1)


def main():
    g = json.loads(GD.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in g["nodes"]}
    cards = load_cards()
    texts = {uid: list(bfg.evidence_texts(c)) for uid, c in cards.items()}

    all_labels = set()
    for c in cards.values():
        v = str(c.get("label") or "").strip()
        if v:
            all_labels.add(v)
        for a in (c.get("label_alt") or []):
            w = a.get("value") if isinstance(a, dict) else a
            if w:
                all_labels.add(str(w).strip())

    # target -> 前缀三字词计数 + 样例
    pref = collections.defaultdict(collections.Counter)
    pref_samples = collections.defaultdict(dict)
    pure_edges = collections.Counter()
    total_edges = collections.Counter()
    for e in g["edges"]:
        if e.get("k") != "co":
            continue
        src, tgt = e["s"], e["t"]
        c = cards.get(tgt)
        if not c:
            continue
        label = str(c.get("label") or "").strip()
        if len(label) != 2 or src not in texts:
            continue
        names = [label]
        for a in (c.get("label_alt") or []):
            w = a.get("value") if isinstance(a, dict) else a
            if w and len(str(w).strip()) == 2:
                names.append(str(w).strip())
        total_edges[tgt] += 1
        any_bare = False
        for kind, text in texts[src]:
            for nm in names:
                for i in positions(text, nm):
                    prev = text[i - 1] if i > 0 else ""
                    nxt = text[i + len(nm)] if i + len(nm) < len(text) else ""
                    if not is_han(prev) and not is_han(nxt):
                        any_bare = True
                    if is_han(prev):
                        w = prev + nm
                        pref[tgt][w] += 1
                        if w not in pref_samples[tgt]:
                            pref_samples[tgt][w] = (src, kind,
                                                    text[max(0, i - 14):i + len(nm) + 12])
        if not any_bare:
            pure_edges[tgt] += 1

    rows = []
    for tgt, cnt in pref.items():
        ph = sum(cnt.values())
        if ph < 5:
            continue
        w, n = cnt.most_common(1)[0]
        dom = n / ph
        if dom < 0.45:
            continue
        rows.append({
            "tgt": tgt, "label": nodes.get(tgt, {}).get("label", "?"),
            "type": nodes.get(tgt, {}).get("type", "?"),
            "prefix_hits": ph, "top": w, "top_n": n, "dom": dom,
            "pure": pure_edges[tgt], "edges": total_edges[tgt],
            "in_labels": "是卡label" if w in all_labels else "",
            "sample": pref_samples[tgt][w],
        })
    rows.sort(key=lambda r: (-r["dom"], -r["top_n"]))

    print("=== 高集中度前缀错切候选（2字label，前缀命中≥5，单三字词占比≥45%）===")
    print("%-10s %-14s %-9s %5s %5s %-12s %5s %6s %s" % (
        "id", "label", "type", "纯/边", "前缀", "Top3字", "次数", "占比", "备注"))
    for r in rows:
        print("%-10s %-14s %-9s %3d/%-3d %5d %-12s %5d %5.0f%% %s" % (
            r["tgt"], str(r["label"])[:14], r["type"], r["pure"], r["edges"],
            r["prefix_hits"], r["top"], r["top_n"], r["dom"] * 100, r["in_labels"]))
    print("\n共 %d 张" % len(rows))

    print("\n=== 样例上下文（前 35）===")
    for r in rows[:35]:
        src, kind, s = r["sample"]
        print("%-10s %-8s top=%-12s %-6s %s [%s]" % (
            r["tgt"], r["label"], r["top"], src, repr(s), kind))


if __name__ == "__main__":
    main()
