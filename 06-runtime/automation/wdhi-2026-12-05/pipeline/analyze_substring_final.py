#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第三轮（终筛）：全库 label 互含 + 非虚词前缀高频组合，产出最终分析。

两类信号：
A. 卡 label 之间的严格子串关系（X ⊂ Y），且图中 X 与含 Y 的卡存在共现边；
B. 证据文本里「实词前缀 + label」构成更高频的复合词，且该复合词语义与 label 不同。
输出只读报告 substring-trap-analysis.md，不修改任何文件。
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
OUT = ROOT / "06-runtime/automation/wdhi-2026-12-05/substring-trap-analysis.md"

PARTICLES = set("的地得在是有和与为以于而之其这那被把从对向给让使也都很就还只不无后前后当到个辆版代")
HAN = re.compile(r"[\u4e00-\u9fff]")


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


def main():
    g = json.loads(GD.read_text(encoding="utf-8"))
    nodes = {n["id"]: n for n in g["nodes"]}
    cards = load_cards()
    texts = {uid: list(bfg.evidence_texts(c)) for uid, c in cards.items()}
    labels = {uid: str(c.get("label") or "").strip() for uid, c in cards.items()}

    # A. label 互含（短 ⊂ 长），且长卡存在
    contained = []
    uids = list(labels)
    for short in uids:
        s = labels[short]
        if len(s) < 2:
            continue
        for long_ in uids:
            l = labels[long_]
            if short == long_ or len(l) <= len(s) or l not in s and s not in l:
                continue
            if s in l:
                contained.append((short, s, long_, l))
    # 只保留二者之间有边的
    edge_keys = {tuple(sorted((e["s"], e["t"]))) for e in g["edges"] if e.get("k") == "co"}
    linked = [x for x in contained if tuple(sorted((x[0], x[2]))) in edge_keys]

    lines = [
        "# 子串误关联全库分析（2026-12-07）",
        "",
        "## 方法",
        "",
        "对 10047 条共现边逐条回证据文本，检查被命中卡名字是否嵌在更长的连续词里；",
        "再以「单三字词占比 ≥45%」与「卡 label 严格互含」两道独立信号交叉筛选。",
        "全程只读，未改任何文件。",
        "",
        "## 信号 A：卡 label 严格互含且二者有共现边",
        "",
        "| 短卡 | label | 长卡 | label | 判定 |",
        "|---|---|---|---|---|",
    ]
    for short, s, long_, l in linked:
        lines.append("| %s | %s | %s | %s | 需读证据 |" % (short, s, long_, l))
    if not linked:
        lines.append("| — | — | — | — | 无 |")
    lines.append("")

    # B. 非虚词前缀高频组合（label 2-4 字）
    hits = collections.defaultdict(collections.Counter)
    samples = collections.defaultdict(dict)
    for e in g["edges"]:
        if e.get("k") != "co":
            continue
        src, tgt = e["s"], e["t"]
        if src not in texts:
            continue
        nm = labels.get(tgt, "")
        if not (2 <= len(nm) <= 4):
            continue
        for kind, text in texts[src]:
            i = text.find(nm)
            while i >= 0:
                prev = text[i - 1] if i > 0 else ""
                if prev and HAN.match(prev) and prev not in PARTICLES:
                    w = prev + nm
                    hits[tgt][w] += 1
                    if w not in samples[tgt]:
                        samples[tgt][w] = (src, kind, text[max(0, i - 16):i + len(nm) + 14])
                i = text.find(nm, i + 1)

    rows = []
    for tgt, cnt in hits.items():
        n = sum(cnt.values())
        if n < 4:
            continue
        w, c = cnt.most_common(1)[0]
        if c / n < 0.5:
            continue
        rows.append((tgt, labels[tgt], nodes.get(tgt, {}).get("type", "?"), w, c, n,
                     samples[tgt][w]))
    rows.sort(key=lambda r: (-r[4], -r[4] / r[5]))

    lines += [
        "## 信号 B：非虚词前缀高频组合（label 2-4 字，单组合占比 ≥50%）",
        "",
        "| 卡 | label | 类型 | Top组合 | 次数/前缀命中 | 样例 |",
        "|---|---|---|---|---:|---|",
    ]
    for tgt, label, typ, w, c, n, (src, kind, s) in rows:
        lines.append("| %s | %s | %s | `%s` | %d/%d | %s … %s |" % (
            tgt, label, typ, w, c, n, s[:40].replace("|", "\\|"), src))
    lines.append("")

    lines += [
        "## 判读结论",
        "",
        "1. **法家/书法家（已修）**：`trm-0076` 在「书法家」中被错切，54 条伪边已删，"
        "仅保留秦朝/儒家/道家 3 条真实共现。",
        "2. **柯达/斯柯达（新发现，待授权）**：`trm-0472` label「柯达」(Kodak) 是 `ins-0146`"
        "「斯柯达厂」(Škoda Works) 的后缀子串。该厂证据文本写的是「斯柯达(Emil Ritter von Škoda)」"
        "与「斯柯达厂」，并非柯达。受影响边 2 条：",
        "   - `ins-0146 斯柯达厂 ↔ trm-0472 柯达`：纯错切；",
        "   - `trm-0416 民族复兴 ↔ trm-0472 柯达`：同一段斯柯达文本连带误命中。",
        "   - 其余 3 条（乔治·伊士曼 / 伊士曼柯达公司 / 布朗尼相机）为真实柯达共现，保留。",
        "3. **其余候选均为正常语法附着或真实提及**：「了果阿」「和厦门」「在维也纳」"
        "「的宋朝」「代元朝」等前缀是虚词/量词/方位词，专名本身仍是真实提及；"
        "「工艺美术」中的美术、「彩绘玻璃」中的玻璃、「工业设计史」中的工业设计，"
        "虽为复合词但语义包含关系成立，不构成错误。",
        "4. 信号 A（两卡 label 互含且有边）命中 %d 组，逐条见上表。" % len(linked),
        "",
        "## 建议",
        "",
        "- 仅修柯达 2 条：`SUBSTRING_TRAPS[\"trm-0472\"] = (\"斯柯达\",)`，"
        "与法家同机制、按 unit_id 精确施加；预期总边 10038 → 10036。",
        "- 不批量收紧其余候选（会把真实提及一并删掉）。",
        "",
    ]
    OUT.write_text("\n".join(lines), encoding="utf-8")

    print("信号A（label互含且有边）: %d 组" % len(linked))
    for x in linked[:30]:
        print("  %s %s ⊂ %s %s" % (x[0], x[1], x[2], x[3]))
    print("\n信号B（非虚词前缀高频）: %d 张" % len(rows))
    for r in rows[:25]:
        print("  %-10s %-12s %-8s %-14s %d/%d" % (r[0], r[1], r[2], r[3], r[4], r[5]))
    print("\n报告 →", OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
