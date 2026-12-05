# Batch A — 语义验收（2026-12-05）

- 批次号：A-2026-12-05
- 范围：`03-processing/2026-margolin-world-design-history-i/` 的 `manifest.semantic_acceptance`、`summary.md`、`semantic-acceptance-findings.md`
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-A.tar.gz`

## 复读

- 6 组只读代理逐文件全文阅读 24 份来源；正文、标题、图注与书目均读。
- 彩图/原图未重开；未做外文原版 OCR；未做外部史实核验。
- 代理报告行数合计 8680；manifest 机械覆盖 8693 行；差异为末行/空行计数口径，不用于验收。

## 结果

- `reread_status`: `accepted_with_findings`
- `reviewer_kind`: `agent`
- `reviewer_id`: `claude-code-my-agent-fc-6-readers`
- `reviewed_at`: `2026-12-05`
- `source_version`: 见 manifest `input_fingerprint`
- `omission_count`: 46
- 另发现：17 项误述、1 项图注错配、6 个需修正候选
- 逐条：`03-processing/2026-margolin-world-design-history-i/semantic-acceptance-findings.md`

## 状态

- `manifest.status`: `completed`（只表示 processing 完成，不表示候选已写回）
- `candidate_counts`: pending 4795 / duplicate_skipped 3 / deferred 4 / blocked 19 / applied 0
- 本批未写回任何知识卡。

## 门禁

- `validate_processing_package.py`: PASS（ok=18, warn=0, error=0）
- `validate_body_template.py`: PASS（48 卡，4 既有 WARN，0 FAIL）
- `agent_guard.py check --action inspect`: ALLOW

## 阻断

- civilization 字段契约/写回被 `agent_guard.py` 的 `PROTECTED_PATHS`（`04-knowledge/types.yaml`、`knowledge-unit-field-contract.md`）与 `check_apply` 的 `fields=defined` 要求阻断；待用户决定是否解冻。
