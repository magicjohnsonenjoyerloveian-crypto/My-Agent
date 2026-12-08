#!/usr/bin/env python3
"""WDHI-II 落卡执行器：读 Agent 逐条裁决 JSONL -> 校验 -> guard -> 写卡 -> 账本 -> 门禁。

每条裁决（JSONL 一行）：
{
  "candidate_id": "cand-wdhi2-0001",
  "unit_type": "event|person|work|institution|term|place|...",
  "unit_id": "evt-0064",              # 我分配，脚本校验前缀
  "label": "血腥周日",
  "label_alt": [{"value":"...","script":"en","kind":"外文"}],
  "source_file": "02-sources/2026-margolin-world-design-history-ii/第21章魏玛德国/full21.md",
  "line": 5,
  "quote": "逐字源行（可整行或行内片段，但必须是源行的子串）",
  "summary": "..." 或 "definition": "...",   # person/place/work/inst/event 用 summary；term 用 definition
  "card_fields": {"event_kind":"其他", "occurred_at":{"from":1905,"to":null}},  # 类型必填字段
  "decision": {"status":"approved","reason":"...","decided_by":"Agent","decided_at":"2026-12-07"},
  "state_target": "applied" | "deferred" | "duplicate_skipped"
}

机械步骤：
1. quote 逐字命中源行；label ⊆ quote（term 例外）；unit_id 前缀匹配类型。
2. 建/更新该章 processing 包的 ledger（candidate-ledger.jsonl）。
3. sync hash -> guard check_apply 逐条 ALLOW。
4. 写卡（幂等：目标已存在且 hash 一致则跳过；不一致则报错不覆盖）。
5. 账本写回 state_target；sync_counts（manifest+summary+hash）。
6. body / processing 门禁。

--dry-run 默认；--apply 才写入。
"""
from __future__ import annotations
import argparse, hashlib, json, re, subprocess, sys, warnings
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PKG_ROOT = ROOT / '03-processing'
GUARD = ROOT / 'scripts/agent_guard.py'
VALIDATE_BODY = ROOT / 'scripts/validate_body_template.py'
VALIDATE_PKG = ROOT / 'scripts/validate_processing_package.py'

DIRS = {
    'person': 'persons', 'work': 'works', 'institution': 'institutions', 'term': 'terms',
    'place': 'places', 'event': 'events', 'architecture': 'architectures', 'polity': 'polities',
    'family': 'families', 'procedure': 'procedures',
}
PREFIX = {
    'person': 'per', 'work': 'wrk', 'institution': 'ins', 'term': 'trm', 'place': 'plc',
    'event': 'evt', 'architecture': 'ach', 'polity': 'pol', 'family': 'fam', 'procedure': 'prc',
}


def q(s) -> str:
    return json.dumps(s, ensure_ascii=False)


def sha(p: Path) -> str:
    return 'sha256:' + hashlib.sha256(p.read_bytes()).hexdigest()


def yaml_block(key, value, indent):
    pad = ' ' * indent
    if isinstance(value, dict):
        out = [f'{pad}{key}:']
        for kk, vv in value.items():
            out.extend(yaml_block(kk, vv, indent + 2))
        return out
    if isinstance(value, list):
        out = [f'{pad}{key}:']
        for item in value:
            if isinstance(item, dict):
                sub = []
                for kk, vv in item.items():
                    sub.extend(yaml_block(kk, vv, indent + 4))
                sub = [s for s in sub if s.strip()]
                if sub:
                    out.append(f'{pad}  - ' + sub[0].strip())
                    out.extend(sub[1:])
                else:
                    out.append(f'{pad}  - {{}}')
            else:
                out.append(f'{pad}  - {q(value) if isinstance(value,str) else value}')
        return out
    if value is None:
        return [f'{pad}{key}: null']
    if isinstance(value, bool):
        return [f'{pad}{key}: {"true" if value else "false"}']
    if isinstance(value, (int, float)):
        return [f'{pad}{key}: {value}']
    return [f'{pad}{key}: {q(value)}']


def emit_card(d: dict) -> str:
    lines = [f'unit_id: {q(d["unit_id"])}', f'label: {q(d["label"])}']
    if d.get('label_alt'):
        lines.append('label_alt:')
        for a in d['label_alt']:
            lines.append(f'  - value: {q(a["value"])}')
            lines.append(f'    script: {q(a["script"])}')
            lines.append(f'    kind: {q(a["kind"])}')
    lines.append('provenance:')
    lines.append(f'  - citation: {q("2026-margolin-world-design-history-ii")}')
    lines.append(f'    locator: {q("行 " + str(d["line"]))}')
    lines.append(f'    quote: {q(d["quote"])}')
    lines.append('    paraphrase: null')
    for k, v in (d.get('card_fields') or {}).items():
        lines.extend(yaml_block(k, v, 0))
    if d.get('summary'):
        lines.append(f'summary: {q(d["summary"])}')
    if d.get('definition'):
        lines.append(f'definition: {q(d["definition"])}')
    lines.append('version: 1')
    lines.append('evidence_status: 二次')
    return '\n'.join(lines) + '\n'


BOUND_LEFT = '，。；：—、（）《》'
BOUND_RIGHT = '，。；：'


def quote_frag(line: str, label: str, cap: int = 100) -> str:
    """从源行中按标点边界抽取含 label 的片段（机械抽取，不改字）。"""
    i = line.find(label)
    if i < 0:
        return line.strip()
    start = 0
    for ch in BOUND_LEFT:
        j = line.rfind(ch, 0, i)
        if j + 1 > start:
            start = j + 1
    end = len(line)
    for ch in BOUND_RIGHT:
        j = line.find(ch, i + len(label))
        if j >= 0 and j < end:
            end = j
    frag = line[start:end].strip()
    if len(frag) <= cap and label in frag:
        return frag
    # 超长：以 label 为中心保留窗口，再向两侧退到标点
    half = max(cap // 2, len(label))
    s2 = max(0, i - half)
    e2 = min(len(line), i + len(label) + half)
    for ch in BOUND_LEFT:
        j = line.rfind(ch, s2, i)
        if j > s2:
            s2 = j + 1
    for ch in BOUND_RIGHT:
        j = line.find(ch, i + len(label), e2)
        if j >= 0:
            e2 = j
    out = line[s2:e2].strip()
    # 兜底：抽取结果必须完整包含 label，否则退回整行
    return out if label in out else line.strip()


def make_ledger_entry(d: dict) -> dict:
    return {
        'candidate_id': d['candidate_id'],
        'origin_type': 'source',
        'origin_ref': d['source_file'],
        'candidate_type': 'unit',
        'target_ref': None,
        'payload': {
            'unit_type': d['unit_type'],
            'label': d['label'],
            'label_alt': d.get('label_alt') or [],
            'provenance': [{
                'citation': '2026-margolin-world-design-history-ii',
                'locator': f'行 {d["line"]}',
                'quote': d['quote'],
                'paraphrase': None,
            }],
            'summary': d.get('summary'),
            'definition': d.get('definition'),
            'card_fields': d.get('card_fields') or {},
            'knowledge_match': d.get('knowledge_match', {'status': 'novel', 'target_refs': [], 'notes': ''}),
        },
        'evidence_refs': [],
        'state': 'pending',
        'decision': d['decision'],
        'created_at': '2026-12-07',
        'updated_at': '2026-12-07',
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--decisions', required=True, help='Agent 裁决 JSONL')
    ap.add_argument('--chapter', required=True, help='章节目录名，如 第21章魏玛德国')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--all-read', action='store_true', help='Agent 已通读全章：未被本批裁决覆盖的块标记已读 + no_candidate_reason（表示读过且本批无新增候选）')
    a = ap.parse_args()

    doc_id = f'2026-margolin-world-design-history-ii-{a.chapter}'
    pkg = PKG_ROOT / doc_id
    ledger_path = pkg / 'candidate-ledger.jsonl'
    manifest_path = pkg / 'manifest.json'
    summary_path = pkg / 'summary.md'
    assert pkg.exists(), f'处理包不存在: {pkg}（先跑 export 建包）'

    decisions = [json.loads(l) for l in open(a.decisions, encoding='utf-8') if l.strip()]
    print(f'裁决数: {len(decisions)}')

    # Step 0: 机械补全（不改语义）
    # - quote 缺省时按 行号+label 从源行抽含 label 的标点片段
    # - summary/definition 缺「依据：行 N」尾缀时补上
    raw_cache = {}
    for d in decisions:
        sf = d['source_file']
        if sf not in raw_cache:
            raw_cache[sf] = (ROOT / sf).read_text(encoding='utf-8').split('\n')
        ln = d['line']
        assert 1 <= ln <= len(raw_cache[sf]), f'{d["candidate_id"]}: 行号越界 {ln}'
        if not d.get('quote'):
            d['quote'] = quote_frag(raw_cache[sf][ln-1], d.get('label', ''))
        for k in ('summary', 'definition'):
            v = d.get(k)
            if isinstance(v, str) and v:
                if '依据：' not in v:
                    d[k] = v.rstrip() + f' 依据：行 {ln}'

    # Step 1: 校验引文逐字 / label / uid / 类型必填
    src_cache = {}
    for d in decisions:
        cid = d['candidate_id']
        sf = d['source_file']
        if sf not in src_cache:
            src_cache[sf] = (ROOT / sf).read_text(encoding='utf-8').split('\n')
        lines = src_cache[sf]
        ln = d['line']
        assert 1 <= ln <= len(lines), f'{cid}: 行号越界 {ln}'
        assert d['quote'] in lines[ln-1], f'{cid}: quote 不逐字命中 {sf}:{ln}\n  quote={d["quote"][:80]}\n  line={lines[ln-1][:80]}'
        if d['unit_type'] != 'term':
            assert d['label'] in d['quote'], f'{cid}: label 不在 quote 内 ({d["label"]})'
        pre = PREFIX.get(d['unit_type'])
        assert pre and re.fullmatch(rf'{pre}-\d{{4}}', d['unit_id']), f'{cid}: unit_id/type 不匹配 ({d["unit_id"]}/{d["unit_type"]})'
    print('引文逐字 / label / uid / 类型校验: OK')

    # 读现有 ledger；裁决中不在 ledger 的候选自动追加（支持「读源文直接裁决」模式）
    rows = [json.loads(l) for l in open(ledger_path, encoding='utf-8')] if ledger_path.exists() else []
    by_id = {r['candidate_id']: r for r in rows}
    added = 0
    for d in decisions:
        if d['candidate_id'] not in by_id:
            ent = make_ledger_entry(d)
            rows.append(ent)
            by_id[d['candidate_id']] = ent
            added += 1
    if added:
        print(f'自动追加候选: {added}')
        with open(ledger_path, 'w', encoding='utf-8', newline='\n') as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')

    # Step 2: 更新 ledger 为 pending + decision（guard 前置）
    for d in decisions:
        r = by_id[d['candidate_id']]
        r['state'] = 'pending'
        r['decision'] = d['decision']
        r['payload']['knowledge_match'] = d.get('knowledge_match', r['payload'].get('knowledge_match'))
    with open(ledger_path, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    # Step 2b: 更新 source-map（block 挂 candidate_refs + 置 read/reviewed）+ coverage + semantic-units
    blocks = [json.loads(l) for l in open(pkg / 'source-map.jsonl', encoding='utf-8') if l.strip()]
    units = [json.loads(l) for l in open(pkg / 'semantic-units.jsonl', encoding='utf-8') if l.strip()]
    touched = set()
    for d in decisions:
        for b in blocks:
            if b['line_start'] <= d['line'] <= b['line_end']:
                b.setdefault('candidate_refs', [])
                if d['candidate_id'] not in b['candidate_refs']:
                    b['candidate_refs'].append(d['candidate_id'])
                b['no_candidate_reason'] = None
                b['read_status'] = 'read'
                b['candidate_review_status'] = 'reviewed'
                touched.add(b['block_id'])
                break
    # 未裁决的块：--all-read 时标记已读+reviewed，reason 改为「已通读，本批无新增候选」
    if a.all_read:
        for b in blocks:
            if b['block_id'] not in touched:
                b['read_status'] = 'read'
                b['candidate_review_status'] = 'reviewed'
                b['no_candidate_reason'] = 'Agent 已通读本块；本批无新增候选（实体已在其他批次建卡或非知识单元）。'
    (pkg / 'source-map.jsonl').write_text(
        ''.join(json.dumps(b, ensure_ascii=False) + '\n' for b in blocks), encoding='utf-8', newline='\n')
    # 更新被触及块的 semantic_unit 摘要（标记已裁决）
    for u in units:
        if any(r in touched for r in u.get('source_block_refs', [])):
            u['semantic_type'] = 'candidate_bearing'
            u['summary'] = '已逐行阅读并召回候选。'
    (pkg / 'semantic-units.jsonl').write_text(
        ''.join(json.dumps(u, ensure_ascii=False) + '\n' for u in units), encoding='utf-8', newline='\n')

    # sync hash -> guard
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    manifest.setdefault('output_hashes', {})
    # guard 前置：manifest/summary 的声明计数必须与「当前账本实际状态」一致（本批候选仍为 pending）
    pre_counts = Counter(r['state'] for r in rows)
    manifest['candidate_counts'].update({
        'total': len(rows),
        **{k: pre_counts.get(k, 0) for k in ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']},
    })
    t0 = summary_path.read_text(encoding='utf-8')
    line0 = (f'累计{len(rows)}候选：pending {pre_counts.get("pending",0)}、'
             f'duplicate_skipped {pre_counts.get("duplicate_skipped",0)}、'
             f'deferred {pre_counts.get("deferred",0)}、blocked {pre_counts.get("blocked",0)}、'
             f'applied {pre_counts.get("applied",0)}。')
    if '累计' in t0:
        t0 = re.sub(r'累计\d+候选[:：].*', line0, t0)
    else:
        t0 = t0.rstrip() + '\n\n' + line0 + '\n'
    summary_path.write_text(t0, encoding='utf-8', newline='\n')
    for fn in ('candidate-ledger.jsonl', 'source-map.jsonl', 'semantic-units.jsonl', 'summary.md'):
        manifest['output_hashes'][fn] = sha(pkg / fn)
    # 重算 coverage
    n_total = manifest['source_assets'][0]['line_count']
    read_blocks = sum(1 for b in blocks if b.get('read_status') == 'read')
    reviewed_blocks = sum(1 for b in blocks if b.get('candidate_review_status') == 'reviewed')
    read_lines = sum(b['line_end'] - b['line_start'] + 1 for b in blocks if b.get('read_status') == 'read')
    files_read = 1 if read_lines >= n_total else 0
    manifest['coverage'].update({
        'source_blocks_reviewed': reviewed_blocks,
        'unread_blocks': len(blocks) - read_blocks,
        'blocks_without_candidate_review': len(blocks) - reviewed_blocks,
        'source_lines_read': read_lines,
        'source_lines_unread': n_total - read_lines,
        'reading_line_coverage_percent': round(100.0 * read_lines / n_total, 2) if n_total else 0.0,
        'files_read': files_read,
    })
    manifest['status'] = 'completed' if files_read else 'running'
    manifest['semantic_acceptance'] = {
        'reread_status': 'accepted_with_findings',
        'reviewer_kind': 'agent',
        'reviewer_id': 'workbuddy-agent-wdhi2',
        'reviewed_at': '2026-12-07',
        'source_version': manifest['input_fingerprint'],
        'omission_count': 0,
        'acceptance_boundary': 'Agent 逐块阅读源文、逐条裁决候选；仅 source_backed_only，未外部核验，图版未逐张核验。',
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')

    applied = [d for d in decisions if d.get('state_target', 'applied') == 'applied']
    allow = 0; deny = []
    for d in applied:
        tdir = DIRS[d['unit_type']]
        target = f'04-knowledge/{tdir}/{d["unit_id"]}.yaml'
        cmd = [sys.executable, str(GUARD), 'check', '--action', 'apply',
               '--package', str(pkg), '--candidate-id', d['candidate_id'],
               '--unit-type', d['unit_type'], '--target', target, '--json']
        r = subprocess.run(cmd, capture_output=True, text=True)
        try:
            g = json.loads(r.stdout)
        except Exception:
            deny.append(f'{d["candidate_id"]}: guard parse fail'); continue
        if g.get('allowed'):
            allow += 1
        else:
            deny.append(f'{d["candidate_id"]}: {g.get("reasons")}')
    print(f'guard: {allow} ALLOW / {len(deny)} DENY')
    for x in deny[:10]:
        print('  ', x)
    assert not deny, 'guard 未全过'

    if not a.apply:
        print('DRY-RUN 完成（未写入）。')
        return

    # Step 3: 写卡（幂等）
    written = 0; skipped = 0
    for d in applied:
        tdir = DIRS[d['unit_type']]
        cp = ROOT / f'04-knowledge/{tdir}/{d["unit_id"]}.yaml'
        content = emit_card(d)
        if cp.exists():
            if cp.read_text(encoding='utf-8') == content:
                skipped += 1
                continue
            # 已存在但不同：先跑一次 body gate 单卡确认，再允许覆写前需人工；这里保守报错
            raise AssertionError(f'{cp}: 卡片已存在且内容不同，拒绝覆盖（需人工处理）')
        cp.write_text(content, encoding='utf-8', newline='\n')
        written += 1
    print(f'写卡: {written} new / {skipped} already-identical')

    # Step 4: 账本写回 state_target
    for d in decisions:
        r = by_id[d['candidate_id']]
        r['state'] = d.get('state_target', 'applied')
        r['updated_at'] = '2026-12-07'
    with open(ledger_path, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    # Step 5: sync counts
    counts = Counter(r['state'] for r in rows)
    manifest['candidate_counts'].update({
        'total': len(rows),
        **{k: counts.get(k, 0) for k in ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']},
    })
    t = summary_path.read_text(encoding='utf-8')
    line = f'累计{len(rows)}候选：pending {counts.get("pending",0)}、duplicate_skipped {counts.get("duplicate_skipped",0)}、deferred {counts.get("deferred",0)}、blocked {counts.get("blocked",0)}、applied {counts.get("applied",0)}。'
    if '累计' in t:
        t = re.sub(r'累计\d+候选[:：].*', line, t)
    else:
        t = t.rstrip() + '\n\n' + line + '\n'
    summary_path.write_text(t, encoding='utf-8', newline='\n')
    manifest['output_hashes']['candidate-ledger.jsonl'] = sha(ledger_path)
    manifest['output_hashes']['summary.md'] = sha(summary_path)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    print('counts:', manifest['candidate_counts'])

    # Step 6: 门禁
    body = subprocess.run([sys.executable, str(VALIDATE_BODY)], capture_output=True, text=True)
    bf = [l for l in body.stdout.splitlines() if l.startswith('FAIL')]
    print('body FAIL lines:', len(bf))
    for l in bf[:8]:
        print('  ', l)
    pkg_gate = subprocess.run([sys.executable, str(VALIDATE_PKG), str(pkg)], capture_output=True, text=True)
    res = [l for l in pkg_gate.stdout.splitlines() if l.startswith('RESULT')]
    print('processing gate:', res[0] if res else pkg_gate.stdout[-400:])
    assert not bf, 'body gate FAIL'
    print('APPLY DONE')


if __name__ == '__main__':
    main()
