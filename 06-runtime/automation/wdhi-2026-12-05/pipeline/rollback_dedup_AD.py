"""回滚 A/D 合并：从 backup-dup-2026-12-07 恢复被改写的保留卡与被删除的撤回卡"""
import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(r'E:/1.知识蒸馏系统/My-Agent')
BK = ROOT / '06-runtime/automation/wdhi-2026-12-05/backup-dup-2026-12-07'
P = ROOT / '06-runtime/automation/wdhi-2026-12-05/pipeline/apply_dedup_AD.py'

spec = importlib.util.spec_from_file_location('ad', P)
ad = importlib.util.module_from_spec(spec)
sys.modules['ad'] = ad
spec.loader.exec_module(ad)

DIR = {'per': 'persons', 'wrk': 'works', 'ins': 'institutions', 'trm': 'terms',
       'evt': 'events', 'plc': 'places', 'ach': 'architectures', 'pol': 'polities',
       'fam': 'families', 'prc': 'procedures', 'arc': 'archives'}

idx = ad.index()
keeps = [k for _, _, k, _ in ad.PAIRS]
drops = [d for _, _, _, ds in ad.PAIRS for d in ds]

restored_keep = 0
for k in keeps:
    src = BK / f'keep-{k}.yaml'
    if not src.exists():
        print('缺 keep 备份', k)
        continue
    dst = idx[k] if k in idx else ROOT / '04-knowledge' / DIR[k[:3]] / f'{k}.yaml'
    if dst.exists() and dst.read_text(encoding='utf-8') == src.read_text(encoding='utf-8'):
        continue
    shutil.copy2(src, dst)
    restored_keep += 1

restored_drop = 0
missing_backup = []
for d in drops:
    if d in idx:
        continue
    src = BK / f'{d}.yaml'
    if not src.exists():
        missing_backup.append(d)
        continue
    dst = ROOT / '04-knowledge' / DIR[d[:3]] / f'{d}.yaml'
    shutil.copy2(src, dst)
    restored_drop += 1

print(f'恢复保留卡 {restored_keep} 张；恢复撤回卡 {restored_drop} 张')
if missing_backup:
    print('缺备份、无法恢复:', missing_backup)

idx2 = ad.index()
left = [d for d in drops if d not in idx2]
print('仍缺失的撤回卡:', left if left else '无')
print('当前库卡数:', len(idx2))
