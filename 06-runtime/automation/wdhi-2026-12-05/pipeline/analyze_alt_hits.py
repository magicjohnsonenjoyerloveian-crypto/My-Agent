#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读扫描：共现边是否由 label_alt（别名）命中造成，检查别名是否为通用短词。

共现匹配用 label + label_alt 建名字索引。若某卡 alt 是短词/通用词，
会把大量只提到该普通词的卡误连过来。本脚本按「命中是否来自 alt 而非 label」分类，
列出完全由 alt 命中产生的边，供逐条判读。不改任何文件。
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

    info = {}
    for uid, c in cards.items():
        label = str(c.get("label") or "").strip()
        alts = []
        for a in (c.get("label_alt") or []):
            v = a.get("value") if isinstance(a, dict) else a
            if v:
                alts.append(str(v).strip())
        info[uid] = (label, alts)

    # 对每条 co 边，判断对端卡的名字命中是 label 还是 alt
    alt_only = []
    for e in g["edges"]:
        if e.get("k") != "co":
            continue
        src, tgt = e["s"], e["t"]
        if src not in texts or tgt not in info:
            continue
        label, alts = info[tgt]
        n_label = n_alt = 0
        alt_names = collections.Counter()
        for kind, text in texts[src]:
            for i in positions(text, label):
                n_label += 1
            for a in alts:
                for i in positions(text, a):
                    n_alt += 1
                    alt_names[a] += 1
        if n_alt > 0 and n_label == 0:
            alt_only.append((src, tgt, n_alt, alt_names.most_common(2)))

    print("=== 完全由别名(alt)命中产生的共现边 %d 条 ===" % len(alt_only))
    by_tgt = collections.Counter(x[1] for x in alt_only)
    for tgt, n in by_tgt.most_common(40):
        label, alts = info[tgt]
        print("  %-10s %-28s alt=%-28s 边=%d" % (
            tgt, str(label)[:28], str(alts)[:28], n))

    print("\n=== 明细（前 60）===")
    for src, tgt, n, names in alt_only[:60]:
        print("  %-10s %-26s -> %-10s %-24s alt=%s ×%d" % (
            src, str(nodes.get(src, {}).get("label", ""))[:26], tgt,
            str(info[tgt][0])[:24], names[0][0] if names else "?", n))


if __name__ == "__main__":
    main()
