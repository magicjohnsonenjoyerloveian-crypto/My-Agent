# Automation Risk Policy v0.1

## Scope

`scripts/_evidence_policy.py` 是 evidence automation risk 的唯一可执行定义。
`scripts/evidence_batch_runner.py` 和 `scripts/verify_apply_evidence.py` 都必须使用它。

Runner 可以解析 evidence、分类风险、写入非空队列、调用 typed evidence apply path，并调用一次 change-aware closure。
它不得创建 knowledge unit、决定 claim 真值、选择 relation 类型、生成治理文案或执行 Git。

## Risk levels

| Level | Meaning | Automated action |
|---|---|---|
| `L1` | existing-KU, bounded evidence update | explicit dry-run; apply only with `--apply-low-risk` |
| `L2` | evidence or candidate requiring semantic review | non-empty `review_queue.jsonl` |
| `L3` | semantic boundary or unsafe state promotion | non-empty `defer_queue.jsonl` |

`L1` requires an existing `ku_path`, a controlled low-risk `claim_scope`, `strong` or `medium` match quality, and changes no stronger than `partially_verified`, `medium`, and `tentative`.

以下情况始终进入 `L3`：提议新 KU、`externally_verified`、`confirmed`、`high`、自动修改 `source_count`、显式 blocking reason、deferred event boundary。

## Output contract

每次运行都写 `plan.json`。队列文件只在存在记录时生成：

- `apply_candidates.jsonl`
- `no_delta_candidates.jsonl`
- `review_queue.jsonl`
- `defer_queue.jsonl`

队列缺失表示零记录；以 `plan.json` 中的计数为准。禁止固定生成空队列。

## Gates and closeout

`--run-gates` 调用一次 `scripts/run_sync_closure.py`。
生成刷新、完整验收、commit 和 push 属于 work package 收尾动作，不内嵌在 evidence runner 中。
