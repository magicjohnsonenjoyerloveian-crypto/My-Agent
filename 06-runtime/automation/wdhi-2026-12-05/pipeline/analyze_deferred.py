# -*- coding: utf-8 -*-
"""只读分析 533 项 deferred：字段质量 / 可行动性 / 疑点类型 / 重复 / 覆盖线索。
不改任何摄入数据，只打印统计到 stdout。
"""
import json
import pathlib
import re
import collections

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = ROOT / "06-runtime" / "automation" / "wdhi-2026-12-05"
DATA = json.loads(re.search(r"const DATA = (\[.*?\]);\nconst uniq",
    (OUT / "deferred-533.html").read_text(encoding="utf-8"), re.S).group(1))

print("=" * 62)
print("A. 字段质量体检")
print("=" * 62)
print("总条数:", len(DATA))
for k in ["label", "unc", "reason", "locator", "lines", "summary", "coverage"]:
    empty = sum(1 for d in DATA if not d.get(k))
    print("  %-10s 空值 %3d / %d (%.1f%%)" % (k, empty, len(DATA), 100.0 * empty / len(DATA)))
labs = sorted(((len(d["label"]), d["id"], d["label"]) for d in DATA), reverse=True)
print("  label 最长 TOP5:")
for n, i, l in labs[:5]:
    print("    %3d字 %s %s" % (n, i, l[:60]))
uncs = sorted(((len(d["unc"]), d["id"], d["unc"]) for d in DATA), reverse=True)
print("  UNC 最长 TOP3:")
for n, i, u in uncs[:3]:
    print("    %3d字 %s %s" % (n, i, u[:70]))

print()
print("=" * 62)
print("B. 疑点类型（按 UNC 关键词归类，可多选）")
print("=" * 62)
PAT = {
    "译名/拼写待核": r"译名|拼写|音译|英文名|拉丁|拼法|写法",
    "书目/版本身份待核": r"版本|出版|题名|书名|书目|刊名|独立出版|首版|印本",
    "概括名/无专名": r"概括名|无专名|编者概括|泛称|通名",
    "同名区分": r"同名|同书|与.*区分|不.*合并|可能.*同",
    "年代/纪年待核": r"年代|纪年|年份|卒年|生年|日期",
    "缺文/OCR/图版": r"OCR|缺文|缺句|图注|损坏|乱码|图版",
    "身份/归属待核": r"身份|作者|归属|是否|待核|不明|无法",
    "地理/政体/分类": r"地理|政体|分类|地域|文明|国别",
}
cnt = collections.Counter()
for d in DATA:
    for name, pat in PAT.items():
        if re.search(pat, d["unc"]):
            cnt[name] += 1
for name, n in cnt.most_common():
    print("  %-16s %3d" % (name, n))

print()
print("=" * 62)
print("C. 可行动性交叉（km × 有无同/近源行覆盖线索）")
print("=" * 62)
grid = collections.Counter((d["km"], bool(d["coverage"])) for d in DATA)
for km in sorted(set(d["km"] for d in DATA)):
    yes = grid[(km, True)]
    no = grid[(km, False)]
    print("  %-20s 有覆盖线索 %3d | 无线索 %3d | 合计 %3d" % (km, yes, no, yes + no))
print("  合计有覆盖线索:", sum(1 for d in DATA if d["coverage"]))

print()
print("=" * 62)
print("D. 重复 label（同概括名多项，可能同实体或需合并审阅）")
print("=" * 62)
bylabel = collections.defaultdict(list)
for d in DATA:
    bylabel[d["label"].strip()].append(d["id"])
dups = {k: v for k, v in bylabel.items() if len(v) > 1 and k}
for k, v in sorted(dups.items(), key=lambda x: -len(x[1]))[:15]:
    print("  %2d项 %-30s %s" % (len(v), k[:30], ",".join(v[:4])))
print("  重复 label 组数:", len(dups), "| 涉及条目:", sum(len(v) for v in dups.values()))

print()
print("=" * 62)
print("E. 章节 × 类型 热点")
print("=" * 62)
ct = collections.Counter((d["chapter"], d["utype"]) for d in DATA)
for ch in sorted(set(d["chapter"] for d in DATA)):
    items = [(t, n) for (c, t), n in ct.items() if c == ch]
    items.sort(key=lambda x: -x[1])
    print("  %-10s 共%2d : %s" % (ch, sum(n for _, n in items),
        ", ".join("%s %d" % (t, n) for t, n in items[:4])))

print()
print("=" * 62)
print("F. RD 复核 vs 原始暂缓 的字段差异")
print("=" * 62)
for flag in [True, False]:
    sub = [d for d in DATA if d["rd"] == flag]
    tag = "RD复核新增" if flag else "原始暂缓"
    print("  %s %d 项:" % (tag, len(sub)))
    print("    有覆盖线索 %d | km分布 %s" % (
        sum(1 for d in sub if d["coverage"]),
        dict(collections.Counter(d["km"] for d in sub))))
    print("    类型TOP4 %s" % dict(collections.Counter(d["utype"] for d in sub).most_common(4)))
