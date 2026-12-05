#!/usr/bin/env python3
"""为 Agent 逐条审阅打印工作表：label / paraphrase / locator 块全文 / exact 命中行。

Usage:
  python dump_review.py --worksheet worksheet-BA.jsonl --out review-BA.txt [--limit 0]
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
BATCH = ROOT / '06-runtime/automation/wdhi-2026-12-05'

SOURCES = {}
for f in (ROOT / '02-sources').rglob('*.md'):
    SOURCES[f.relative_to(ROOT).as_posix()] = f.read_text(encoding='utf-8').split('\n')


def block_lines(src: str, locator: str):
    m = re.search(r':L(\d+)-L(\d+)', locator)
    lines = SOURCES.get(src)
    if not m or not lines:
        return []
    a, b = int(m.group(1)), int(m.group(2))
    return [(i, lines[i - 1].strip()) for i in range(a, min(b, len(lines)) + 1) if lines[i - 1].strip()]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()

    rows = [json.loads(l) for l in (BATCH / args.worksheet).read_text(encoding='utf-8').splitlines() if l.strip()]
    if args.limit:
        rows = rows[:args.limit]
    out = []
    for i, r in enumerate(rows, 1):
        s = r['source']
        out.append(f"### [{i}] {r['candidate_id']}  label={r['label']}")
        out.append(f"    km={r['km_status']}  locator={r['locator']}")
        out.append(f"    概括：{' ｜ '.join(p for p in r['paraphrase'] if p)}")
        for j, (ln, tx) in enumerate(block_lines(s.get('src_resolved') or '', r['locator'])):
            out.append(f"    {ln}: {tx}")
        ex = {h['line'] for h in s.get('exact') or []}
        st = {h['line'] for h in s.get('stripped') or []}
        for h in s.get('exact') or []:
            out.append(f"    *精确命中 {h['line']}")
        for h in s.get('stripped') or []:
            if h['line'] not in ex:
                out.append(f"    *去括注命中 {h['line']} {h['text'][:80]}")
        for h in (s.get('wide') or [])[:4]:
            out.append(f"    *宽搜 {h['src']}:{h['line']} [{h['needle']}] {h['text'][:80]}")
        if not (s.get('exact') or s.get('stripped') or s.get('wide')):
            out.append('    !! 无命中')
        out.append('')
    p = BATCH / args.out
    p.write_text('\n'.join(out), encoding='utf-8', newline='\n')
    print(f'wrote {len(rows)} -> {p.name}, {len(out)} lines')


if __name__ == '__main__':
    main()
