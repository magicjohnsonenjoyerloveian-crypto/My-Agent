#!/usr/bin/env python3
"""补同步 batch-a 的 manifest counts + summary + hashes（账本已 applied）。幂等。"""
import hashlib, json, re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-ii-batch-a'
LEDGER = PKG / 'candidate-ledger.jsonl'
MANIFEST = PKG / 'manifest.json'
SUMMARY = PKG / 'summary.md'


def sha(p: Path) -> str:
    return 'sha256:' + hashlib.sha256(p.read_bytes()).hexdigest()


rows = [json.loads(l) for l in open(LEDGER, encoding='utf-8')]
counts = Counter(r['state'] for r in rows)
m = json.loads(MANIFEST.read_text(encoding='utf-8'))
m['candidate_counts'].update({
    'total': len(rows),
    **{k: counts.get(k, 0) for k in ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']},
})

t = SUMMARY.read_text(encoding='utf-8')
# 兼容顿号/逗号两种分隔
pattern = r'累计\s*\d+\s*候选[，,]\s*pending\s*\d+[、,，]\s*duplicate_skipped\s*\d+[、,，]\s*deferred\s*\d+[、,，]\s*blocked\s*\d+[、,，]\s*applied\s*\d+[。.]?'
new = (f'累计{len(rows)}候选：pending {counts.get("pending",0)}、duplicate_skipped {counts.get("duplicate_skipped",0)}、'
       f'deferred {counts.get("deferred",0)}、blocked {counts.get("blocked",0)}、applied {counts.get("applied",0)}。')
t, nsub = re.subn(pattern, new, t)
assert nsub == 1, f'summary 计数行替换数={nsub}'
SUMMARY.write_text(t, encoding='utf-8', newline='\n')

m['output_hashes']['candidate-ledger.jsonl'] = sha(LEDGER)
m['output_hashes']['summary.md'] = sha(SUMMARY)
MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print('counts:', m['candidate_counts'])
print('summary 末行:', t.strip().splitlines()[-1])
print('SYNC DONE')
