#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mkdec.py —— 裁决 JSONL 序列化助手（语义全由调用脚本给定，此处只做机械工作）

调用：
    from mkdec import emit
    emit('B', rows)
rows: [(line, unit_type, label, alt_en, summary, extra_dict), ...]
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PIPE = Path(__file__).resolve().parent

PREFIX = {'person': 'per', 'work': 'wrk', 'institution': 'ins', 'term': 'trm',
          'event': 'evt', 'place': 'plc', 'architecture': 'ach', 'family': 'fam',
          'polity': 'pol', 'archive': 'arc', 'procedure': 'prc'}
DIR = {'person': 'persons', 'work': 'works', 'institution': 'institutions',
       'term': 'terms', 'event': 'events', 'place': 'places',
       'architecture': 'architectures', 'family': 'families',
       'polity': 'polities', 'archive': 'other-pool', 'procedure': 'procedures'}


def _lib_max():
    out = {}
    for t, d in DIR.items():
        p = ROOT / '04-knowledge' / d
        mx = 0
        if p.exists():
            for f in p.glob('*.yaml'):
                m = re.match(rf'{PREFIX[t]}-(\d+)', f.stem)
                if m:
                    mx = max(mx, int(m.group(1)))
        out[t] = mx + 1
    return out


def _dec_max():
    out = {}
    for f in PIPE.glob('decisions-*.jsonl'):
        for line in f.read_text(encoding='utf-8').splitlines():
            if not line.strip():
                continue
            try:
                d = json.loads(line)
            except Exception:
                continue
            ut = d.get('unit_type')
            uid = d.get('unit_id') or ''
            m = re.match(rf'{PREFIX.get(ut, "zzz")}-(\d+)', uid)
            if m and d.get('state_target', 'applied') == 'applied':
                out[ut] = max(out.get(ut, 0), int(m.group(1)))
    return out


def _resolve(obj, m):
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            obj[k] = _resolve(v, m)
        return obj
    if isinstance(obj, list):
        return [_resolve(x, m) for x in obj]
    if isinstance(obj, str) and obj.startswith('@'):
        key = obj[1:]
        return m.get(key, f'unresolved: 源文所载「{key}」本批无对应卡')
    return obj


def emit(batch, rows, chapter_dir=None, src_rel=None, seq_base=None, num=24):
    # 容错：允许省略 alt 写成 5 元组 (ln, ut, label, summ, extra)
    rows = [r if len(r) == 6 else (r[0], r[1], r[2], '', r[3], r[4]) for r in rows]
    lines = (ROOT / src_rel).read_text(encoding='utf-8').splitlines()
    start = _lib_max()
    prev = _dec_max()
    for t, v in prev.items():
        start[t] = max(start.get(t, 1), v + 1)
    seq = dict(start)
    out, errs = [], []
    for i, (ln, ut, label, alt, summ, extra) in enumerate(rows, 1):
        raw = lines[ln - 1] if 0 < ln <= len(lines) else ''
        if label not in raw:
            errs.append(f'{i} {ut} {label} 不在行 {ln}')
        dup = (extra or {}).get('_dup')
        if dup:
            uid = dup
        else:
            uid = f"{PREFIX[ut]}-{seq[ut]:04d}"
            seq[ut] += 1
        alts = []
        if alt:
            alts.append({'value': alt, 'script': 'en', 'kind': '外文'})
        for a in (extra or {}).get('label_alt_extra', []):
            alts.append({'value': a, 'script': 'zh', 'kind': '异名'})
        cf = {k: v for k, v in (extra or {}).items()
              if not k.startswith('_') and k != 'label_alt_extra'}
        d = {
            'candidate_id': f'cand-wdhi2-{num}-{batch}-{i:03d}',
            'unit_type': ut,
            'unit_id': uid,
            'label': label,
            'label_alt': alts,
            'source_file': src_rel,
            'line': ln,
            'quote': '',
            'definition': summ if ut == 'term' else None,
            'card_fields': cf,
            'decision': {'status': 'approved', 'reason': '源文述及，建卡',
                         'decided_by': 'Agent', 'decided_at': '2026-12-07'},
            'state_target': 'applied',
        }
        if dup:
            d['state_target'] = 'duplicate_skipped'
            d['knowledge_match'] = {'status': 'existing_target', 'target_refs': [dup],
                                    'notes': (extra.get('_dup_note') or '库内已有同实体卡')}
            d['decision']['reason'] = '库内已有同实体卡，不重复建卡'
        if extra and extra.get('definition'):
            d['definition'] = extra.pop('definition')
        if d.get('definition') is None:
            d.pop('definition', None)
        out.append(d)
    amap = {d['label']: d['unit_id'] for d in out}
    for d in out:
        d['card_fields'] = _resolve(d.get('card_fields') or {}, amap)
    if errs:
        print('LABEL 校验失败：')
        for e in errs:
            print(' -', e)
        return 1
    p = PIPE / f'decisions-{num}-{batch}.jsonl'
    p.write_text('\n'.join(json.dumps(x, ensure_ascii=False) for x in out) + '\n', encoding='utf-8')
    print(f'wrote {len(out)} -> {p.name}')
    return 0
