#!/usr/bin/env python3
"""architecture 专用裁决记录生成器。

architecture 的必填字段是复合的（site_ref / function_primary / condition /
construction_phases[]），`adj_entity_data.py` 的单 kind 模型装不下，故单列。

输入
  --worksheet  prepare_batch 产出的 worksheet-XX.jsonl
  --overrides  {cid: {label, line, fn, cond, site, phases, extra, basis, alt,
                       fn_note, phase_note}}

overrides 语义（全部由 Agent 逐条判定，本脚本只做机械组装与校验）
  label   最终 label；必须逐字出现在 line 对应的源行，除非 basis='编者概括'
  line    主引文行号（int），或 list（第 2 项起进 provenance）
  fn      function_primary
  cond    condition
  site    site_ref（plc-xxxx 或 unresolved: ...）
  phases  [[from, to, change_kind, note], ...]，from/to 为字符串年份（公元前用 '-';
          null 表示源文未载，R4 允许单条 null 项）
  extra   追加进 summary 的一句源文事实（营建/功能依据）
  basis   '编者概括' 时 label 可非逐字，summary 自动以「源文未给专名」起头
  alt     [{value, script, kind}, ...]

Usage:
  python adj_arch_data.py --worksheet worksheet-AZ.jsonl \
      --overrides overrides-AZ.json --out adj-AZ.jsonl
"""
from __future__ import annotations
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adj_entity_data import SOURCES, frag_around, best_sentence  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
BATCH = ROOT / '06-runtime/automation/wdhi-2026-12-05'
FNS = {'居住', '祭祀', '行政', '仓储', '防御', '生产', '交通',
       '展示', '商业', '教育', '医疗', '其他', '未载'}
CONDS = {'存', '残', '毁', '已改建', '仅存基址', '未载'}
KINDS = {'始建', '扩建', '重修', '改建', '废毁', '未载'}


def resolve_src(fname: str, line: int, label: str) -> str:
    """同名 full.md 有多份，取该行确实含 label 的那份。"""
    hits = [k for k in SOURCES if k.endswith('/' + fname)]
    if not hits:
        raise AssertionError(f'source {fname!r} not found')
    ok = [k for k in hits if 1 <= line <= len(SOURCES[k]) and label in SOURCES[k][line - 1]]
    return (ok or hits)[0]


def build_summary(label: str, frag: str, extra: str, line: int, basis) -> str:
    if basis == '编者概括':
        head = f'源文未给专名，此处仅描述为“{frag}”，label 取编者概括名。'
    else:
        head = f'源文述及{label}，该处原文作：“{frag}”。'
    s = head + (extra or '') + f' 依据：行 {line}'
    if len(s) > 300:
        s = s[:290] + f'…依据：行 {line}'
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--worksheet', required=True)
    ap.add_argument('--overrides', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()

    ws = {o['candidate_id']: o for o in (
        json.loads(l) for l in (BATCH / args.worksheet).read_text(encoding='utf-8').splitlines() if l.strip())}
    ov = json.loads((BATCH / args.overrides).read_text(encoding='utf-8'))

    out, errs = [], []
    for cid, w in ws.items():
        a = ov.get(cid)
        if not a:
            errs.append(f'{cid}: 无 overrides 条目')
            continue
        label = a['label'].strip()
        loc = w.get('locator') or ''
        fname = loc.split(':')[0].split('/')[-1]
        main_line = a['line'] if isinstance(a['line'], int) else a['line'][0]
        extra_lines = [] if isinstance(a['line'], int) else [n for n in a['line'][1:]]
        src = resolve_src(fname, main_line, label)
        text = SOURCES[src][main_line - 1]

        basis = a.get('basis')
        if label not in text and basis != '编者概括':
            errs.append(f'{cid}: label {label!r} 不在 {fname}:{main_line}')
            continue

        fn, cond = a['fn'], a['cond']
        if fn not in FNS:
            errs.append(f'{cid}: function_primary {fn!r} 不在枚举内')
        if cond not in CONDS:
            errs.append(f'{cid}: condition {cond!r} 不在枚举内')
        site = a['site']
        if not (site.startswith('plc-') or site.startswith('unresolved:')):
            errs.append(f'{cid}: site_ref {site!r} 既非 plc- 也非 unresolved:')

        phases = []
        for ph in a.get('phases') or []:
            fr, to, kind, note = ph
            if kind not in KINDS:
                errs.append(f'{cid}: change_kind {kind!r} 不在枚举内')
            phases.append({
                'period': {'from': fr, 'to': to},
                'change_kind': kind,
                'sponsor_ref': None,
                'note': note,
                'evidence_ref': 'unresolved: 源文未载',
            })
        if not phases:
            errs.append(f'{cid}: construction_phases 至少 1 项')

        frag = frag_around(text, label) if label in text else best_sentence(text, label, 150)
        summary = a.get('summary') or build_summary(label, frag, a.get('extra', ''), main_line, basis)

        rec = {
            'candidate_id': cid,
            'label': label,
            'label_alt': a.get('alt') or None,
            'lines': [main_line] + extra_lines,
            'unit_type': 'architecture',
            'source': src,
            'card_fields': {
                'site_ref': site,
                'footprint_area': None,
                'storey_count': None,
                'function_primary': fn,
                'condition': cond,
                'construction_phases': phases,
            },
            'summary': summary,
            'reason': a.get('reason') or (
                f'源文载该建筑{"及其营建/设计信息" if phases[0]["period"]["from"] else ""}，'
                f'label 取源文写法；function_primary 取「{fn}」、condition 取「{cond}」，'
                f'均据源文对该建筑用途/状态的表述判定；site_ref 按 source_backed_only '
                f'不外部补证。'),
        }
        if basis:
            rec['label_basis'] = basis
        out.append(rec)

    if errs:
        print('\n'.join(errs))
        raise SystemExit(f'{len(errs)} 条校验失败')
    p = BATCH / args.out
    p.write_text('\n'.join(json.dumps(o, ensure_ascii=False) for o in out) + '\n',
                 encoding='utf-8', newline='\n')
    print(f'wrote {len(out)} adjudications -> {p.name}')
    print('basis:', {b: sum(1 for o in out if o.get('label_basis') == b) for b in ('编者概括',)})
    print('fn:', {k: sum(1 for o in out if o['card_fields']['function_primary'] == k)
                  for k in sorted({o['card_fields']['function_primary'] for o in out})})


if __name__ == '__main__':
    main()
