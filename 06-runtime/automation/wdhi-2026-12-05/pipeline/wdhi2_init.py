#!/usr/bin/env python3
"""WDHI-II 建章处理包骨架（compact-v4，校验器合规）。

为每章建：
- source-map.jsonl：逐行无缺口分块（按 ## 标题 + 空行段），每块带 semantic_unit_ref + no_candidate_reason 占位
- semantic-units.jsonl：每块一个 su，双向引用
- candidate-ledger.jsonl：空
- manifest.json / summary.md

Agent 逐块阅读后产出裁决 JSONL，wdhi2_apply.py 落卡时会：
- 给对应 block 填 candidate_refs、清 no_candidate_reason、置 read/reviewed
- 更新 coverage 计数

Usage: python wdhi2_init.py --chapter 第21章魏玛德国
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SRC_ROOT = ROOT / '02-sources/2026-margolin-world-design-history-ii'
PKG_ROOT = ROOT / '03-processing'


def sha(b: bytes) -> str:
    return 'sha256:' + hashlib.sha256(b).hexdigest()


def find_file(chapter: str) -> Path:
    d = SRC_ROOT / chapter
    if not d.exists():
        hits = [p for p in SRC_ROOT.iterdir() if p.is_dir() and chapter in p.name]
        if len(hits) == 1:
            d = hits[0]
    files = sorted(d.glob('full*.md'))
    if not files:
        raise SystemExit(f'未找到源文: {chapter}')
    return files[0]


def split_blocks(lines: list[str]) -> list[tuple[int, int]]:
    """按 ## 标题行或连续空行分段，覆盖 1..N 无缺口。"""
    n = len(lines)
    if n == 0:
        return []
    cuts = {1}
    for i, l in enumerate(lines, 1):
        if i == 1:
            continue
        if l.startswith('## ') or l.startswith('# '):
            cuts.add(i)
        elif l.strip() == '' and lines[i-2].strip() == '':
            cuts.add(i)  # 连续空行的第二行作为新块起点
    cuts.add(n + 1)
    pts = sorted(cuts)
    blocks = []
    for a, b in zip(pts, pts[1:]):
        if a <= n:
            blocks.append((a, min(b - 1, n)))
    return blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chapter', required=True)
    ap.add_argument('--force', action='store_true', help='重建已有包')
    a = ap.parse_args()

    src = find_file(a.chapter)
    file_rel = src.relative_to(ROOT).as_posix()
    raw = src.read_bytes()
    norm = raw.replace(b'\r\n', b'\n')
    lines = norm.decode('utf-8').splitlines()
    n = len(lines)
    doc_id = f'2026-margolin-world-design-history-ii-{a.chapter}'
    pkg = PKG_ROOT / doc_id
    if pkg.exists() and not a.force:
        # 幂等：已存在则不重建
        cnt = sum(1 for _ in open(pkg / 'candidate-ledger.jsonl', encoding='utf-8')) if (pkg / 'candidate-ledger.jsonl').exists() else 0
        print(f'包已存在（幂等）: {pkg}, ledger {cnt} 项')
        return
    pkg.mkdir(parents=True, exist_ok=True)

    spans = split_blocks(lines)
    blocks, units = [], []
    for bi, (s, e) in enumerate(spans, 1):
        bid = f'b{bi:04d}'
        sid = f'su{bi:04d}'
        blocks.append({
            'block_id': bid,
            'source_file': file_rel,
            'line_start': s,
            'line_end': e,
            'parallel_sources': [],
            'block_type': 'prose',
            'read_status': 'unread',
            'continuity_refs': [],
            'semantic_unit_refs': [sid],
            'candidate_refs': [],
            'no_candidate_reason': '待 Agent 语义阅读：本块候选召回/裁决未完成。',
            'notes': None,
            'candidate_review_status': 'pending',
        })
        units.append({
            'semantic_unit_id': sid,
            'source_block_refs': [bid],
            'semantic_type': 'pending_review',
            'summary': '待 Agent 语义压缩。',
            'continuity': {'type': 'within_span', 'reason': '按小节与空行分段。'},
            'loss_notes': [],
            'uncertainty': [],
        })

    (pkg / 'source-map.jsonl').write_text(
        ''.join(json.dumps(b, ensure_ascii=False) + '\n' for b in blocks), encoding='utf-8', newline='\n')
    (pkg / 'semantic-units.jsonl').write_text(
        ''.join(json.dumps(u, ensure_ascii=False) + '\n' for u in units), encoding='utf-8', newline='\n')
    (pkg / 'candidate-ledger.jsonl').write_text('', encoding='utf-8', newline='\n')

    raw = src.read_bytes()
    norm = raw.replace(b'\r\n', b'\n')
    fp_items = [{'path': file_rel, 'sha256': sha(norm)}]
    input_fp = sha(json.dumps(
        {'fingerprint_mode': 'text_crlf_to_lf_v1', 'assets': fp_items},
        ensure_ascii=False, sort_keys=True, separators=(',', ':'),
    ).encode('utf-8'))
    manifest = {
        'doc_id': doc_id,
        'processing_profile': 'compact-v4',
        'status': 'running',
        'fingerprint_mode': 'text_crlf_to_lf_v1',
        'source_assets': [{
            'path': file_rel,
            'original_path': str(src),
            'sha256': sha(norm), 'raw_sha256': sha(raw),
            'role': 'primary_text', 'language': 'zh',
            'bytes': len(raw), 'line_count': n,
            'registration': 'reused_existing',
        }],
        'processing_scope': {'assets': [file_rel]},
        'input_fingerprint': input_fp,
        'input_fingerprint_serialization': 'sha256(text_crlf_to_lf_v1)',
        'registration': {
            'registered_at': '2026-12-07',
            'files_total': 1, 'files_copied': 0, 'files_reused': 1, 'hash_verified': 1,
        },
        'coverage': {
            'source_blocks_total': len(blocks),
            'source_blocks_mapped': len(blocks),
            'source_blocks_reviewed': 0,
            'unread_blocks': len(blocks),
            'blocks_without_candidate_review': len(blocks),
            'source_lines_total': n,
            'source_lines_read': 0,
            'source_lines_unread': n,
            'reading_line_coverage_percent': 0.0,
            'files_read': 0, 'files_total': 1,
        },
        'semantic_acceptance': None,
        'candidate_counts': {'total': 0, 'pending': 0, 'applied': 0, 'blocked': 0, 'deferred': 0, 'duplicate_skipped': 0},
        'output_hashes': {
            'source-map.jsonl': sha((pkg / 'source-map.jsonl').read_bytes()),
            'semantic-units.jsonl': sha((pkg / 'semantic-units.jsonl').read_bytes()),
            'candidate-ledger.jsonl': sha((pkg / 'candidate-ledger.jsonl').read_bytes()),
        },
        'unresolved': [],
    }
    (pkg / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    (pkg / 'summary.md').write_text(f'# {a.chapter} — 语义阅读与候选裁决\n\n源文 {n} 行，{len(blocks)} 块。待 Agent 逐块阅读裁决。\n', encoding='utf-8', newline='\n')
    print(f'{a.chapter}: {n} 行, {len(blocks)} 块 -> {pkg}')


if __name__ == '__main__':
    main()
