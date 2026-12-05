#!/usr/bin/env python3
"""Batch F write-back: 6 chapter-2 place candidates.

Precondition: pre-write guard ALLOW for all 6 candidates (verified separately).
Source-backed only; all quotes verbatim from 02-sources/full2/full2.md.
"""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-i'
PDIR = ROOT / '04-knowledge/places'
SRC = (ROOT / '02-sources/full2/full2.md').read_text(encoding='utf-8').split('\n')


def line(n: int) -> str:
    return SRC[n - 1]


def q(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


CARDS = [
    dict(
        cid='cand-wdhi-0268', uid='plc-0005', label='美索不达米亚',
        label_alt=[{'value': 'Mesopotamia', 'script': 'en', 'kind': '外文'}],
        kind='区域',
        prov=[
            (13, '归于“文明”概念下的生活方式首次出现于底格里斯河和幼发拉底河附近的美索不达米亚，即现今叙利亚和土耳其的一部分以及伊拉克的大部分地区。'),
        ],
        summary='原文将美索不达米亚定位于底格里斯河和幼发拉底河附近，即今叙利亚和土耳其的一部分、伊拉克的大部分地区；并称其南部的苏美尔是首个出现文字的早期文明地。区域概述不等同单一政权。 依据：行 13',
    ),
    dict(
        cid='cand-wdhi-0275', uid='plc-0006', label='新月沃地',
        label_alt=[{'value': 'Fertile Crescent', 'script': 'en', 'kind': '外文'}],
        kind='区域',
        prov=[
            (76, '定居于包括美索不达米亚的新月沃地（Fertile Crescent）的其他民族中包括腓尼基人（Phoenicians）。'),
        ],
        summary='原文以新月沃地指包括美索不达米亚的区域，腓尼基人定居于此并占领西部地区（今黎巴嫩及叙利亚、以色列部分地区）。此为区域概念，不是政体。 依据：行 76',
    ),
    dict(
        cid='cand-wdhi-0277', uid='plc-0007', label='比布鲁斯',
        label_alt=[{'value': 'Byblos', 'script': 'en', 'kind': '外文'}],
        kind='城',
        prov=[
            (76, '主要的腓尼基城市有比布鲁斯（Byblos）、西顿（Sidon）、泰尔（Tyre）以及北非部分的殖民地等，其中迦太基人（Carthage）成为主要的商业力量。'),
            (97, '现存最早的腓尼基字母雕刻在比布鲁斯（Byblos）国王阿希雷姆（Ahiram）的石棺上，它可以追溯到公元前11世纪（图2.06）。'),
        ],
        summary='腓尼基主要城市之一（行 76）；原文又记比布鲁斯国王阿希雷姆的石棺刻有现存最早的腓尼基字母铭文（行 97）。城市与王国对象未拆出政体。 依据：行 76',
    ),
    dict(
        cid='cand-wdhi-0335', uid='plc-0008', label='哈拉帕',
        label_alt=[{'value': 'Harappa', 'script': 'en', 'kind': '外文'}],
        kind='城',
        prov=[
            (152, '许多工具和陶器来源于早期的哈拉帕（Harappan）文化，该文化随后沿印度河下游发展出更为发达的城市，即哈拉帕（Harappa）、摩亨佐达罗（Mohenjo-Daro）和昌胡达罗（Chanhu-Daro）。'),
        ],
        summary='原文列哈拉帕为印度河下游由哈拉帕文化发展出的更为发达的城市之一（另两处为摩亨佐达罗、昌胡达罗）。城市与考古文化不等同。 依据：行 152',
    ),
    dict(
        cid='cand-wdhi-0367', uid='plc-0009', label='半坡',
        label_alt=[{'value': 'Banpo', 'script': 'en', 'kind': '外文'}],
        kind='村',
        prov=[
            (174, '陶器制造是仰韶文化的一项核心活动，对西安东部半坡文化村落的发掘显示，这里曾存在一个致力于陶瓷制造的特殊地区。'),
            (174, '有些碗边上的抽象符号曾经一度被认为有可能是早期汉字例证，但是这种说法引发了强烈的质疑，特别是近来部分学者认为这些符号是部落图腾，抑或是陶器工匠的身份标志。'),
        ],
        summary='西安东部的仰韶文化村落，发掘显示存在专门制陶区域；陶器饰人面、动物、鱼与几何图形，碗边抽象符号曾被疑为早期汉字但受到强烈质疑，另有图腾、工匠标志或纯装饰等解释。 依据：行 174',
    ),
    dict(
        cid='cand-wdhi-0379', uid='plc-0010', label='二里头文化遗址',
        kind='城',
        prov=[
            (180, '如莎拉·艾兰所说，发掘工作揭示了一个带有围墙的中央宫殿在内的有序城市结构。道路也显露出车轮的痕迹。'),
            (180, '早期漆器的样例，即一种发源于中国的器物，在二里头文化遗址也有所发现，虽然最早的漆碗可追溯至公元前5000至公元前4500年间的某一时间。'),
            (182, '考古学家在二里头发现了青铜工坊，表明那些青铜器是在现场进行浇铸的。'),
        ],
        summary='原文记二里头文化遗址发掘出带围墙的中央宫殿、有序城市结构与车辙，并见早期漆器；二里头另发现青铜工坊，表明青铜器在当地浇铸。label 采用源文逐字形式「二里头文化遗址」。 依据：行 180',
    ),
]

# Verify verbatim quotes and label grounding.
for c in CARDS:
    ok = False
    for n, quote in c['prov']:
        assert quote in line(n), f'{c["uid"]}: quote not verbatim at L{n}'
        if c['label'] in quote:
            ok = True
    assert ok, f'{c["uid"]}: label not grounded in any quote'

# Write cards (idempotent on files already written in a prior interrupted run).
for c in CARDS:
    target = PDIR / f'{c["uid"]}.yaml'
    if target.exists():
        print('skip (already written)', c['uid'])
        continue
    lines = [f'unit_id: {q(c["uid"])}', f'label: {q(c["label"])}']
    if c.get('label_alt'):
        lines.append('label_alt:')
        for a in c['label_alt']:
            lines.append(f'  - value: {q(a["value"])}')
            lines.append(f'    script: {q(a["script"])}')
            lines.append(f'    kind: {q(a["kind"])}')
    lines.append('provenance:')
    for n, quote in c['prov']:
        lines.append('- citation: full2/full2.md')
        lines.append(f'  locator: {q(f"行 {n}")}')
        lines.append(f'  quote: {q(quote)}')
        lines.append('  paraphrase: null')
    lines.append(f'place_kind: {q(c["kind"])}')
    lines.append(f'summary: {q(c["summary"])}')
    lines.append('version: 1')
    lines.append('evidence_status: 二次')
    (PDIR / f'{c["uid"]}.yaml').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print('wrote', c['uid'])

# Update ledger: state applied, decision already approved at gate time.
ledger = PKG / 'candidate-ledger.jsonl'
rows = [json.loads(l) for l in ledger.read_text(encoding='utf-8').splitlines() if l.strip()]
by_id = {r['candidate_id']: r for r in rows}
for c in CARDS:
    r = by_id[c['cid']]
    assert r['state'] == 'pending' and r['decision']['status'] == 'approved'
    r['state'] = 'applied'
    r['target_ref'] = f'04-knowledge/places/{c["uid"]}.yaml'
ledger.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n', encoding='utf-8', newline='\n')

# Update manifest counts + hashes. total from ledger length, not state sum.
m = json.loads((PKG / 'manifest.json').read_text(encoding='utf-8'))
counts = {}
for r in rows:
    counts[r['state']] = counts.get(r['state'], 0) + 1
m['candidate_counts'].update({
    'total': len(rows),
    **{k: counts.get(k, 0) for k in ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']},
})
m['output_hashes']['candidate-ledger.jsonl'] = 'sha256:' + hashlib.sha256(ledger.read_bytes()).hexdigest()
(PKG / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print('counts:', m['candidate_counts'])

# Update summary.md count line + hash.
sm = PKG / 'summary.md'
t = sm.read_text(encoding='utf-8')
t = t.replace('pending 4712、duplicate_skipped 43、deferred 3、blocked 32、applied 44',
              'pending 4706、duplicate_skipped 43、deferred 3、blocked 32、applied 50')
sm.write_text(t, encoding='utf-8', newline='\n')
m['output_hashes']['summary.md'] = 'sha256:' + hashlib.sha256(sm.read_bytes()).hexdigest()
(PKG / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print('summary count line occurrences:', t.count('pending 4706'))
