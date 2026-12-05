#!/usr/bin/env python3
"""Batch G write-back: 4 chapter-2 term candidates.

Precondition: pre-write guard ALLOW for all 4 candidates (verified separately).
Source-backed only; all quotes verbatim from 02-sources/full2/full2.md.
"""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-i'
TDIR = ROOT / '04-knowledge/terms'
SRC = (ROOT / '02-sources/full2/full2.md').read_text(encoding='utf-8').split('\n')


def line(n: int) -> str:
    return SRC[n - 1]


def q(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


CARDS = [
    dict(
        cid='cand-wdhi-0272', uid='trm-0058', label='奥贝德碗', kind='器物名',
        prov=[
            (18, '图 2.01: 奥贝德碗, 出自《Tell Abr》, 叙利亚, 公元前 4500 年。'),
            (15, '在奥贝德时期，工匠们创造了彩陶，包括广泛分布在整个地区深度各异的碗(图2.01)。'),
        ],
        definition='图注标为叙利亚Tell Abr出土、公元前4500年的奥贝德碗；正文记奥贝德时期工匠创造的彩陶包括广泛分布于该地区、深度各异的碗。图注中的《Tell Abr》照录，不作出版物解；制作/上釉细节见正文对彩陶两道工序的说明。',
        summary='图注标为叙利亚Tell Abr出土、公元前4500年的奥贝德碗；正文记奥贝德时期彩陶包含广泛分布、深度各异的碗。 依据：行 18',
    ),
    dict(
        cid='cand-wdhi-0372', uid='trm-0059', label='磨光薄壁黑陶', kind='器物名',
        prov=[
            (176, '该文化以高水平的陶匠而闻名，他们擅长制作带有优雅长柄的磨光薄壁黑陶。'),
        ],
        definition='原文记为龙山文化陶匠擅长的陶器，特征为优雅长柄、经磨光、胎壁薄、呈黑色。label 采用源文逐字形式「磨光薄壁黑陶」。',
        summary='龙山文化陶匠擅长的陶器，带优雅长柄、磨光、薄壁、黑色。label 采用源文逐字形式。 依据：行 176',
    ),
    dict(
        cid='cand-wdhi-0383', uid='trm-0060', label='饕餮', kind='概念',
        prov=[
            (188, '虽然“饕餮”一词可能是用来描述商朝时期的兽面形象，但它也有可能是在较晚年代才被设计出来的。'),
        ],
        definition='原文将其与商朝礼器上的兽面形象相联系，并指出该词可能是较晚年代才被设计出来的；称谓年代保留两说，不写成定论。label 采用源文逐字形式「饕餮」。',
        summary='原文记“饕餮”一词可能用于描述商朝兽面形象，也可能在较晚年代才出现；称谓年代两说并存。 依据：行 188',
    ),
    dict(
        cid='cand-wdhi-0387', uid='trm-0061', label='古文（古代图形文字）', kind='概念',
        prov=[
            (208, '与甲骨文相关的一种文字是古文（古代图形文字），它是一种在商朝晚期和周朝早期铭文中发现的文字。'),
        ],
        definition='原文称与甲骨文相关的一种文字，见于商朝晚期与周朝早期铭文，亦称古代图形文字。label 采用源文逐字形式「古文（古代图形文字）」。',
        summary='与甲骨文相关的一种文字，见于商朝晚期和周朝早期铭文，又称古代图形文字。 依据：行 208',
    ),
]

for c in CARDS:
    ok = False
    for n, quote in c['prov']:
        assert quote in line(n), f"{c['uid']}: quote not verbatim at L{n}"
        if c['label'] in quote:
            ok = True
    assert ok, f"{c['uid']}: label not grounded in any quote"

for c in CARDS:
    target = TDIR / f'{c["uid"]}.yaml'
    if target.exists():
        print('skip (already written)', c['uid'])
        continue
    lines = [f'unit_id: {q(c["uid"])}', f'label: {q(c["label"])}', 'provenance:']
    for n, quote in c['prov']:
        lines.append('- citation: full2/full2.md')
        lines.append(f'  locator: {q(f"行 {n}")}')
        lines.append(f'  quote: {q(quote)}')
        lines.append('  paraphrase: null')
    # term contract: definition is the only narrative outlet; no summary field.
    evidence = c['summary'].split(' 依据：')[-1]
    definition = c['definition'] + (' 依据：' + evidence if ' 依据：' in c['summary'] else '')
    lines.append(f'definition: {q(definition)}')
    lines.append(f'term_kind: {q(c["kind"])}')
    lines.append('version: 1')
    lines.append('evidence_status: 二次')
    target.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print('wrote', c['uid'])

ledger = PKG / 'candidate-ledger.jsonl'
rows = [json.loads(l) for l in ledger.read_text(encoding='utf-8').splitlines() if l.strip()]
by_id = {r['candidate_id']: r for r in rows}
for c in CARDS:
    r = by_id[c['cid']]
    assert r['state'] == 'pending' and r['decision']['status'] == 'approved'
    r['state'] = 'applied'
    r['target_ref'] = f'04-knowledge/terms/{c["uid"]}.yaml'
ledger.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n', encoding='utf-8', newline='\n')

m = json.loads((PKG / 'manifest.json').read_text(encoding='utf-8'))
counts = {}
for r in rows:
    counts[r['state']] = counts.get(r['state'], 0) + 1
m['candidate_counts'].update({
    'total': len(rows),
    **{k: counts.get(k, 0) for k in ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']},
})
m['output_hashes']['candidate-ledger.jsonl'] = 'sha256:' + hashlib.sha256(ledger.read_bytes()).hexdigest()

sm = PKG / 'summary.md'
t = sm.read_text(encoding='utf-8')
t = t.replace('pending 4706、duplicate_skipped 43、deferred 3、blocked 32、applied 50',
              'pending 4702、duplicate_skipped 43、deferred 3、blocked 32、applied 54')
sm.write_text(t, encoding='utf-8', newline='\n')
m['output_hashes']['summary.md'] = 'sha256:' + hashlib.sha256(sm.read_bytes()).hexdigest()
(PKG / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print('counts:', m['candidate_counts'])
print('summary count occurrences:', t.count('pending 4702'))
