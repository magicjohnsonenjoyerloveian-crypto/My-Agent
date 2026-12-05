#!/usr/bin/env python3
"""Apply Agent decisions for one batch: guard -> write cards -> ledger -> gates -> report.

Input: a decisions JSONL. Each line is one decision produced by the Agent:
{
  "candidate_id": "cand-wdhi-0001",
  "unit_id": "per-0017",
  "label": "维克多·马格林",
  "label_alt": [{"value":"Victor Margolin","script":"en","kind":"外文"}] (optional),
  "unit_type": "person",
  "card_fields": { ... type-specific fields ... },
  "provenance": [{"line": 31, "quote": "..."}],   # verbatim, label grounded
  "summary": "..." (person/place only; term uses definition),
  "decision": {"status":"approved","reason":"...","decided_by":"Agent","decided_at":"2026-12-05"},
  "state_target": "applied" | "deferred" | "blocked"
}

Mechanical steps:
1. Verify every quote is verbatim in its source line and label grounded.
2. Set decision + state=pending in ledger, refresh ledger hash.
3. Run agent_guard.py check_apply per candidate (must ALLOW).
4. Write cards (idempotent), set final state, update counts + hashes + summary.md.
5. Run body/processing/graph gates; write batch report.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import subprocess
import sys
import warnings
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-i'
LEDGER = PKG / 'candidate-ledger.jsonl'
MANIFEST = PKG / 'manifest.json'
SUMMARY = PKG / 'summary.md'
GUARD = ROOT / 'scripts/agent_guard.py'
VALIDATE_BODY = ROOT / 'scripts/validate_body_template.py'
VALIDATE_PKG = ROOT / 'scripts/validate_processing_package.py'
BUILD_GRAPH = ROOT / 'scripts/build_graph.py'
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


def q(s) -> str:
    return json.dumps(s, ensure_ascii=False)


def yaml_scalar(v) -> str:
    if v is None:
        return 'null'
    if isinstance(v, bool):
        return 'true' if v else 'false'
    if isinstance(v, (int, float)):
        return str(v)
    return q(v)


def yaml_block(key: str, value, indent: int) -> list[str]:
    """Render a key/value as YAML lines, recursing into dict / list of dict."""
    pad = ' ' * indent
    if isinstance(value, dict):
        out = [f'{pad}{key}:']
        for kk, vv in value.items():
            out.extend(yaml_block(kk, vv, indent + 2))
        return out
    if isinstance(value, list):
        out = [f'{pad}{key}:']
        for item in value:
            if isinstance(item, dict):
                sub: list[str] = []
                for kk, vv in item.items():
                    sub.extend(yaml_block(kk, vv, indent + 4))
                sub[0] = f'{pad}  - {sub[0].strip()}'
                out.extend(sub)
            else:
                out.append(f'{pad}  - {yaml_scalar(item)}')
        return out
    return [f'{pad}{key}: {yaml_scalar(value)}']


def sha(path: Path) -> str:
    return 'sha256:' + hashlib.sha256(path.read_bytes()).hexdigest()


def sync_counts(rows: list[dict], manifest: dict) -> dict:
    """Make manifest counts + summary.md + hashes consistent with ledger rows."""
    counts = Counter(r['state'] for r in rows)
    manifest['candidate_counts'].update({
        'total': len(rows),
        **{k: counts.get(k, 0) for k in ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']},
    })
    t = SUMMARY.read_text(encoding='utf-8')
    pattern = r'累计\s*\d+\s*候选[:：]\s*pending \d+、duplicate_skipped \d+、deferred \d+、blocked \d+、applied \d+'
    new = (f'累计{len(rows)}候选：pending {counts.get("pending",0)}、duplicate_skipped {counts.get("duplicate_skipped",0)}、'
           f'deferred {counts.get("deferred",0)}、blocked {counts.get("blocked",0)}、applied {counts.get("applied",0)}')
    t, nsub = re.subn(pattern, new, t)
    SUMMARY.write_text(t, encoding='utf-8', newline='\n')
    manifest['output_hashes']['candidate-ledger.jsonl'] = sha(LEDGER)
    manifest['output_hashes']['summary.md'] = sha(SUMMARY)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    return manifest['candidate_counts']


def emit_card(d: dict) -> str:
    lines = [f'unit_id: {q(d["unit_id"])}', f'label: {q(d["label"])}']
    if d.get('label_alt'):
        lines.append('label_alt:')
        for a in d['label_alt']:
            lines.append(f'  - value: {q(a["value"])}')
            lines.append(f'    script: {q(a["script"])}')
            lines.append(f'    kind: {q(a["kind"])}')
    lines.append('provenance:')
    for p in d['provenance']:
        src = p.get('source') or d.get('source') or 'full2/full2.md'
        lines.append(f'- citation: {q(src)}')
        lines.append('  locator: ' + q('行 ' + str(p['line'])))
        lines.append(f'  quote: {q(p["quote"])}')
        lines.append('  paraphrase: null')
        if p.get('label_basis'):
            lines.append(f'  label_basis: {q(p["label_basis"])}')
    for k, v in (d.get('card_fields') or {}).items():
        lines.extend(yaml_block(k, v, 0))
    if d.get('summary'):
        lines.append(f'summary: {q(d["summary"])}')
    lines.append('version: 1')
    lines.append('evidence_status: 二次')
    return '\n'.join(lines) + '\n'


def run_gates() -> None:
    body = subprocess.run([sys.executable, str(VALIDATE_BODY)], capture_output=True, text=True)
    print('body gate: FAIL lines =', len([l for l in body.stdout.splitlines() if l.startswith('FAIL')]))
    if body.returncode != 0:
        print(body.stdout[-2000:], body.stderr[-1000:])
    pkg = subprocess.run([sys.executable, str(VALIDATE_PKG), str(PKG)], capture_output=True, text=True)
    result = [l for l in pkg.stdout.splitlines() if l.startswith('RESULT')]
    print('processing gate:', result[0] if result else pkg.stdout[-500:])
    g = subprocess.run([sys.executable, str(BUILD_GRAPH)], capture_output=True, text=True)
    print('graph:', g.stdout.splitlines()[0] if g.stdout else '(no output)')


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--decisions', required=True)
    ap.add_argument('--batch', required=True, help='batch label e.g. H')
    args = ap.parse_args()

    decisions = [json.loads(l) for l in Path(args.decisions).read_text(encoding='utf-8').splitlines() if l.strip()]
    rows = [json.loads(l) for l in LEDGER.read_text(encoding='utf-8').splitlines() if l.strip()]
    by_id = {r['candidate_id']: r for r in rows}

    # Idempotency: if every decision is already at its target state, the batch
    # was applied in a prior run. Re-sync summary/hashes then only run gates.
    already = all(by_id[d['candidate_id']]['state'] == d.get('state_target', 'applied') for d in decisions)
    if already:
        c = sync_counts(rows, json.loads(MANIFEST.read_text(encoding='utf-8')))
        print(f'ALREADY APPLIED: re-synced summary + hashes; counts {c}')
        run_gates()
        return

    # Step 1: verify quotes verbatim + label grounded + target paths valid.
    for d in decisions:
        cid = d['candidate_id']
        assert cid in by_id, f'unknown candidate {cid}'
        row = by_id[cid]
        # Idempotent: allow re-run after a partial failure. Only accept states
        # that are consistent with this batch's own decision (pending or target).
        allowed_states = {'pending', d.get('state_target', 'applied')}
        assert row['state'] in allowed_states, f'{cid} state={row["state"]}, expected one of {allowed_states}'
        if d.get('state_target') == 'applied':
            src = d.get('source') or (row.get('payload', {}).get('provenance') or [{}])[0].get('locator', '').split(':')[0]
            grounded = False
            for p in d['provenance']:
                lines = SOURCES.get(src, [])
                ln = p['line']
                assert 1 <= ln <= len(lines), f'{cid}: line {ln} out of range in {src}'
                assert p['quote'] in lines[ln - 1], f'{cid}: quote not verbatim at {src}:{ln}'
                if d['label'] in p['quote']:
                    grounded = True
            basis = any(
                (p.get('label_basis') == '编者概括') for p in d['provenance'])
            if not grounded and d['unit_type'] != 'term' and not basis:
                raise AssertionError(f'{cid}: label not grounded in any quote')
            if not grounded and d['unit_type'] == 'term':
                warnings.warn(f'{cid}: term label not verbatim in quote (changeset AI)')
            ut = d['unit_type']
            assert ut in DIRS and d['unit_id'].startswith(PREFIX[ut] + '-'), f'{cid}: unit_id/type mismatch'

    # Step 2: set decisions approved + state pending in ledger, refresh hash.
    for d in decisions:
        row = by_id[d['candidate_id']]
        dec = d.get('decision') or {'status': 'approved', 'reason': 'Agent semantic adjudication',
                                    'decided_by': 'Agent', 'decided_at': '2026-12-05'}
        row['decision'] = dec
        row['state'] = 'pending'
    LEDGER.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n', encoding='utf-8', newline='\n')
    # Sync counts to gate-time (pending) state so guard's package gate sees a consistent package.
    sync_counts(rows, json.loads(MANIFEST.read_text(encoding='utf-8')))

    # Step 3: pre-write guard for every applied candidate.
    for d in decisions:
        if d.get('state_target') != 'applied':
            continue
        target = f'04-knowledge/{DIRS[d["unit_type"]]}/{d["unit_id"]}.yaml'
        cmd = [sys.executable, str(GUARD), 'check', '--package', str(PKG),
               '--action', 'apply', '--candidate-id', d['candidate_id'],
               '--target', target, '--json']
        # Agent type adjudication (contract §6.8 / §6.10): when a bibliography
        # entry is re-adjudicated from publication to work, declare the effective
        # type explicitly. Guard uses effective_type = unit_type or payload_type.
        if by_id[d['candidate_id']].get('candidate_type') == 'unit':
            cmd += ['--unit-type', d['unit_type']]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        out = json.loads(proc.stdout)
        if not out.get('allowed'):
            print(f'GUARD DENY {d["candidate_id"]}: {out.get("reasons")}')
            sys.exit(2)
    print(f'guard: {sum(1 for d in decisions if d.get("state_target")=="applied")}/{sum(1 for d in decisions if d.get("state_target")=="applied")} ALLOW')

    # Step 4: write cards (idempotent) + set final states.
    written = 0
    for d in decisions:
        cid = d['candidate_id']
        if d.get('state_target') == 'applied':
            target = ROOT / f'04-knowledge/{DIRS[d["unit_type"]]}/{d["unit_id"]}.yaml'
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(emit_card(d), encoding='utf-8', newline='\n')
                written += 1
            by_id[cid]['target_ref'] = f'04-knowledge/{DIRS[d["unit_type"]]}/{d["unit_id"]}.yaml'
        by_id[cid]['state'] = d.get('state_target', 'applied')
    LEDGER.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n', encoding='utf-8', newline='\n')

    final_counts = sync_counts(rows, json.loads(MANIFEST.read_text(encoding='utf-8')))
    print(f'wrote {written} cards; counts {final_counts}')

    # Step 5: gates.
    run_gates()


if __name__ == '__main__':
    main()
