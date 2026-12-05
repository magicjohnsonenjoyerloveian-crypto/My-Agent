#!/usr/bin/env python3
"""Locate source lines for `event` candidates: year + proper-noun locator.

event 队列的 label 多为编者概括（"1851年伦敦万国博览会""巴黎牌香烟海报竞赛（阿根廷）"），
整名逐字命中率实测 4/59。事件真正的源文锚点是**年份**与**专名**：

  1. 年份       label + paraphrase 里的 4 位年（及"公元前 N 年"）→ 同行命中 +40
  2. 专名       Latin 串 / 书名号 → 整名 +30
  3. 字符 bigram label+paraphrase 的 2-gram 重合 → 每 2 个 +3，上限 +30
  4. 块内优先   locator 声明的源块内行 +12

只读。不改账本、不建卡、不写知识库。

Usage:
  python locate_events.py --worksheet worksheet-AY.jsonl --out review-AY.tsv [--json review-AY.jsonl]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from locate_works import SOURCES, resolve_files, block_rng, bigrams  # noqa: E402

YEAR4 = re.compile(r'(1[0-9]{3}|20[0-9]{2})')
YEAR_BC = re.compile(r'公元前\s*([0-9]{1,4})\s*年')
LATIN = re.compile(r'[A-Za-z]{4,}')
CJK = re.compile(r'[\u4e00-\u9fff]')
SKIP = set('年月的与和及为所其该此图版一二三四五六七八九十')


def anchors_of(label: str, para: str) -> dict:
    ctx = label + ' ' + para
    years = set(YEAR4.findall(ctx))
    bcs = set(YEAR_BC.findall(ctx))
    latins = [x for x in LATIN.findall(label) if len(x) >= 4]
    grams = {g for g in bigrams(re.sub(r'[^\u4e00-\u9fff]', '', ctx)) if not set(g) <= SKIP}
    return {'years': years, 'bcs': bcs, 'latins': latins, 'grams': grams}


def score(text: str, a: dict, in_block: bool) -> tuple[int, list[str]]:
    s, hits = 0, []
    ys = [y for y in a['years'] if y in text]
    if ys:
        s += 40
        hits.append('年:' + ','.join(sorted(ys)))
    bcs = [b for b in a['bcs'] if f'公元前{b}' in text]
    if bcs:
        s += 40
        hits.append('前' + ','.join(bcs))
    for la in a['latins']:
        if la.lower() in text.lower():
            s += 30
            hits.append('la:' + la)
            break
    g = {x for x in bigrams(re.sub(r'[^\u4e00-\u9fff]', '', text)) if not set(x) <= SKIP}
    ov = len(a['grams'] & g)
    if ov >= 4:
        s += min(ov, 10) * 3
        hits.append(f'g:{ov}')
    if in_block:
        s += 12
    return (s if ys or bcs or ov >= 6 or a['latins'] else 0), hits


def locate(label: str, para: str, locator: str, topk: int = 4) -> list[dict]:
    a = anchors_of(label, para)
    path = locator.split(':')[0].replace('\\', '/').strip()
    files = resolve_files(path)
    rng = block_rng(locator)
    rows = []
    for k in files:
        lines = SOURCES[k]
        for i, raw in enumerate(lines, 1):
            text = raw.strip()
            if len(text) < 6:
                continue
            inb = bool(rng) and rng[0] <= i <= rng[1]
            sc, hits = score(text, a, inb)
            if sc <= 0:
                continue
            rows.append({'src': k, 'line': i, 'score': sc, 'hits': hits,
                         'in_block': inb, 'text': text})
    if not rows:
        for k, lines in SOURCES.items():
            if k in files:
                continue
            for i, raw in enumerate(lines, 1):
                text = raw.strip()
                if len(text) < 6:
                    continue
                sc, hits = score(text, a, False)
                if sc >= 60:
                    rows.append({'src': k, 'line': i, 'score': sc, 'hits': hits,
                                 'in_block': False, 'wide': True, 'text': text})
    rows.sort(key=lambda r: (-r['score'], len(r['text'])))
    return rows[:topk]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--json')
    args = ap.parse_args()

    ws = [json.loads(l) for l in open(args.worksheet, encoding='utf-8')]
    out = open(args.out, 'w', encoding='utf-8')
    jf = open(args.json, 'w', encoding='utf-8') if args.json else None
    stat = {'hit': 0, 'none': 0}
    for w in ws:
        para = ' / '.join([p for p in (w.get('paraphrase') or []) if p])
        rows = locate(w['label'], para, w.get('locator') or '')
        stat['hit' if rows else 'none'] += 1
        out.write(f"#### {w['candidate_id']} | {w['label']}\n")
        out.write(f"  para: {para[:220]}\n")
        for r in rows:
            tag = 'BLK' if r['in_block'] else ('WIDE' if r.get('wide') else '---')
            out.write(f"  [{r['score']:>3}][{tag}] {r['src'].split('/')[-1]}:{r['line']} "
                      f"{' '.join(r['hits'])}\n      {r['text'][:300]}\n")
        if jf:
            jf.write(json.dumps({'candidate_id': w['candidate_id'], 'rows': rows},
                                ensure_ascii=False) + '\n')
    out.close()
    if jf:
        jf.close()
    print('candidates', len(ws), 'hit', stat['hit'], 'none', stat['none'])


if __name__ == '__main__':
    main()
