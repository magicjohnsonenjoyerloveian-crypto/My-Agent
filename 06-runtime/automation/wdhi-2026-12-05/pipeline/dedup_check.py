"""全库查重：对给定工作表里的候选，检索知识卡 label/别名、账本已 applied 候选、同源行卡片。
用法: python pipeline/dedup_check.py <worksheet.jsonl> <keywords.json>
避开内联 heredoc 的反斜杠改写问题：一律用 startswith 逐行解析，不用正则。
"""
import json, sys
from pathlib import Path
from collections import defaultdict

ROOT = Path.cwd()
WS = Path(sys.argv[1])
KW = json.loads(Path(sys.argv[2]).read_text(encoding='utf-8'))
FULL = '--full' in sys.argv

def unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        s = s[1:-1]
    return s.strip()

# ---------- 1) 全库卡片索引 ----------
cards = []
for p in (ROOT / '04-knowledge').rglob('*.yaml'):
    if p.name == 'types.yaml':
        continue
    label, alts = None, []
    for line in p.read_text(encoding='utf-8').splitlines():
        t = line.strip()
        if t.startswith('label:'):
            label = unquote(t[len('label:'):])
        elif t.startswith('- value:') or t.startswith('value:'):
            alts.append(unquote(t.split('value:', 1)[1]))
    if label:
        cards.append(dict(type=p.parent.name, file=p.name, label=label, alts=alts))

# ---------- 2) 账本 applied 候选索引 ----------
ledger = [json.loads(l) for l in (ROOT / '03-processing/2026-margolin-world-design-history-i/candidate-ledger.jsonl').open(encoding='utf-8') if l.strip()]
applied = []
for r in ledger:
    if r.get('state') == 'applied':
        p = r.get('payload') or {}
        applied.append(dict(cid=r['candidate_id'], label=p.get('label') or r.get('label') or '',
                            unit_type=p.get('unit_type'), target=p.get('target') or r.get('target')))

# ---------- 3) 同源行卡片索引（citation + 行号） ----------
by_cite = defaultdict(list)
for c in cards:
    fp = ROOT / '04-knowledge' / c['type'] / c['file']
    cite, locs = None, []
    for line in fp.read_text(encoding='utf-8').splitlines():
        t = line.strip()
        if t.startswith('- citation:') or t.startswith('citation:'):
            cite = unquote(t.split('citation:', 1)[1])
        elif t.startswith('locator:'):
            locs.append(unquote(t.split('locator:', 1)[1]))
    if cite:
        by_cite[cite].append((c, locs))

ws = [json.loads(l) for l in WS.open(encoding='utf-8') if l.strip()]

def scan(kws, pool_label_fn):
    out = []
    for c in pool_label_fn():
        blob = c['label'] + ' | ' + ' | '.join(c['alts']) if isinstance(c.get('alts'), list) else c['label']
        mk = [k for k in kws if k.lower() in blob.lower()]
        if mk:
            out.append((c, mk))
    return out

print('全库卡片数', len(cards), '| applied 候选数', len(applied))
print()
for i, r in enumerate(ws, 1):
    cid, lab = r['candidate_id'], r['label']
    kws = KW[cid]
    print('=' * 78)
    print('[%d] %s  %s' % (i, cid, lab))
    print('    locator:', r['locator'])
    # A 全库卡
    a = scan(kws, lambda: cards)
    print('  A) 全库卡片命中 %d 张' % len(a))
    for c, mk in a:
        print('       %s/%s  label=%s  alt=%s  命中=%s' % (c['type'], c['file'], c['label'], c['alts'], mk))
    # B 账本 applied
    b = [(c, [k for k in kws if k.lower() in c['label'].lower()]) for c in applied
         if any(k.lower() in c['label'].lower() for k in kws)]
    print('  B) 账本 applied 同名 %d 项' % len(b))
    for c, mk in b[:12]:
        print('       %s  label=%s  unit=%s  target=%s  命中=%s' % (c['cid'], c['label'], c['unit_type'], c['target'], mk))
    # C 同源文件卡片
    cite = r['locator'].split(':L')[0]
    same = by_cite.get(cite, [])
    print('  C) 同源文件 %s 下已有 %d 张卡' % (cite.split('/')[-1], len(same)))
    if FULL:
        for c, locs in same[:20]:
            print('       %s/%s  %s  loc=%s' % (c['type'], c['file'], c['label'], locs))
