#!/usr/bin/env python3
"""Prepare a batch of pending candidates for Agent semantic adjudication.

Mechanical only: reads ledger, finds verbatim source lines for each label,
emits a worksheet JSONL with everything the Agent needs to decide. Does NOT
create cards, does NOT change ledger state, does NOT decide semantics.

Usage:
  python prepare_batch.py --size 30 --out worksheet-H.jsonl [--types unit person term ...]
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-i'
LEDGER = PKG / 'candidate-ledger.jsonl'

# Load all source files into line arrays keyed by repo-relative posix path.
SOURCES: dict[str, list[str]] = {}
for f in (ROOT / '02-sources').rglob('*.md'):
    SOURCES[f.relative_to(ROOT).as_posix()] = f.read_text(encoding='utf-8').split('\n')


def norm(s: str) -> str:
    return s.replace('\\', '/')


def source_path(locator: str) -> str:
    """Extract source path from locator like 02-sources/full2/full2.md:L147-L158."""
    head = locator.split(':')[0]
    return norm(head).strip()


def strip_paren(s: str) -> str:
    return re.sub(r'[（(][^)）]*[)）]', '', s).strip()


def scan(lines: list[str], needle: str) -> list[dict]:
    out = []
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        if needle in line:
            out.append({'line': i, 'text': line.strip()})
    return out


def latin_variants(label: str) -> list[str]:
    """Pull Latin-script tokens out of parenthetical annotations, e.g.
    '尤金尼亚·瓦里纳（Eugenia Vanina／Varina）' -> ['Eugenia Vanina', 'Varina']."""
    out = []
    for m in re.finditer(r'[（(]([^)）]*)[)）]', label):
        inner = m.group(1)
        for part in re.split(r'[／/、,;；]', inner):
            part = part.strip()
            if len(part) >= 4 and re.search(r'[A-Za-z]{3}', part):
                out.append(part)
    return out


def core_cn(label: str) -> str:
    """Leading Chinese run before any parenthesis, e.g.
    '阿玛西斯（图注画家）' -> '阿玛西斯'."""
    return re.split(r'[（(]', label)[0].strip()


def find_lines(src: str, label: str) -> dict:
    """Find verbatim / parenthetical-stripped source lines for a label.

    Widening ladder:
      1. declared source, full label            -> exact
      2. declared source, paren-stripped label   -> stripped
      3. ALL sources, full / stripped / cn-core / latin variants -> wide
    """
    lines = SOURCES.get(src)
    if lines is None:
        matches = [k for k in SOURCES if k.endswith(src) or src.endswith(k.rsplit('/', 1)[-1])]
        for k in matches:
            lines = SOURCES[k]
            src = k
            break
    if lines is None:
        lines = []
    exact = scan(lines, label) if label else []
    base = strip_paren(label)
    stripped = [] if (not base or base == label) else scan(lines, base)

    wide = []
    if not exact and not stripped:
        cn = core_cn(label)
        cands = [label]
        if base and base != label:
            cands.append(base)
        if cn and cn not in cands and len(cn) >= 2:
            cands.append(cn)
        cands += latin_variants(label)
        seen = set()
        for needle in cands:
            if not needle or len(needle) < 2:
                continue
            for k, ls in SOURCES.items():
                for hit in scan(ls, needle):
                    key = (k, hit['line'])
                    if key in seen:
                        continue
                    seen.add(key)
                    wide.append({'src': k, 'line': hit['line'],
                                 'text': hit['text'], 'needle': needle})
    wide.sort(key=lambda h: (h['src'], h['line']))
    return {'src_resolved': src or None, 'exact': exact[:6],
            'stripped': stripped[:6], 'wide': wide[:8]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', type=int, default=30)
    ap.add_argument('--out', required=True)
    ap.add_argument('--types', nargs='*', default=None, help='filter candidate_type / unit_type')
    ap.add_argument('--km', nargs='*', default=None, help='filter knowledge_match.status')
    args = ap.parse_args()

    rows = [json.loads(l) for l in LEDGER.read_text(encoding='utf-8').splitlines() if l.strip()]
    # queue order = ledger order; take pending only.
    picked = []
    for o in rows:
        if o.get('state') != 'pending':
            continue
        pl = o.get('payload', {})
        ut = pl.get('unit_type')
        if args.types and o.get('candidate_type') not in args.types and ut not in args.types:
            continue
        if args.km:
            k = pl.get('knowledge_match', {})
            st = k.get('status') if isinstance(k, dict) else k
            if st not in args.km:
                continue
        picked.append(o)
        if len(picked) >= args.size:
            break

    out = Path(args.out)
    if not out.is_absolute():
        out = ROOT / out
    with out.open('w', encoding='utf-8', newline='\n') as fh:
        for o in picked:
            pl = o.get('payload', {})
            prov = pl.get('provenance') or []
            loc = prov[0].get('locator', '') if prov else ''
            label = pl.get('label', '')
            hit = find_lines(source_path(loc), label) if label else {'src_resolved': None, 'exact': [], 'stripped': [], 'wide': []}
            k = pl.get('knowledge_match', {})
            rec = {
                'candidate_id': o['candidate_id'],
                'candidate_type': o.get('candidate_type'),
                'unit_type': pl.get('unit_type'),
                'label': label,
                'km_status': k.get('status') if isinstance(k, dict) else k,
                'locator': loc,
                'paraphrase': [p.get('paraphrase') for p in prov if isinstance(p, dict)],
                'summary': pl.get('summary'),
                'uncertainty': pl.get('uncertainty'),
                'evidence_ref': pl.get('evidence_ref'),
                'relation_type': pl.get('relation_type'),
                'source': hit,
            }
            fh.write(json.dumps(rec, ensure_ascii=False) + '\n')
    print(f'prepared {len(picked)} candidates -> {out}')
    from collections import Counter
    print('types:', dict(Counter(o.get('candidate_type') for o in picked)))
    print('unit_types:', dict(Counter(o.get('payload', {}).get('unit_type') for o in picked if o.get('candidate_type') == 'unit')))


if __name__ == '__main__':
    main()
