#!/usr/bin/env python3
"""Render a compact adjudication dossier from a prepare_batch worksheet.

Read-only. Shows each candidate's paraphrase plus the matched source line,
windowed around the label occurrence so long shared paragraphs do not
dominate. Purely mechanical; decides nothing.

Usage:
  python make_dossier.py --worksheet worksheet-AC.jsonl --out dossier-AC.txt
"""
from __future__ import annotations
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def win(text: str, needle: str, width: int = 85) -> str:
    if len(text) <= 2 * width + 30:
        return text
    i = text.find(needle)
    if i < 0:
        return text[: 2 * width] + '…'
    s = max(0, i - width)
    e = min(len(text), i + len(needle) + width)
    return ('…' if s > 0 else '') + text[s:e] + ('…' if e < len(text) else '')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    ws = Path(args.worksheet)
    if not ws.is_absolute():
        ws = ROOT / ws
    rows = [json.loads(l) for l in ws.read_text(encoding='utf-8').splitlines() if l.strip()]

    out: list[str] = []
    for r in rows:
        s = r['source']
        out.append('### ' + r['candidate_id'] + ' | ' + r['label'])
        out.append('    p: ' + (r['summary'] or ''))
        if r.get('uncertainty'):
            out.append('    u: ' + ' / '.join(r['uncertainty'])[:110])
        if s['exact']:
            h = s['exact'][0]
            out.append('  E L%d: %s' % (h['line'], win(h['text'], r['label'])))
        elif s['stripped']:
            base = re.sub(r'[（(][^)）]*[)）]', '', r['label']).strip()
            h = s['stripped'][0]
            out.append('  S L%d: %s' % (h['line'], win(h['text'], base)))
        elif s.get('wide'):
            for h in s['wide'][:2]:
                out.append('  W %s L%d [%s]: %s' % (
                    h['src'].split('/')[-1], h['line'], h['needle'],
                    win(h['text'], h['needle'])))
        else:
            out.append('  NO_HIT')

    dst = Path(args.out)
    if not dst.is_absolute():
        dst = ROOT / dst
    txt = '\n'.join(out)
    dst.write_text(txt, encoding='utf-8')
    print('dossier %d entries, %d chars -> %s' % (len(rows), len(txt), dst))


if __name__ == '__main__':
    main()
