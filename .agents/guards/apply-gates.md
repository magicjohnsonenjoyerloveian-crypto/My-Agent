# Apply Gates v0.1

> 本文件定义 knowledge unit / claim / relation / evidence / automation 写回前的强制门禁。
>
> **过渡规则（§0 v2 五值已落地）**：本文件保持 **warn**，不恢复 **block**。恢复条件：库中存在至少 1 个走完整链路的真实 unit，且该 unit 在 block 模式下不被误拦。warn 输出必须显式区分「枚举不匹配」与「证据不足」两类原因。映射见 `04-knowledge/migrations/enum-evidence-status.md`。

## 一、KU 入库 Gate

写入 `04-knowledge/units/` 前必须满足：

1. processing manifest 明确声明 profile；新来源使用当前默认 profile。
2. 当前 profile 要求的 source spans、reading coverage、candidate ledger 和 decision ledger 均存在且闭合。
3. source span 或 source citation 已绑定。
4. 类型在 `01-domain/taxonomy-registry.md` 的受控词表中。
5. 至少 1 个真实 source，且 `source_count` 与来源记录一致。
6. Agent 已完成语义阅读与类型裁决；机械覆盖检查不能替代该判断。

## 二、Claim 入库 Gate

写入 claim 登记表前必须满足：

1. `statement_zh` 和 `statement_en` 均已填写（无英文原文时，`statement_en` 可标注为翻译或留空并说明）。
2. `source.doc_id` 已绑定。
3. `claim_type` 在受控词表中。
4. 不得将术语直接写成 claim。
5. 单一来源支持的 claim 不得标记为 consensus `定论`。

> 操作注记（changeset AK，2026-12-05）：`source_backed_only` 摄入包中，源文无英文原文时 `statement_en` 写 `null`，并在该条 `notes` 统一注明「源文无英文原文，本项目不外部核验」。第 1 条原已允许「留空并说明」，此注记只统一写法，不改变第 5 条约束，也不得据此标 `externally_verified` 或 `verification_level: L1–L7`。字段表见 `01-intake/ingest/references/claim-registry-schema.md`。

## 三、Relation 入库 Gate

写入 relation 前必须满足：

1. `relation_type` 在受控词表中。
2. source_type / target_type 符合类型约束。
3. 双向关系的 inverse_relation_type 正确。
4. `evidence_ref` 或 `claim_id` 已绑定。
5. 不得把 legacy `related` 自动提升为 `evidence_backed_relation`。

## 四、Evidence Apply Gate

交给 `verify_apply_evidence.py` 写回 evidence 前必须满足：

1. collect 阶段已完成，evidence JSONL 已生成。
2. Agent 已审核 evidence 质量，或自动化风险分级为 L1。
3. `match_quality` 不为 `none`。
4. 不因百科页面存在自动标记 verified。
5. 单一 limited-scope evidence 不得写成 consensus `定论`。

## 五、可控自动化 Gate

使用 `scripts/evidence_batch_runner.py` 编排 evidence 队列时，必须遵守：

1. 只生成当前工作包实际需要的 manifest、candidate/evidence/apply ledger 和 summary；禁止固定生成空队列。
2. `--dry-run-apply` 只允许调用 `verify_apply_evidence.py --dry-run`。
3. `--apply-low-risk` 只允许处理 `.agents/guards/automation-risk-policy.md` 中定义的 L1 existing-KU evidence。
4. L2 项必须进入 Agent review，不得自动 apply。
5. L3 项必须进入 defer queue，不得自动创建 event KU 或 consensus `定论` 的 claim。
6. 自动化批次结束后先跑最近邻门禁；仅在工作包发布时运行完整 closure。

详细风险分级见 `.agents/guards/automation-risk-policy.md`。
