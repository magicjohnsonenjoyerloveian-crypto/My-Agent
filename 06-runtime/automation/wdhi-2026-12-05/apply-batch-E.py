#!/usr/bin/env python3
"""Batch E write-back: 5 chapter-2 person candidates.

Precondition: pre-write guard ALLOW for all 5 candidates (verified separately).
Source-backed only; all quotes verbatim from 02-sources/full2/full2.md.
"""
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-i'
PDIR = ROOT / '04-knowledge/persons'
SRC = (ROOT / '02-sources/full2/full2.md').read_text(encoding='utf-8').split('\n')


def line(n: int) -> str:
    return SRC[n - 1]


def q(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)


# (candidate_id, unit_id, label, label_alt, provenance[(line, verbatim)], summary, related)
CARDS = [
    dict(
        cid='cand-wdhi-0282', uid='per-0012', label='阿希雷姆',
        label_alt=[{'value': 'Ahiram', 'script': 'en', 'kind': '外文'}],
        prov=[
            (97, '现存最早的腓尼基字母雕刻在比布鲁斯（Byblos）国王阿希雷姆（Ahiram）的石棺上，它可以追溯到公元前11世纪（图2.06）。'),
            (93, '图 2.06：比布鲁斯国王阿希雷姆石棺，石灰岩制，刻有腓尼基铭文，公元前 10 世纪。版权信息：The Art Archive/Alamy'),
        ],
        summary='比布鲁斯国王；其石棺刻有现存最早的腓尼基字母铭文。图注记石棺为石灰岩制、刻腓尼基铭文；正文记铭文可追溯至公元前11世纪，图注系年公元前10世纪。两处系年并存，不合并。 依据：行 93、97',
        related=[],
    ),
    dict(
        cid='cand-wdhi-0319', uid='per-0013', label='赫特弗瑞丝',
        label_alt=[{'value': 'Hetepheres', 'script': 'en', 'kind': '外文'}],
        prov=[
            (119, '在吉萨大金字塔附近，考古学家发现了属于王后赫特弗瑞丝（Hetepheres）——金字塔的建造者法老基奥普斯（Cheops，译者注：即法老胡夫）母亲的一套家具。'),
            (121, '在王后赫特弗瑞丝生活的第四王朝（公元前2686—公元前2613年）和法老图坦卡蒙（Tutankhamen）统治的新王朝（公元前1333—公元前1323年）之间的千年时间里，皇室家具的风格基本没有变化。'),
        ],
        summary='王后，法老基奥普斯（胡夫）之母；其家具在吉萨大金字塔附近出土，含镀金扶手椅、轿子、木制头靠、床与储物箱。原文将其生活时代置于第四王朝（公元前2686—公元前2613年），此处照录，生卒不由家具推定。 依据：行 119、121',
        related=[],
    ),
    dict(
        cid='cand-wdhi-0320', uid='per-0014', label='胡夫',
        label_alt=[
            {'value': 'Cheops', 'script': 'en', 'kind': '外文'},
            {'value': '基奥普斯', 'script': 'zh', 'kind': '异写'},
        ],
        prov=[
            (119, '在吉萨大金字塔附近，考古学家发现了属于王后赫特弗瑞丝（Hetepheres）——金字塔的建造者法老基奥普斯（Cheops，译者注：即法老胡夫）母亲的一套家具。'),
        ],
        summary='原文以「基奥普斯（Cheops，译者注：即法老胡夫）」指称，记为金字塔建造者、赫特弗瑞丝之子。保留译者注的别称线索，不补在位年。 依据：行 119',
        related=[],
    ),
    dict(
        cid='cand-wdhi-0373', uid='per-0015', label='莎拉·艾兰',
        label_alt=[
            {'value': 'Sarah Allan', 'script': 'en', 'kind': '外文'},
            {'value': '艾伦', 'script': 'zh', 'kind': '异写'},
        ],
        prov=[
            (178, '然而，诸多学者如莎拉·艾兰（Sarah Allan）对夏朝的存在还有很大争议，艾兰教授认为，商朝即夏商周年表工程中推断年代为公元前1600到公元前1046年的时期，是考古发现能证实存在的第一个朝代。'),
            (180, '如莎拉·艾兰所说，发掘工作揭示了一个带有围墙的中央宫殿在内的有序城市结构。道路也显露出车轮的痕迹。'),
            (182, '莎拉·艾兰认为有些未经装饰的大小不一的青铜器是盛酒具。'),
        ],
        summary='学者。原文引其观点：商朝而非夏朝是考古可证实的最早朝代；二里头发掘揭示带围墙的中央宫殿与车辙；部分无装饰青铜器为盛酒具。书目亦译「艾伦」，同一 Sarah Allan 署名线索；未读其原著。 依据：行 178、180、182',
        related=[],
    ),
    dict(
        cid='cand-wdhi-0388', uid='per-0016', label='秦始皇',
        prov=[
            (216, '中国各地发展出不同的字体，直到公元前2世纪秦始皇统一文字。这一阶段的文字叫作“小篆”，比之前的字体更为抽象。'),
        ],
        summary='原文将秦始皇与公元前2世纪统一文字相联系，此阶段文字称小篆，较此前字体更为抽象。仅据所引来源，不补其他史实。 依据：行 216',
        related=[],
    ),
]

# Assert all provenance quotes are verbatim substrings of their source line,
# and label is a substring of at least one quote (label grounding gate).
for c in CARDS:
    ok = False
    for n, quote in c['prov']:
        assert quote in line(n), f'{c["uid"]}: quote not verbatim at L{n}'
        if c['label'] in quote:
            ok = True
    assert ok, f'{c["uid"]}: label not grounded in any quote'

# IDs must be unused.
existing = {p.stem for p in PDIR.glob('per-*.yaml')}
for c in CARDS:
    assert c['uid'] not in existing, f'{c["uid"]} already exists'

# Write cards.
for c in CARDS:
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
    if c['related']:
        lines.append('related_unit_refs:')
        for r in c['related']:
            lines.append(f'  - {q(r)}')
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
    r['target_ref'] = f'04-knowledge/persons/{c["uid"]}.yaml'
ledger.write_text('\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n', encoding='utf-8', newline='\n')

# Update manifest counts + hashes.
m = json.loads((PKG / 'manifest.json').read_text(encoding='utf-8'))
counts = {}
for r in rows:
    counts[r['state']] = counts.get(r['state'], 0) + 1
m['candidate_counts'].update({k: counts.get(k, 0) for k in
    ['total', 'pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']})
m['output_hashes']['candidate-ledger.jsonl'] = 'sha256:' + hashlib.sha256(ledger.read_bytes()).hexdigest()
(PKG / 'manifest.json').write_text(json.dumps(m, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print('counts:', m['candidate_counts'])

# Update summary.md count line.
sm = PKG / 'summary.md'
t = sm.read_text(encoding='utf-8')
t = t.replace('pending 4717、duplicate_skipped 43、deferred 3、blocked 32、applied 39',
              'pending 4712、duplicate_skipped 43、deferred 3、blocked 32、applied 44')
sm.write_text(t, encoding='utf-8', newline='\n')
print('summary count line occurrences:', t.count('pending 4712'))
