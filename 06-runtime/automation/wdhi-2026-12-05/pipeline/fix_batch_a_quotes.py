#!/usr/bin/env python3
"""修正 batch-a 两条不逐字引文（上一轮中断遗留）：
- cand-wdhi2-0017: locator 行 99 -> 行 93（引文内容正确，仅行号错），同步卡片 definition。
- cand-wdhi2-0028: 引文漏全角括号，改为源行逐字片段；保留 label 命中。
对 ledger / 卡片 / 主包 ledger 三处同步；先备份由调用方负责。
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PKGS = [
    ROOT / '03-processing/2026-margolin-world-design-history-ii-batch-a',
    ROOT / '03-processing/2026-margolin-world-design-history-ii',
]
SRC20 = ROOT / '02-sources/2026-margolin-world-design-history-ii/第20章苏联/full20.md'
lines = SRC20.read_text(encoding='utf-8').split('\n')

# 0017: 引文内容在源行 93 逐字命中（核对）
Q17 = '一年后，他们的理念被编纂进了阿列克谢·甘的宣言—《构成主义》(Constructivism)，在宣言中他重申反对“为艺术而艺术”，提倡“共产主义在工业生产中的表达”'
assert Q17 in lines[92], '行93 引文不逐字命中，停止'

# 0028: 从源行 237 取逐字片段（含全角括号），覆盖 label 命中
Q28 = '包括吉尔吉·斯坦伯格（GyorgyStenberg)、弗拉基米尔·斯坦伯格'
assert Q28 in lines[236], '行237 新引文不逐字命中，停止'

FIXES = {
    'cand-wdhi2-0017': {'locator': '行 93', 'quote': Q17, 'card': '04-knowledge/terms/trm-0599.yaml',
                        'old_def_tail': ' 依据：行 99', 'new_def_tail': ' 依据：行 93'},
    'cand-wdhi2-0028': {'locator': '行 237', 'quote': Q28, 'card': '04-knowledge/persons/per-1194.yaml',
                        'old_def_tail': None, 'new_def_tail': None},
}

for pkg in PKGS:
    lp = pkg / 'candidate-ledger.jsonl'
    rows = [json.loads(l) for l in open(lp, encoding='utf-8')]
    changed = 0
    for d in rows:
        cid = d['candidate_id']
        if cid not in FIXES:
            continue
        fx = FIXES[cid]
        prov = d['payload']['provenance'][0]
        prov['locator'] = fx['locator']
        prov['quote'] = fx['quote']
        d['updated_at'] = '2026-12-07'
        changed += 1
    assert changed == 2, f'{pkg}: 期望改 2 条, got {changed}'
    with open(lp, 'w', encoding='utf-8', newline='\n') as f:
        for d in rows:
            f.write(json.dumps(d, ensure_ascii=False) + '\n')
    print('updated ledger:', lp)

# 同步卡片
for cid, fx in FIXES.items():
    cp = ROOT / fx['card']
    t = cp.read_text(encoding='utf-8')
    # 替换 quote（旧引文逐字）
    old_q = {
        'cand-wdhi2-0017': '一年后，他们的理念被编纂进了阿列克谢·甘的宣言—《构成主义》(Constructivism)，在宣言中他重申反对“为艺术而艺术”，提倡“共产主义在工业生产中的表达”',
        'cand-wdhi2-0028': '包括吉尔吉·斯坦伯格(GyorgyStenberg)、弗拉基米尔·斯坦伯格',
    }[cid]
    assert old_q in t, f'{cid}: 卡片旧引文未找到'
    t = t.replace('quote: "' + old_q + '"', 'quote: "' + fx['quote'] + '"')
    t = t.replace('locator: "' + ('行 99' if cid == 'cand-wdhi2-0017' else '行 237') + '"',
                  'locator: "' + fx['locator'] + '"')
    if fx['old_def_tail']:
        assert fx['old_def_tail'] in t, f'{cid}: 卡片依据行号未找到'
        t = t.replace(fx['old_def_tail'], fx['new_def_tail'])
    cp.write_text(t, encoding='utf-8', newline='\n')
    print('updated card:', cp)

print('DONE')
