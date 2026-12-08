import importlib.util
import sys
from pathlib import Path

P = Path(r'E:/1.知识蒸馏系统/My-Agent/06-runtime/automation/wdhi-2026-12-05/pipeline/apply_dedup_AD.py')
spec = importlib.util.spec_from_file_location('ad', P)
ad = importlib.util.module_from_spec(spec)
sys.modules['ad'] = ad
spec.loader.exec_module(ad)

idx = ad.index()
want = {'per-1725', 'wrk-0304', 'wrk-0149', 'ach-0027', 'trm-0605', 'per-0239'}
for kind, name, keep, drops in ad.PAIRS:
    if keep not in want:
        continue
    texts = [idx[d].read_text(encoding='utf-8') for d in drops]
    new, n, notes = ad.merge(idx[keep].read_text(encoding='utf-8'), texts, keep, idx[keep].parent.name)
    print('=' * 92)
    print(f'{keep}  +{n} prov  {notes}')
    print(new[:1500])
