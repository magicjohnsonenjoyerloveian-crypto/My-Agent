#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""preflight_decisions.py —— 裁决 JSONL 机械预检（只读）

用法:
    python preflight_decisions.py --chapter 第22章法国 decisions-22-A.jsonl [more...]

检查项:
 1. line 在源文件行数范围内
 2. quote 逐字出现在该源行（去空白后包含）
 3. label 在 quote 内（term 类型豁免）
 4. unit_type 在 13 类内
 5. 各类型必填字段（机械部分）
 6. state / decision.status / knowledge_match.status 枚举合法
 7. 同一 JSONL 内 uid 冲突、同 label+line 重复
"""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

PIPE = Path(__file__).resolve().parent
ROOT = PIPE.parents[3]
PROC = ROOT / '03-processing'
SRC = ROOT / '02-sources'

from wdhi2_apply import quote_frag

TYPES = {'person', 'work', 'institution', 'term', 'event', 'place',
         'architecture', 'polity', 'archive', 'family', 'procedure',
         'claim', 'evidence'}
ALLOWED_KM = {'novel', 'existing_target', 'potential_duplicate',
              'potential_conflict', 'undetermined'}


def find_source(chapter):
    d = None
    for p in PROC.iterdir():
        if p.is_dir() and chapter in p.name:
            d = p
            break
    if d is None:
        sys.exit(f'[ERR] 找不到处理包: {chapter}')
    smap = d / 'source-map.jsonl'
    seen = []
    for line in smap.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        sf = r.get('source_file')
        if sf and sf not in seen:
            seen.append(sf)
    return d, [(sf, ROOT / sf) for sf in seen]


def norm(s):
    return ''.join(s.split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapter', required=True)
    ap.add_argument('files', nargs='+')
    a = ap.parse_args()

    pkg, srcs = find_source(a.chapter)
    by_fid = {}
    for fid, p in srcs:
        if not p.exists():
            print(f'[WARN] 源文件不存在 {p}')
            continue
        by_fid[fid] = p.read_text(encoding='utf-8', errors='replace').splitlines()

    errs = []
    seen_uid = defaultdict(list)
    seen_key = defaultdict(list)
    total = 0

    for f in a.files:
        fp = PIPE / f if not Path(f).is_absolute() else Path(f)
        for i, raw in enumerate(fp.read_text(encoding='utf-8').splitlines(), 1):
            if not raw.strip():
                continue
            total += 1
            d = json.loads(raw)
            tag = f'{fp.name}:{i} {d.get("unit_id") or d.get("label")}'

            ut = d.get('unit_type')
            if ut not in TYPES:
                errs.append(f'{tag} unit_type 非法: {ut}')
            st = d.get('state_target') or d.get('state') or 'applied'
            if st not in {'applied', 'duplicate_skipped', 'deferred', 'blocked'}:
                errs.append(f'{tag} state 非法: {st}')
            ds = (d.get('decision') or {}).get('status')
            if ds not in {'approved', 'rejected', 'deferred'}:
                errs.append(f'{tag} decision.status 非法: {ds}')
            km = (d.get('knowledge_match') or {}).get('status', 'novel')
            if ut not in {'claim', 'evidence'} and km not in ALLOWED_KM:
                errs.append(f'{tag} knowledge_match.status 非法: {km}')

            if st != 'applied':
                continue

            fid = d.get('source_file')
            ln = d.get('line')
            if not fid or ln is None:
                errs.append(f'{tag} 缺 source_file/line')
                continue
            lines = by_fid.get(fid)
            if lines is None:
                errs.append(f'{tag} 未知 source_file_id: {fid}')
                continue
            if not (1 <= ln <= len(lines)):
                errs.append(f'{tag} line 越界 {ln} (共 {len(lines)})')
                continue
            src = norm(lines[ln - 1])
            lb = d.get('label') or ''
            raw_q = d.get('quote') or ''
            if not raw_q:
                raw_q = quote_frag(lines[ln - 1], lb)
            q = norm(raw_q)
            if not q:
                errs.append(f'{tag} 缺 quote')
            elif q not in src:
                # 给出最接近提示
                errs.append(f'{tag} quote 不在源行 {fid}:{ln}  quote={q[:40]}')

            if not lb:
                errs.append(f'{tag} 缺 label')
            elif ut != 'term' and norm(lb) not in q:
                errs.append(f'{tag} label 不在 quote: {lb}')

            # 必填机械字段（顶层或 card_fields 均可）
            cf = d.get('card_fields') or {}

            def has(k):
                return d.get(k) or cf.get(k)

            if ut == 'work' and not has('work_kind'):
                errs.append(f'{tag} work 缺 work_kind')
            if ut == 'place' and not has('place_kind'):
                errs.append(f'{tag} place 缺 place_kind')
            if ut == 'event':
                if not has('event_kind'):
                    errs.append(f'{tag} event 缺 event_kind')
                if not has('occurred_at'):
                    errs.append(f'{tag} event 缺 occurred_at')
            if ut == 'term' and not has('term_kind'):
                errs.append(f'{tag} term 缺 term_kind')
            if ut == 'institution' and not has('institution_kind'):
                errs.append(f'{tag} institution 缺 institution_kind')
            if ut == 'architecture':
                if not has('function_primary'):
                    errs.append(f'{tag} ach 缺 function_primary')
                if not has('construction_phases'):
                    errs.append(f'{tag} ach 缺 construction_phases')
            if ut == 'polity':
                if not has('authority_bearer_refs'):
                    errs.append(f'{tag} polity 缺 authority_bearer_refs')
                if not has('legitimation'):
                    errs.append(f'{tag} polity 缺 legitimation')

            uid = d.get('unit_id')
            if uid:
                if not uid.startswith({'person': 'per-', 'work': 'wrk-',
                                       'institution': 'ins-', 'term': 'trm-',
                                       'event': 'evt-', 'place': 'plc-',
                                       'architecture': 'ach-', 'polity': 'pol-',
                                       'family': 'fam-', 'archive': 'arc-',
                                       'procedure': 'prc-'}.get(ut, '??')):
                    errs.append(f'{tag} uid 前缀与类型不符: {uid}')
                seen_uid[uid].append((tag, st))
            seen_key[(lb, fid, ln)].append(tag)

    for uid, tags in seen_uid.items():
        applied = [t for t, st in tags if st == 'applied']
        if len(applied) > 1:
            errs.append(f'[DUP-UID] {uid}: {applied}')
    for k, tags in seen_key.items():
        if len(tags) > 1 and k[0]:
            errs.append(f'[DUP-LABEL] {k[0]} @ {k[1]}:{k[2]}: {tags}')

    print(f'检查 {total} 条，问题 {len(errs)} 项')
    for e in errs:
        print(' -', e)
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main())
