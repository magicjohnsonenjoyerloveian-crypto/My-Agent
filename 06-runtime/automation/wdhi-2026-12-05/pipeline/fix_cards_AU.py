"""修正 AU 批 label_basis=编者概括 的卡片 summary（截断落在句中）。"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / '06-runtime/automation/wdhi-2026-12-05/pipeline'))
from adj_entity_data import SOURCES, best_sentence  # noqa: E402

KB = ROOT / '04-knowledge/institutions'
fixed = []
for p in sorted(KB.glob('ins-*.yaml')):
    t = p.read_text(encoding='utf-8')
    if 'label_basis: "编者概括"' not in t:
        continue
    label = re.search(r'^label: "([^"]*)"', t, re.M).group(1)
    m = re.search(r'- citation: "([^"]*)"', t)
    ln = int(re.search(r'locator: "行 (\d+)"', t).group(1))
    src = m.group(1)
    lines = SOURCES.get(src)
    if not lines:
        continue
    text = lines[ln - 1]
    frag = best_sentence(text, label, 150)
    summary = (f'源文未给专名，本卡 label 取编者概括名「{label}」，'
               f'该处原文作：“{frag}” 依据：行 {ln}')
    if len(summary) > 300:
        summary = summary[:280].rstrip('，、；“') + f'…… 依据：行 {ln}'
    new = re.sub(r'^summary: .*$', 'summary: ' + json.dumps(summary, ensure_ascii=False),
                 t, count=1, flags=re.M)
    if new != t:
        p.write_text(new, encoding='utf-8', newline='\n')
        fixed.append(f'{p.name} 行{ln}')
print('fixed', len(fixed), fixed)
