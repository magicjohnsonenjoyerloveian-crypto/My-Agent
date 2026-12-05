#!/usr/bin/env python3
"""按候选名/英文括注在源文中定位书目条目行（只读，辅助 Agent 定位）。

输出每项候选的最佳命中：行号 + 该行原文（截断），以及命中所用的 key 与归一化方式。
Agent 据此确定 label（源文逐字标题）与 summary。
"""
from __future__ import annotations
import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SOURCES = {f.relative_to(ROOT).as_posix(): f.read_text(encoding='utf-8').split('\n')
           for f in (ROOT / '02-sources/2026-margolin-world-design-history-i').rglob('*.md')}


def norm(s: str) -> str:
    s = unicodedata.normalize('NFKC', s).lower()
    s = re.sub(r'[^0-9a-z\u4e00-\u9fff]+', '', s)
    return s


def keys_for(label: str, para: str) -> list[str]:
    out: list[str] = []
    for m in re.finditer(r'[（(]([^）)]{3,80})[）)]', label):
        out.append(m.group(1))
    out.append(label)
    # 去掉括注后的中文核心
    out.append(re.sub(r'[（(][^）)]*[）)]', '', label))
    # paraphrase 里的拉丁文串（作者/书名/出版者）
    for m in re.finditer(r'[A-Za-z][A-Za-z0-9&.,\'’\- ]{3,60}', para or ''):
        out.append(m.group(0))
    return [k for k in (x.strip() for x in out) if len(norm(k)) >= 4]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--width', type=int, default=420)
    args = ap.parse_args()
    ws = [json.loads(l) for l in (ROOT / args.worksheet).read_text(encoding='utf-8').splitlines() if l.strip()]
    lines_out = []
    stat = {'hit': 0, 'miss': 0}
    for w in ws:
        cid, label = w['candidate_id'], w['label']
        para = w.get('summary') or ''
        loc = w['locator']
        m = re.match(r'(.+?):L(\d+)(?:-L(\d+))?$', loc)
        src, lo, hi = (m.group(1), int(m.group(2)), int(m.group(3) or m.group(2))) if m else (None, 1, 1)
        best = None
        for k in keys_for(label, para):
            nk = norm(k)
            if len(nk) < 4:
                continue
            for path, ls in SOURCES.items():
                for i, t in enumerate(ls, 1):
                    if nk in norm(t):
                        score = (1 if path == src else 0, -abs(i - lo), len(nk))
                        if best is None or score > best[0]:
                            best = (score, path, i, t, k)
            if best and best[0][0] == 1:
                break
        if best:
            stat['hit'] += 1
            _, path, i, t, k = best
            head = f'### {cid} | {label}\n    P: {para[:200]}\n    KEY: {k} -> {path} L{i}'
            lines_out.append(head)
            lines_out.append('    ' + t[:args.width] + (' …[TRUNC]' if len(t) > args.width else ''))
        else:
            stat['miss'] += 1
            lines_out.append(f'### {cid} | {label}\n    P: {para[:200]}\n    KEY: NONE -> {loc}')
    (ROOT / args.out).write_text('\n'.join(lines_out) + '\n', encoding='utf-8', newline='\n')
    print(f'{len(ws)} candidates -> {args.out}: located={stat["hit"]}, miss={stat["miss"]}')


if __name__ == '__main__':
    main()
