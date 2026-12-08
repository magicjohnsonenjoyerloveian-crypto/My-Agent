#!/usr/bin/env python3
"""只读核对 batch-a：29 张已落卡 vs apply-plan vs ledger 是否一一对应且字段完整。"""
import json, yaml, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-ii-batch-a'
MAIN = ROOT / '03-processing/2026-margolin-world-design-history-ii'
plan = json.load(open(PKG / 'apply-plan.json', encoding='utf-8'))
ledger = [json.loads(l) for l in open(PKG / 'candidate-ledger.jsonl', encoding='utf-8')]
main_ledger = [json.loads(l) for l in open(MAIN / 'candidate-ledger.jsonl', encoding='utf-8')]

ok = 0; fail = 0
def chk(cond, msg):
    global ok, fail
    if cond: ok += 1
    else:
        fail += 1
        print('FAIL:', msg)

chk(len(plan) == 29, f'apply-plan 29 项, got {len(plan)}')
chk(len(ledger) == 29, f'batch-a ledger 29 项, got {len(ledger)}')
chk(len(main_ledger) == 29, f'主包 ledger 29 项, got {len(main_ledger)}')

# 主包与 batch-a ledger 是否逐条相同
chk(ledger == main_ledger, '主包 ledger 与 batch-a ledger 内容一致')

by_id = {d['candidate_id']: d for d in ledger}
chk(set(by_id) == set(plan), 'ledger id 集合 == apply-plan id 集合')

# 逐项核对卡片
for cid, info in sorted(plan.items()):
    tgt = ROOT / info['target']
    chk(tgt.exists(), f'{cid} 卡片存在 {info["target"]}')
    if not tgt.exists():
        continue
    c = yaml.safe_load(open(tgt, encoding='utf-8'))
    chk(c.get('unit_id') == info['uid'], f'{cid} unit_id={info["uid"]}')
    ent = by_id.get(cid, {})
    pay = ent.get('payload', {})
    chk(c.get('label') == pay.get('label'), f'{cid} label 一致 ({c.get("label")})')
    chk(bool(c.get('provenance')), f'{cid} 有 provenance')
    chk(bool(c.get('summary') or c.get('definition')), f'{cid} 有 summary/definition')
    chk(ent.get('state') == 'pending', f'{cid} 当前 state=pending (待写回)')
    chk(ent.get('decision', {}).get('status') == 'approved', f'{cid} decision=approved')

# uid 连续性 + 无重复
uids = [v['uid'] for v in plan.values()]
chk(len(uids) == len(set(uids)), 'uid 无重复')

print(f'\n=== 核对结果: {ok} OK / {fail} FAIL ===')
print('落卡类型分布:')
from collections import Counter
print(' ', dict(Counter(v['type'] for v in plan.values())))
sys.exit(0 if fail == 0 else 2)
