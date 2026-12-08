import importlib.util
import sys
from collections import Counter
from pathlib import Path

P = Path(r'E:/1.知识蒸馏系统/My-Agent/06-runtime/automation/wdhi-2026-12-05/pipeline/apply_dedup_AD.py')
spec = importlib.util.spec_from_file_location('ad', P)
ad = importlib.util.module_from_spec(spec)
sys.modules['ad'] = ad
spec.loader.exec_module(ad)

idx = ad.index()
drops = [d for _, _, _, ds in ad.PAIRS for d in ds]
dup = [k for k, v in Counter(drops).items() if v > 1]
print('重复撤回 uid:', dup)

sus = ['乌德', '布肖', '纳雷', '肯尼思·德', 'UntoThis', 'Essays', 'Ilustrada']
for kind, name, keep, ds in ad.PAIRS:
    kd = ad.parse(idx[keep])
    if any(s in kd['label'] for s in sus):
        print('保留卡疑点', keep, repr(kd['label']), kd['alts'])
    for d in ds:
        dd = ad.parse(idx[d])
        if any(s in dd['label'] for s in sus):
            print('  撤回卡带疑点字', d, repr(dd['label']))

for u in ['per-1725', 'per-1286', 'per-1963', 'per-1671', 'per-1775', 'per-1315',
          'per-1542', 'per-1402', 'per-0239', 'per-1309', 'per-1614']:
    d = ad.parse(idx[u])
    print(u, repr(d['label']), d['alts'], d['status'])
