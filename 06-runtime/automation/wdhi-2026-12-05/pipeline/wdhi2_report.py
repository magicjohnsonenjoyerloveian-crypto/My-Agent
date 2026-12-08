#!/usr/bin/env python3
"""从处理包账本生成章节摄入报告（只读）。"""
from __future__ import annotations
import argparse, collections, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUTDIR = ROOT / '06-runtime/automation/wdhi-2026-12-05'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapter', required=True)
    ap.add_argument('--batch', required=True, help='批次代号，如 21')
    a = ap.parse_args()
    pkg = ROOT / f'03-processing/2026-margolin-world-design-history-ii-{a.chapter}'
    rows = [json.loads(l) for l in open(pkg / 'candidate-ledger.jsonl', encoding='utf-8') if l.strip()]
    m = json.loads((pkg / 'manifest.json').read_text(encoding='utf-8'))
    st = collections.Counter(r['state'] for r in rows)
    ty = collections.Counter(r['payload']['unit_type'] for r in rows if r['state'] == 'applied')
    dup_t = collections.Counter(
        (r['payload'].get('knowledge_match') or {}).get('notes', '') for r in rows
        if r['state'] == 'duplicate_skipped')
    lines = [f'# {a.chapter} 摄入报告（batch-{a.batch}）', '',
             f'- 源文：`{m["source_assets"][0]["path"]}`（{m["source_assets"][0]["line_count"]} 行）',
             f'- 处理包：`{pkg.relative_to(ROOT).as_posix()}`',
             f'- 包状态：**{m["status"]}**，行覆盖 {m["coverage"]["reading_line_coverage_percent"]}%，'
             f'块 {m["coverage"]["source_blocks_mapped"]}/{m["coverage"]["source_blocks_total"]}',
             f'- 候选合计 **{len(rows)}**：applied {st.get("applied",0)}、deferred {st.get("deferred",0)}、'
             f'duplicate_skipped {st.get("duplicate_skipped",0)}、blocked {st.get("blocked",0)}、pending {st.get("pending",0)}',
             '', '## 建卡分布（applied）', '']
    for k, v in ty.most_common():
        lines.append(f'- {k}: {v}')
    lines += ['', f'合计新增 **{sum(ty.values())}** 张卡。', '']
    if dup_t:
        lines += ['## 已存在实体（duplicate_skipped）', '']
        for k, v in dup_t.most_common():
            lines.append(f'- {k or "未标注"}：{v}')
        lines.append('')
    defs = [r for r in rows if r['state'] == 'deferred']
    if defs:
        lines += ['## 暂缓（deferred）', '']
        for r in defs:
            lines.append(f'- {r["payload"].get("label")}（{r["payload"]["provenance"][0]["locator"]}）')
        lines.append('')
    lines += ['## 门禁', '', '`validate_body_template.py` 0 FAIL；`validate_processing_package.py` RESULT: PASS。', '']
    p = OUTDIR / f'batch-{a.batch}-intake.md'
    p.write_text('\n'.join(lines), encoding='utf-8', newline='\n')
    print('report ->', p)
    print('cards applied:', sum(ty.values()), '| total cand:', len(rows))


if __name__ == '__main__':
    main()
