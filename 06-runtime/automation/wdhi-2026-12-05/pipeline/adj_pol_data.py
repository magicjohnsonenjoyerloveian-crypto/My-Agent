#!/usr/bin/env python3
"""polity 专用裁决记录生成器。

polity 的必填字段是 `authority_bearer_refs` + `legitimation`，且 ref 必须是
per-/ins-/fam-/pol- 或以 `unresolved:` 起头（契约 §6.3 P1/P3），
`adj_entity_data.py` 的单 kind 模型装不下，故单列。

输入
  --worksheet  prepare_batch 产出的 worksheet-XX.jsonl
  --overrides  {cid: {label, line, bearer, legit, note, seat, succession,
                       fiscal, extra, basis, alt, summary}}

overrides 语义（全部由 Agent 逐条判定，本脚本只做机械组装与校验）
  label       最终 label；必须逐字出现在 line 对应的源行，除非 basis='编者概括'
  line        主引文行号（int），或 list（第 2 项起进 provenance）
  bearer      authority_bearer_refs，str 或 list；每项须以 per-/ins-/fam-/pol-/
              unresolved: 起头
  legit       legitimation 枚举：世袭/受命/推举/征服/契约/混合/未载
  note        jurisdiction_note（≤120 字），源文载辖域时才给
  seat        seat_ref（ach-xxxx 或 unresolved: ...），源文载治所/都城时才给
  succession  succession_rule 枚举，源文载继承方式时才给
  fiscal      fiscal_basis 枚举 list，源文载财赋基础时才给
  extra       追加进 summary 的一句源文事实
  basis       '编者概括' 时 label 可非逐字，summary 自动以「源文未给专名」起头
  alt         [{value, script, kind}, ...]

Usage:
  python adj_pol_data.py --worksheet worksheet-BA.jsonl \
      --overrides overrides-BA.json --out adj-BA.jsonl
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adj_entity_data import SOURCES, frag_around, best_sentence  # noqa: E402

ROOT = Path(__file__).resolve().parents[4]
BATCH = ROOT / '06-runtime/automation/wdhi-2026-12-05'
LEGITS = {'世袭', '受命', '推举', '征服', '契约', '混合', '未载'}
SUCCS = {'父死子继', '兄终弟及', '选举', '指定', '无定制'}
FISCALS = {'田赋', '户税', '商税', '贡纳', '役'}
REF_PREFIX = ('per-', 'ins-', 'fam-', 'pol-', 'unresolved:')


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
        s = head[:150] + '…' + (extra or '')[:80] + f'…依据：行 {line}'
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
        extra_lines = [] if isinstance(a['line'], int) else list(a['line'][1:])
        src = resolve_src(fname, main_line, label)
        text = SOURCES[src][main_line - 1]

        basis = a.get('basis')
        if label not in text and basis != '编者概括':
            errs.append(f'{cid}: label {label!r} 不在 {fname}:{main_line}')
            continue

        bearer = a['bearer'] if isinstance(a['bearer'], list) else [a['bearer']]
        if not bearer:
            errs.append(f'{cid}: authority_bearer_refs 为空')
        for b in bearer:
            if not b.startswith(REF_PREFIX):
                errs.append(f'{cid}: bearer {b!r} 须以 per-/ins-/fam-/pol-/unresolved: 起头')

        legit = a['legit']
        if legit not in LEGITS:
            errs.append(f'{cid}: legitimation {legit!r} 不在枚举内')
        seat = a.get('seat')
        if seat and not (seat.startswith('ach-') or seat.startswith('unresolved:')):
            errs.append(f'{cid}: seat_ref {seat!r} 须为 ach- 或 unresolved:')
        note = a.get('note')
        if note and len(note) > 120:
            errs.append(f'{cid}: jurisdiction_note {len(note)} 字 > 120')
        succ = a.get('succession')
        if succ and succ not in SUCCS:
            errs.append(f'{cid}: succession_rule {succ!r} 不在枚举内')
        fiscal = a.get('fiscal') or []
        for f in fiscal:
            if f not in FISCALS:
                errs.append(f'{cid}: fiscal_basis {f!r} 不在枚举内')

        cf = {'authority_bearer_refs': bearer, 'legitimation': legit}
        if succ:
            cf['succession_rule'] = succ
        if note:
            cf['jurisdiction_note'] = note
        if seat:
            cf['seat_ref'] = seat
        if fiscal:
            cf['fiscal_basis'] = fiscal

        frag = frag_around(text, label, 110) if label in text else best_sentence(text, label, 110)
        summary = a.get('summary') or build_summary(label, frag, a.get('extra', ''), main_line, basis)

        rec = {
            'candidate_id': cid,
            'label': label,
            'label_alt': a.get('alt') or None,
            'lines': [main_line] + extra_lines,
            'unit_type': 'polity',
            'source': src,
            'card_fields': cf,
            'summary': summary,
            'reason': a.get('reason') or (
                f'源文载该政体，label 取源文写法；authority_bearer_refs 与 legitimation '
                f'按 source_backed_only 判定：{legit} 表示源文'
                f'{"未言及权力正当性来源" if legit == "未载" else "有相应表述"}，'
                f'缺 plc/ach/per 卡处以 unresolved 记录源文原话。'),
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
    print('legit:', {k: sum(1 for o in out if o['card_fields']['legitimation'] == k)
                     for k in sorted({o['card_fields']['legitimation'] for o in out})})
    print('fields:', {k: sum(1 for o in out if k in o['card_fields'])
                      for k in ('succession_rule', 'jurisdiction_note', 'seat_ref', 'fiscal_basis')})


if __name__ == '__main__':
    main()
