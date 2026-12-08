#!/usr/bin/env python3
"""WDHI-II 源文导出（只读）：打印指定行范围，带行号，供 Agent 语义阅读。

Usage:
  python wdhi2_export.py --chapter 第21章魏玛德国 --start 1 --end 101
  python wdhi2_export.py --chapter 第21章魏玛德国 --toc       # 列出小节
"""
from __future__ import annotations
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC_ROOT = ROOT / '02-sources/2026-margolin-world-design-history-ii'


def find_file(chapter: str) -> Path:
    d = SRC_ROOT / chapter
    if not d.exists():
        # 尝试模糊匹配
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
    ap.add_argument('--start', type=int)
    ap.add_argument('--end', type=int)
    ap.add_argument('--toc', action='store_true')
    a = ap.parse_args()
    f = find_file(a.chapter)
    lines = f.read_text(encoding='utf-8').split('\n')
    if a.toc:
        print(f'# {a.chapter}  ({f.name}, {len(lines)} 行)')
        for i, l in enumerate(lines, 1):
            if l.startswith('##') or l.startswith('# '):
                print(f'{i:5d}  {l[:70]}')
        return
    s = a.start or 1
    e = a.end or len(lines)
    print(f'# {a.chapter}  行 {s}-{e}')
    for i in range(s, min(e, len(lines)) + 1):
        print(f'{i:4d}| {lines[i-1]}')


if __name__ == '__main__':
    main()
