#!/usr/bin/env python3
"""WDHI-II 候选清单扫描（只读，机械提取，不做语义裁决）。

按行列出可能的专名，供 Agent 逐条判读。输出的每一条都只是「值得看一眼」，
是否建卡、建什么类型、label 怎么写，全部由 Agent 裁决。

Usage:
  python wdhi2_scan.py --chapter 第22章法国
  python wdhi2_scan.py --chapter 第22章法国 --start 1 --end 200
"""
from __future__ import annotations
import argparse, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC_ROOT = ROOT / '02-sources/2026-margolin-world-design-history-ii'

RE_TITLE = re.compile(r'《[^》]{1,60}》')
RE_CJK_LATIN = re.compile(r'([\u4e00-\u9fff·]{2,14})[（(]([A-Za-z][A-Za-z0-9\s\.\-\'&,]{0,50})[）)]')
RE_LATIN = re.compile(r'\b([A-Z][A-Za-z\-]{2,}(?:\s+[A-Z][A-Za-z\-]+){0,3})\b')
RE_ORG = re.compile(
    r'([\u4e00-\u9fff·]{2,16}(?:公司|协会|联盟|委员会|学院|学校|大学|博物馆|美术馆|画廊|工厂|厂|出版社|报社|杂志社|画报|银行|政府|部|局|党|学会|工坊|学校|商会|工会|合作社|联合会|基金会|剧院|影院|剧场|医院|教堂|寺庙|工厂))'
)
RE_EVENT = re.compile(r'([\u4e00-\u9fff·]{2,14}(?:运动|战争|革命|起义|暴动|政变|会议|大会|展览会|博览会|展会|计划|法案|条约|协定|协定|罢工|屠杀|宣言|纲领))')
RE_YEAR = re.compile(r'(1[6-9]\d{2}|20[0-2]\d)\s*年?')


def find_file(chapter: str) -> Path:
    d = SRC_ROOT / chapter
    if not d.exists():
        hits = [p for p in SRC_ROOT.iterdir() if p.is_dir() and chapter in p.name]
        if len(hits) == 1:
            d = hits[0]
    files = sorted(d.glob('full*.md'))
    if not files:
        raise SystemExit(f'未找到源文: {chapter}')
    return files[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapter', required=True)
    ap.add_argument('--start', type=int, default=1)
    ap.add_argument('--end', type=int, default=0)
    a = ap.parse_args()
    f = find_file(a.chapter)
    lines = f.read_text(encoding='utf-8').split('\n')
    e = a.end or len(lines)
    seen_global = set()
    for i in range(a.start, min(e, len(lines)) + 1):
        s = lines[i - 1]
        if not s.strip():
            continue
        hits = []
        for m in RE_TITLE.finditer(s):
            hits.append(('work?', m.group(0)))
        for m in RE_CJK_LATIN.finditer(s):
            hits.append(('cjk+latin', f'{m.group(1)}（{m.group(2)}）'))
        for m in RE_ORG.finditer(s):
            hits.append(('org?', m.group(1)))
        for m in RE_EVENT.finditer(s):
            hits.append(('event?', m.group(1)))
        # 纯拉丁大写词（用于 label_alt 参考）
        lat = [m.group(1) for m in RE_LATIN.finditer(s)]
        out = []
        for kind, txt in hits:
            key = (kind, txt)
            if key in seen_global:
                continue
            seen_global.add(key)
            out.append(f'{kind}={txt}')
        if lat:
            out.append('latin=' + '|'.join(dict.fromkeys(lat))[:120])
        if out:
            print(f'{i:4d}| ' + '  '.join(out))
            print(f'      » {s.strip()[:220]}')


if __name__ == '__main__':
    main()
