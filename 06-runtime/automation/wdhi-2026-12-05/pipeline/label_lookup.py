#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""label_lookup.py —— 全库 label 查重（只读，供 Agent 裁决参考）

用法:
    python label_lookup.py "勒·柯布西耶" "包豪斯" ...
    python label_lookup.py --file labels.txt      # 每行一个
    python label_lookup.py --file labels.json     # ["a","b"] 或 {"a":null}

输出：每个待查 label 在 04-knowledge 卡片 label/label_alt 与各包账本 applied
候选中的命中（含 uid、类型、源行），无命中则标 NOVEL。
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
KD = ROOT / '04-knowledge'
PROC = ROOT / '03-processing'


def unquote(s: str) -> str:
    s = s.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.strip()


def load_cards():
    idx = {}
    for p in KD.rglob('*.yaml'):
        if p.name == 'types.yaml':
            continue
        label, alts = None, []
        for line in p.read_text(encoding='utf-8').splitlines():
            t = line.strip()
            if t.startswith('label:'):
                label = unquote(t[len('label:'):])
            elif t.startswith('- value:'):
                alts.append(unquote(t.split('value:', 1)[1]))
        if label:
            idx.setdefault(label, []).append((p.parent.name, p.stem, 'label', ''))
        for a in alts:
            if a:
                idx.setdefault(a, []).append((p.parent.name, p.stem, 'alt', label))
    return idx


def load_ledger():
    idx = {}
    for pkg in PROC.glob('*'):
        lp = pkg / 'candidate-ledger.jsonl'
        if not lp.exists():
            continue
        for line in lp.read_text(encoding='utf-8').splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
            except Exception:
                continue
            if r.get('state') != 'applied':
                continue
            pl = r.get('payload') or {}
            lb = pl.get('label')
            if lb:
                idx.setdefault(lb, []).append((pkg.name, r.get('unit_id'), r.get('line')))
    return idx


def main():
    args = sys.argv[1:]
    labels = []
    if args and args[0] == '--file':
        p = Path(args[1])
        txt = p.read_text(encoding='utf-8')
        if p.suffix == '.json':
            d = json.loads(txt)
            labels = list(d) if isinstance(d, (list, dict)) else []
        else:
            labels = [l.strip() for l in txt.splitlines() if l.strip()]
    else:
        labels = args

    cards = load_cards()
    led = load_ledger()
    for lb in labels:
        hits = cards.get(lb, [])
        lhs = led.get(lb, [])
        print(f'== {lb}')
        if not hits and not lhs:
            print('   NOVEL')
        for t, uid, kind, base in hits:
            extra = f' (作别名 of {base})' if kind == 'alt' else ''
            print(f'   CARD {t}/{uid}{extra}')
        for pkg, uid, ln in lhs:
            print(f'   LEDGER {pkg} {uid} line={ln}')


if __name__ == '__main__':
    main()
