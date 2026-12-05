#!/usr/bin/env python3
"""Build a decisions JSONL from Agent adjudications + a prepare_batch worksheet.

Mechanical only: allocate unit_ids, extract verbatim source lines, and assert
label grounding. All semantics (final label, type adjudication, summary,
reason, applied/deferred/blocked) come from the adjudications file written by
the Agent. This script never decides semantics.

Usage:
  python build_decisions.py --worksheet worksheet-I.jsonl \
      --adjudications adj-I.jsonl --out decisions-I.jsonl
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
LEDGER = ROOT / '03-processing/2026-margolin-world-design-history-i/candidate-ledger.jsonl'
KNOWLEDGE = ROOT / '04-knowledge'
DIRS = {
    'person': 'persons', 'publication': 'publications', 'institution': 'institutions',
    'term': 'terms', 'place': 'places', 'work': 'works', 'archive': 'archives',
    'event': 'events', 'architecture': 'architectures', 'polity': 'polities',
    'family': 'families', 'procedure': 'procedures', 'civilization': 'civilizations',
}
PREFIX = {
    'person': 'per', 'publication': 'pub', 'institution': 'ins', 'term': 'trm',
    'place': 'plc', 'work': 'wrk', 'archive': 'arv', 'event': 'evt',
    'architecture': 'ach', 'polity': 'pol', 'family': 'fam', 'procedure': 'prc',
    'civilization': 'civ',
}
SOURCES: dict[str, list[str]] = {}
for f in (ROOT / '02-sources').rglob('*.md'):
    SOURCES[f.relative_to(ROOT).as_posix()] = f.read_text(encoding='utf-8').split('\n')


def next_seq(unit_type: str) -> int:
    d = KNOWLEDGE / DIRS[unit_type]
    mx = 0
    if d.exists():
        for p in d.glob(f'{PREFIX[unit_type]}-*.yaml'):
            m = re.search(r'-(\d+)\.yaml$', p.name)
            if m:
                mx = max(mx, int(m.group(1)))
    return mx + 1


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--adjudications', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--date', default='2026-12-05')
    args = ap.parse_args()

    ws_path = Path(args.worksheet)
    if not ws_path.is_absolute():
        ws_path = ROOT / ws_path
    adj_path = Path(args.adjudications)
    if not adj_path.is_absolute():
        adj_path = ROOT / adj_path

    ws = {o['candidate_id']: o for o in (
        json.loads(l) for l in ws_path.read_text(encoding='utf-8').splitlines() if l.strip())}
    adjs = [json.loads(l) for l in adj_path.read_text(encoding='utf-8').splitlines() if l.strip()]
    states = {r['candidate_id']: r['state'] for r in (
        json.loads(l) for l in LEDGER.read_text(encoding='utf-8').splitlines() if l.strip())}

    seq: dict[str, int] = {}
    first: dict[str, int] = {}
    out: list[dict] = []
    for a in adjs:
        cid = a['candidate_id']
        assert cid in ws, f'{cid}: not in worksheet'
        assert states.get(cid) == 'pending', f'{cid}: ledger state={states.get(cid)!r}, expected pending'
        st = a.get('state_target', 'applied')
        base = {
            'candidate_id': cid,
            'decision': {
                'status': a.get('decision_status', 'approved'),
                'reason': a['reason'],
                'decided_by': 'Agent',
                'decided_at': args.date,
            },
            'state_target': st,
        }
        if st != 'applied':
            out.append(base)
            continue

        src = a.get('source') or ws[cid]['source'].get('src_resolved')
        assert src in SOURCES, f'{cid}: source {src!r} not resolvable'
        lines = SOURCES[src]
        ut = a['unit_type']
        assert ut in DIRS, f'{cid}: unknown unit_type {ut!r}'
        label = a['label']
        basis = a.get('label_basis')
        prov = []
        grounded = False
        for n in a['lines']:
            assert 1 <= n <= len(lines), f'{cid}: line {n} out of range in {src}'
            text = lines[n - 1]
            entry = {'line': n, 'quote': text}
            if basis:
                entry['label_basis'] = basis
            prov.append(entry)
            if label in text:
                grounded = True
        if not grounded and ut != 'term' and basis != '编者概括':
            # changeset AI：term 的 label 允许为规范化术语。
            # changeset AJ：源文无专名时 label 可取编者概括名，须标 label_basis。
            raise AssertionError(
                f'{cid}: label {label!r} not verbatim in any selected source line')
        if basis == '编者概括':
            narr_key = 'definition' if ut == 'term' else 'summary'
            assert '源文未给专名' in str(a.get(narr_key) or ''), \
                f'{cid}: label_basis=编者概括 但 {narr_key} 未注明「源文未给专名」'
        if ut not in seq:
            seq[ut] = next_seq(ut)
            first[ut] = seq[ut]
        uid = f'{PREFIX[ut]}-{seq[ut]:04d}'
        seq[ut] += 1
        if ut == 'term':
            # term 卡契约：definition 是唯一叙述出口，不设 summary 字段。
            cf = dict(a.get('card_fields') or {})
            narr = cf.get('definition') or a.get('definition')
            assert narr, f'{cid}: term requires definition'
            assert re.search(r'依据：\s*行\s*\d+\s*$', narr), \
                f'{cid}: definition must end with a single 依据：行 N'
            cf['definition'] = narr
            base.update({
                'unit_id': uid, 'label': label, 'unit_type': ut, 'source': src,
                'provenance': prov, 'card_fields': cf,
            })
        else:
            assert re.search(r'依据：\s*行\s*\d+\s*$', a['summary']), \
                f'{cid}: summary must end with a single 依据：行 N'
            base.update({
                'unit_id': uid,
                'label': label,
                'unit_type': ut,
                'source': src,
                'provenance': prov,
                'card_fields': a.get('card_fields', {}),
                'summary': a['summary'],
            })
        if a.get('label_alt'):
            base['label_alt'] = a['label_alt']
        out.append(base)

    out_path = Path(args.out)
    if not out_path.is_absolute():
        out_path = ROOT / out_path
    out_path.write_text('\n'.join(json.dumps(o, ensure_ascii=False) for o in out) + '\n',
                        encoding='utf-8', newline='\n')
    applied = sum(1 for o in out if o['state_target'] == 'applied')
    print(f'built {len(out)} decisions -> {out_path}')
    print(f'applied={applied}, deferred={sum(1 for o in out if o["state_target"]=="deferred")}, '
          f'blocked={sum(1 for o in out if o["state_target"]=="blocked")}')
    print('allocated ids:', {k: f'{PREFIX[k]}-{first[k]:04d}..{PREFIX[k]}-{seq[k]-1:04d}' for k in seq})


if __name__ == '__main__':
    main()
