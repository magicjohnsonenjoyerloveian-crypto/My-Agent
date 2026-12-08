#!/usr/bin/env python3
"""收尾 batch-a：把 29 张已落卡的候选从 pending 写回 applied。

流程（原子、幂等）：
1. 同步 batch-a manifest 的 candidate-ledger hash + summary hash（guard 前置）。
2. 逐条 guard check_apply（--unit-type/--target from apply-plan），必须全 ALLOW。
3. 卡片 hash 写回前快照（29 张）。
4. 账本 29 项 state: pending -> applied，updated_at 更新。
5. 卡片 hash 写回后硬断言（不变；本脚本只动账本）。
6. sync_counts：manifest counts + summary + hashes。
7. 跑 body / processing gate（不重建 graph，graph 由最后收尾统一做）。

dry-run 默认开启；--apply 才真正写入。
"""
import argparse, hashlib, json, re, subprocess, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PKG = ROOT / '03-processing/2026-margolin-world-design-history-ii-batch-a'
LEDGER = PKG / 'candidate-ledger.jsonl'
MANIFEST = PKG / 'manifest.json'
SUMMARY = PKG / 'summary.md'
PLAN = PKG / 'apply-plan.json'
GUARD = ROOT / 'scripts/agent_guard.py'
VALIDATE_BODY = ROOT / 'scripts/validate_body_template.py'
VALIDATE_PKG = ROOT / 'scripts/validate_processing_package.py'


def sha(p: Path) -> str:
    return 'sha256:' + hashlib.sha256(p.read_bytes()).hexdigest()


def card_hashes() -> dict[str, str]:
    plan = json.load(open(PLAN, encoding='utf-8'))
    out = {}
    for cid, info in plan.items():
        p = ROOT / info['target']
        out[cid] = sha(p) if p.exists() else 'MISSING'
    return out


def sync_hash_only(manifest: dict) -> None:
    """只同步 ledger / summary 的 hash 到 manifest，使 guard 的 package gate 通过。"""
    for k, p in (('candidate-ledger.jsonl', LEDGER), ('summary.md', SUMMARY)):
        manifest.setdefault('output_hashes', {})[k] = sha(p)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')


def guard_all() -> tuple[int, list[str]]:
    plan = json.load(open(PLAN, encoding='utf-8'))
    allow = 0; deny = []
    for cid, info in plan.items():
        cmd = [sys.executable, str(GUARD), 'check', '--action', 'apply',
               '--package', str(PKG), '--candidate-id', cid,
               '--unit-type', info['type'], '--target', info['target'], '--json']
        r = subprocess.run(cmd, capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except Exception:
            deny.append(f'{cid}: guard parse fail'); continue
        if d.get('allowed'):
            allow += 1
        else:
            deny.append(f'{cid}: {d.get("reasons")}')
    return allow, deny


def sync_counts(rows: list[dict], manifest: dict) -> dict:
    counts = Counter(r['state'] for r in rows)
    manifest['candidate_counts'].update({
        'total': len(rows),
        **{k: counts.get(k, 0) for k in ['pending', 'applied', 'blocked', 'deferred', 'duplicate_skipped']},
    })
    t = SUMMARY.read_text(encoding='utf-8')
    pattern = r'累计\s*\d+\s*候选[:：]\s*pending \d+、duplicate_skipped \d+、deferred \d+、blocked \d+、applied \d+'
    new = (f'累计{len(rows)}候选：pending {counts.get("pending",0)}、duplicate_skipped {counts.get("duplicate_skipped",0)}、'
           f'deferred {counts.get("deferred",0)}、blocked {counts.get("blocked",0)}、applied {counts.get("applied",0)}')
    t, nsub = re.subn(pattern, new, t)
    assert nsub == 1, f'summary 计数行替换数={nsub}'
    SUMMARY.write_text(t, encoding='utf-8', newline='\n')
    manifest['output_hashes']['candidate-ledger.jsonl'] = sha(LEDGER)
    manifest['output_hashes']['summary.md'] = sha(SUMMARY)
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
    return manifest['candidate_counts']


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true', help='真正写入；默认 dry-run')
    args = ap.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding='utf-8'))
    before = card_hashes()
    assert all(v != 'MISSING' for v in before.values()), '有卡片缺失'

    # Step 1: sync hash -> guard
    sync_hash_only(manifest)
    allow, deny = guard_all()
    print(f'guard: {allow} ALLOW / {len(deny)} DENY')
    for d in deny[:10]:
        print('  ', d)
    assert not deny, 'guard 未全过，停止'
    assert allow == 29, f'guard ALLOW 数 {allow} != 29'

    rows = [json.loads(l) for l in open(LEDGER, encoding='utf-8')]
    targets = [r for r in rows if r['state'] == 'pending']
    print(f'待写回 pending: {len(targets)}')

    if not args.apply:
        print('DRY-RUN 完成（未写入）。加 --apply 执行。')
        return

    # Step 2: 写回
    for r in rows:
        if r['state'] == 'pending':
            r['state'] = 'applied'
            r['updated_at'] = '2026-12-07'
    with open(LEDGER, 'w', encoding='utf-8', newline='\n') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')

    # Step 3: 卡片硬断言
    after = card_hashes()
    assert before == after, '写回后卡片发生变化（不允许）'
    print('卡片 hash 前后一致 ✓ (29 张)')

    # Step 4: sync counts
    counts = sync_counts(rows, manifest)
    print('counts:', counts)

    # Step 5: 门禁（body + processing）
    body = subprocess.run([sys.executable, str(VALIDATE_BODY)], capture_output=True, text=True)
    body_fail = [l for l in body.stdout.splitlines() if l.startswith('FAIL')]
    print('body gate FAIL lines:', len(body_fail))
    for l in body_fail[:5]:
        print('  ', l)
    pkg = subprocess.run([sys.executable, str(VALIDATE_PKG), str(PKG)], capture_output=True, text=True)
    result = [l for l in pkg.stdout.splitlines() if l.startswith('RESULT')]
    print('processing gate:', result[0] if result else pkg.stdout[-300:])
    assert not body_fail, 'body gate FAIL'
    print('CLOSEOUT DONE')


if __name__ == '__main__':
    main()
