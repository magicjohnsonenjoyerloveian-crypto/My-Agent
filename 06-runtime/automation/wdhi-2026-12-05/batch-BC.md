# Batch B/C — 候选裁决与写回（2026-12-05）

- 批次号：BC-2026-12-05
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-B.tar.gz`
- 前置：A 阶段 `semantic_acceptance=accepted_with_findings`（46 项遗漏）；manifest status=completed。

## B 裁决

- 19 blocked：
  - 9 civilization：保持 blocked。`types.yaml` 仍 `fields=undefined`；`agent_guard.py` 的 `PROTECTED_PATHS` 含 `types.yaml` 与字段契约；用户 2026-12-05 决定不改保护文件。
  - 6 考古学文化：保持 blocked。`term_kind` 缺「考古学文化」值。
  - 2 polity：保持 blocked。`authority_bearer_refs` / `legitimation` 无据。
  - 1 architecture：保持 blocked。`site_ref` / `construction_phases` 不足。
  - 1 procedure：保持 blocked。`steps[].evidence_ref` 无 evidence 类型。
- 4 deferred：
  - `cand-wdhi-0266` / `0267` / `0316`：reconcile 后 applied（更新 `plc-0002` / `evt-0001` / `trm-0016`）。
  - `cand-wdhi-0317`：保持 deferred（石棺两纪年无独立证据）。
- other-pool 8 项人群/族属：重新裁决「继续留池」；理由写入 `other-pool.jsonl`。

## C 写回

- 新增 22 张：17 term（`trm-0035`—`trm-0051`）、5 person（`per-0007`—`per-0011`）。
- 更新 3 张既有卡：`plc-0002`、`evt-0001`、`trm-0016`。
- `applied` 25：`apply_kind=new_unit_file` 22（等于新增文件 22）；`apply_kind=existing_card_update` 3（0 新增文件）。
- 未建 civilization 卡；未改 `02-sources/`、`body-template.md`、`types.yaml`、`00-naming-and-envelope.md`。

## 门禁

- `validate_processing_package.py`：PASS（ok=18, warn=0, error=0）
- `validate_body_template.py`：PASS（70 卡；4 个既有 WARN，0 FAIL）
- `agent_guard.py check --action apply`：25/25 ALLOW
- `build_graph.py`：70 节点、7 条边、56 孤立、dangling 0、unresolved 2（`evt-0002` 赫梯人/埃及人）
- 孤立率 80%；按用户裁决只作信号，不作硬验收线。

## 计数

- total 4821；pending 4758；blocked 32；deferred 3；duplicate_skipped 3；applied 25。

## 下一批入口

- 剩余 pending 4758。按「章 + 类型」推进，优先 person / term / publication。
- 建议下一批：第 2 章 person / term / publication（先处理与既有 48 卡重叠的候选，再做新增）。
- civilization 9 项等待用户授权解除保护文件后再裁。
