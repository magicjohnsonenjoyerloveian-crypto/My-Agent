#!/usr/bin/env python3
"""写回后按新 frag_around 重算 AY 批（event）卡片 summary。

起因：frag_around 旧版对超长句从 label 前 30 字硬切，出现「y Cole），他是一名公务员…」
这类断在拉丁名中间的引文。本脚本只重写 summary 一行，其余字段不动。

Usage: python fix_cards_AY.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adj_entity_data import SOURCES, frag_around, best_sentence, BATCH_DIR, ROOT  # noqa: E402

CARDS = ROOT / '04-knowledge/events'


def build_summary(d: dict) -> str:
    prov = d['provenance']
    main = prov[0]
    src = main.get('source') or d['source']
    line_no = main['line']
    text = SOURCES[src][line_no - 1]
    label = d['label']
    frag = frag_around(text, label) if label in text else best_sentence(text, label, 150)
    if frag:
        frag = frag.rstrip('。 ')
    basis = main.get('label_basis') or d.get('label_basis')
    prefix = (f'源文未给专名，本卡 label 取编者概括名「{label}」，'
              if basis == '编者概括' else f'源文述及{label}，')
    extra = [p['line'] for p in prov[1:]]
    tail = f'另见行 {", ".join(str(x) for x in extra)}。 ' if extra else ''
    s = (f'{prefix}该处原文作：“{frag}”。 {tail}依据：行 {line_no}'
         if frag else f'{prefix} {tail}依据：行 {line_no}')
    if len(s) > 300:
        body = s[:285]
        cut = max(body.rfind('。'), body.rfind('”'), body.rfind('；'))
        if cut > 120:
            body = body[:cut + 1]
        s = body.rstrip('，、； ') + f'…… 依据：行 {line_no}'
    return s


def main() -> None:
    ds = [json.loads(l) for l in (BATCH_DIR / 'decisions-AY.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    n = 0
    for d in ds:
        if d.get('state_target') != 'applied':
            continue
        p = CARDS / f"{d['unit_id']}.yaml"
        if not p.exists():
            print('MISSING', p)
            continue
        text = p.read_text(encoding='utf-8')
        new = build_summary(d)
        text2, k = re.subn(r'(?m)^summary: .*$', 'summary: ' + json.dumps(new, ensure_ascii=False), text)
        if not k:
            print('NO SUMMARY LINE', p)
            continue
        if text2 != text:
            p.write_text(text2, encoding='utf-8', newline='\n')
            n += 1
    print('rewrote summaries:', n)


if __name__ == '__main__':
    main()
