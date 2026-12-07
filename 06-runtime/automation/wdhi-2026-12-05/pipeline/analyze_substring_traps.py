#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读全库扫描：找「短名卡 label 是更长常用词子串」导致的共现误关联。

方法（边驱动）：
- 对每条 co 边 (A→B)，在 A 的证据文本里找 B 的 label/label_alt 每次出现；
- 若出现位置左右都是汉字，说明它嵌在一个更长的连续词里（「书法家」里的「法家」）；
- 统计每个 B 卡的纯嵌入边数、高频 3 字上下文（前字+名 / 名+后字）与样例；
- 输出候选清单供逐条判读，不修改任何文件。

判读提示：
- 高频「的字/在字/是字」多为合法句法用法，不是复合词；
- 高频实词前缀（书/艺/建/历/美…）构成的具体复合词才可疑；
- 已由 STRICT_BOOKS / SUBSTRING_TRAPS 修复的卡不会再出现在结果里（那些边已删）。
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
PARTICLES = set("的地得在是有和与为以于而之其这那被把从对向给让使也都很就还只不无")
OUT = ROOT / "06-runtime/automation/wdhi-2026-12-05/substring-trap-candidates.md"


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


def names_of(card, uid):
    out = []
    v = str(card.get("label") or "").strip()
    if len(v) >= 2:
        out.append(v)
    for a in (card.get("label_alt") or []):
        v = a.get("value") if isinstance(a, dict) else a
        v = str(v or "").strip()
        if len(v) >= 2 and v not in out:
            out.append(v)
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

    # 证据文本缓存
    texts = {uid: list(bfg.evidence_texts(c)) for uid, c in cards.items()}
    names = {uid: names_of(c, uid) for uid, c in cards.items()}

    # target -> 每条边的统计
    per_target = collections.defaultdict(list)
    for e in g["edges"]:
        if e.get("k") != "co":
            continue
        src, tgt = e["s"], e["t"]
        if src not in texts or tgt not in names:
            continue
        tally = collections.Counter()
        ctx = collections.Counter()
        samples = collections.defaultdict(list)
        for kind, text in texts[src]:
            for nm in names[tgt]:
                for i in positions(text, nm):
                    prev = text[i - 1] if i > 0 else ""
                    nxt = text[i + len(nm)] if i + len(nm) < len(text) else ""
                    left, right = is_han(prev), is_han(nxt)
                    if left and right:
                        k = "both"
                    elif left or right:
                        k = "half"
                    else:
                        k = "bare"
                    tally[k] += 1
                    if left:
                        w = prev + nm
                        ctx[w] += 1
                        if len(samples[w]) < 2:
                            samples[w].append((src, kind, text[max(0, i - 12):i + len(nm) + 10]))
                    if right:
                        w = nm + nxt
                        ctx[w] += 1
                        if len(samples[w]) < 2:
                            samples[w].append((src, kind, text[max(0, i - 10):i + len(nm) + 12]))
        if not tally:
            continue
        per_target[tgt].append({
            "src": src, "w": e.get("w", 1), "tally": tally,
            "ctx": ctx, "samples": samples,
            "pure_embedded": tally["both"] > 0 and tally["bare"] == 0,
        })

    rows = []
    for tgt, items in per_target.items():
        pure = [x for x in items if x["pure_embedded"]]
        both = sum(x["tally"]["both"] for x in items)
        bare = sum(x["tally"]["bare"] for x in items)
        ctx = collections.Counter()
        samples = collections.defaultdict(list)
        for x in items:
            for w, n in x["ctx"].items():
                ctx[w] += n
            for w, ss in x["samples"].items():
                for s in ss:
                    if len(samples[w]) < 3:
                        samples[w].append(s)
        if pure:
            rows.append({
                "tgt": tgt, "label": nodes.get(tgt, {}).get("label", "?"),
                "type": nodes.get(tgt, {}).get("type", "?"),
                "edges": len(items), "pure": len(pure),
                "both": both, "bare": bare, "ctx": ctx, "samples": samples,
                "pure_ids": [x["src"] for x in pure],
            })
    rows.sort(key=lambda r: (-r["pure"], -r["pure"] / max(1, r["edges"])))

    lines = [
        "# 子串误关联候选清单（只读扫描）",
        "",
        "扫描口径：每条共现边检查被命中卡名字在证据文本中的出现；前后皆汉字视为「嵌入更长词」。",
        "「纯嵌入边」= 该边所有命中都嵌入、零次裸用。此清单仅为候选，需逐条判读，不代表已确认误连。",
        "",
        "全库共现边 %d 条，涉及被命中卡 %d 张；有纯嵌入边的卡 %d 张。" % (
            sum(1 for e in g["edges"] if e.get("k") == "co"), len(per_target), len(rows)),
        "",
        "| 卡 | label | 类型 | 共现边 | 纯嵌入边 | 嵌入命中 | 裸用命中 |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for r in rows[:80]:
        lines.append("| %s | %s | %s | %d | %d | %d | %d |" % (
            r["tgt"], r["label"], r["type"], r["edges"], r["pure"], r["both"], r["bare"]))
    lines.append("")

    for r in rows[:40]:
        lines.append("## %s %s（%s）— 纯嵌入 %d/%d 边" % (
            r["tgt"], r["label"], r["type"], r["pure"], r["edges"]))
        top = [(w, n) for w, n in r["ctx"].most_common(12)
               if not any(c in PARTICLES for c in w[:1])]
        if not top:
            top = r["ctx"].most_common(8)
        for w, n in top:
            flag = " 〔虚词前缀〕" if w[:1] in PARTICLES else ""
            lines.append("- `%s` ×%d%s" % (w, n, flag))
            for src, kind, s in r["samples"].get(w, [])[:2]:
                lines.append("  - %s [%s] %s" % (src, kind, repr(s)))
        lines.append("- 纯嵌入边对端: %s" % ", ".join(r["pure_ids"][:20]))
        lines.append("")

    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("候选卡 %d 张，Top 纯嵌入边数：" % len(rows))
    for r in rows[:30]:
        top = [w for w, n in r["ctx"].most_common(4)]
        print("  %-10s %-16s %-10s 纯嵌入 %3d/%3d  top=%s" % (
            r["tgt"], str(r["label"])[:16], r["type"], r["pure"], r["edges"], top))
    print("\n报告 →", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
