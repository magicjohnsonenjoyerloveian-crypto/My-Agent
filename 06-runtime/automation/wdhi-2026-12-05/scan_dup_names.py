#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全库同名/近同名卡扫描（只读，出评审清单，不做任何合并）。

三类线索：
  L1 同 label 精确（跨类型也列，便于区分「同名不同物」）
  L2 近同名（同类型；一方是另一方后缀式扩展，或编辑距离 1）
  L3 同外文名（label_alt 归一化后相同）

输出：
  06-runtime/automation/wdhi-2026-12-05/dup-scan-groups.jsonl   机器可读
  06-runtime/automation/wdhi-2026-12-05/dup-scan-review.txt     人工评审清单
"""
import glob
import json
import os
import re
import unicodedata
from collections import defaultdict

import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
PUNCT = "·・•.,，。:：;；!！?？'\"“”‘’()（）[]【】—–-"


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    for ch in PUNCT:
        s = s.replace(ch, "")
    return s.replace(" ", "").lower()


def lev(a, b):
    if abs(len(a) - len(b)) > 2:
        return 9
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def load():
    cards = []
    for p in glob.glob(os.path.join(ROOT, "04-knowledge", "*", "*.yaml")):
        p2 = p.replace("\\", "/")
        if p2.endswith("types.yaml") or "/quality/" in p2:
            continue
        c = yaml.safe_load(open(p, encoding="utf-8"))
        if not isinstance(c, dict) or "unit_id" not in c:
            continue
        prov = c.get("provenance") or [{}]
        p0 = prov[0] if isinstance(prov[0], dict) else {}
        body = c.get("summary") or c.get("definition") or ""
        cards.append({
            "uid": c["unit_id"],
            "type": p2.split("/")[-2],
            "label": c.get("label") or "",
            "alt": [a.get("value") for a in (c.get("label_alt") or []) if isinstance(a, dict)],
            "cite": (p0.get("citation") or "").split("/")[-1],
            "loc": p0.get("locator") or "",
            "quote": re.sub(r"\s+", " ", (p0.get("quote") or ""))[:150],
            "body": re.sub(r"\s+", " ", body)[:150],
        })
    return cards


def main():
    cards = load()
    groups = []

    by_label = defaultdict(list)
    for c in cards:
        by_label[c["label"]].append(c)
    for lab, cs in by_label.items():
        if len(cs) > 1:
            groups.append({"kind": "L1", "key": lab, "cards": cs})

    persons = [c for c in cards if c["type"] == "persons"]
    seen = set()
    for i, a in enumerate(persons):
        na = norm(a["label"])
        for b in persons[i + 1:]:
            nb = norm(b["label"])
            if not na or not nb or na == nb:
                continue
            hit = False
            why = ""
            if len(na) >= 3 and len(nb) >= 3:
                if na.endswith(nb) and len(na) - len(nb) <= 6:
                    hit, why = True, "后缀扩展"
                elif nb.endswith(na) and len(nb) - len(na) <= 6:
                    hit, why = True, "后缀扩展"
                elif len(na) >= 4 and len(nb) >= 4 and lev(na, nb) <= 1:
                    hit, why = True, "编辑距离1"
            if hit:
                k = tuple(sorted((a["uid"], b["uid"])))
                if k in seen:
                    continue
                seen.add(k)
                groups.append({"kind": "L2", "key": why, "cards": [a, b],
                               "pair": [a["label"], b["label"]]})

    by_alt = defaultdict(list)
    for c in cards:
        for v in c["alt"]:
            n = norm(v)
            if len(n) >= 4:
                by_alt[n].append(c)
    for n, cs in by_alt.items():
        uids = {c["uid"] for c in cs}
        if len(uids) > 1:
            groups.append({"kind": "L3", "key": n, "cards": cs})

    with open(os.path.join(OUT_DIR, "dup-scan-groups.jsonl"), "w", encoding="utf-8", newline="\n") as f:
        for g in groups:
            f.write(json.dumps(g, ensure_ascii=False) + "\n")

    lines = [f"# 同名/近同名扫描（{len(cards)} 卡）", ""]
    cnt = defaultdict(int)
    for g in groups:
        cnt[g["kind"]] += 1
    lines.append("线索计数：" + "，".join(f"{k} {v} 组" for k, v in sorted(cnt.items())))
    for g in groups:
        tag = g["kind"]
        head = f"\n## [{tag}] {g['key']}"
        if g.get("pair"):
            head += f" —— {g['pair'][0]} / {g['pair'][1]}"
        lines.append(head)
        for c in g["cards"]:
            lines.append(f"- {c['uid']} | {c['type']} | {c['label']} | alt={c['alt']}")
            lines.append(f"    出处 {c['cite']} {c['loc']} | 引文 {c['quote'][:110]}")
            lines.append(f"    正文 {c['body'][:110]}")
    open(os.path.join(OUT_DIR, "dup-scan-review.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("groups", len(groups), dict(cnt))
    print("review →", os.path.join(OUT_DIR, "dup-scan-review.txt"))


if __name__ == "__main__":
    main()
