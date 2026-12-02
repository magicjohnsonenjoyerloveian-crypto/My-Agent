# 验证结果处理

本文件以当前两阶段验证模型为准，替代旧的单阶段结果写法。

> **过渡规则（§0 v2 五值已落地）**：本文件保持 **warn**，不恢复 **block**。恢复条件：库中存在至少 1 个走完整链路的真实 unit，且该 unit 在 block 模式下不被误拦。warn 输出必须显式区分「枚举不匹配」与「证据不足」两类原因。映射见 `04-knowledge/migrations/enum-evidence-status.md`。

## 一、结果处理与状态裁决原则

1. 任何外部验证都先进入 evidence JSONL。
2. collect 阶段不直接写知识元。
3. apply 阶段由 `verify_apply_evidence.py` 统一写回；整批预检不通过时不得修改任何 KU 或 verification log。
4. 写回前必须支持 `--dry-run`。
5. 只有成功提交的 apply / no_delta 记录进入 `verification-log.md`；blocked / failed 留在 work package 状态与 summary。
6. `confidence`、`consensus` 与 `evidence_status` 的变化必须针对明确的 assertion scope 进行语义裁决。
7. 来源数量、标识符命中、时间经过或脚本分数都不能自动触发状态晋升或降级。
8. 本文件是 confidence / consensus 状态变化的唯一执行权威；其他 Skill 只引用，不另建阈值表。

## 二、推荐变更字段

当前 apply 阶段重点处理以下字段：

- `evidence_status`
- `confidence`
- `consensus`
- `last_verified`
- `updated`
- 正文 `## 验证状态`

## 三、阻断规则

以下情况应阻断或降级：

- 单一 evidence 不得把 `confidence` 升为 `high`。
- 多条 evidence 也不得仅因数量达到阈值而自动升为 `high`；必须确认来源独立性、支持范围和未解决冲突。
- `entity_identity_only` 不得单独把 `consensus` 升为 `定论`。
- `source_count` 不得自动递增。
- `last_verified` 或 `review_due` 到期只产生复核信号，不自动降低 `confidence`。
- 模型内部知识只能形成 `推测`。
- 消歧义页、弱标题匹配、关键字段冲突必须阻断或进入二次验证。

## 四、claim_scope 写回上限

旧 claim_scope 上限表基于已废弃的 evidence_status 枚举，已删除。evidence_status 五值由 Agent 按具体 evidence 裁决，不设自动上限表。

## 五、正文写入格式

```markdown
## 验证状态

- **证据状态**: 原始 / 转录 / 二次 / 存疑 / 推测
- **验证平台**: <平台名称>
- **匹配质量**: strong / medium / weak / N/A
- **验证日期**: YYYY-MM-DD
- **证据范围**: entity_identity_only / source_claim / ...
- **来源URL**: <URL，可选>
- **说明**: <补充说明，可选>
```

## 六、运行记录与恢复

- apply 结果写入 `verification-log.md`，阻断和失败同时进入命令结果或工作包 summary。
- 仓库级全局 runtime state 已退役；默认 dry-run / apply 不写状态文件。
- 只有需要恢复的长任务才显式传入 `--state-file <work-package>/runner-state.json`。
- `--resume` 必须与同一批次的 `--state-file` 一起使用，并核对 evidence 的规范化 SHA-256；输入变化时直接拒绝恢复。
- apply 使用同目录临时文件和原子替换；任一提交失败时恢复本批已替换的原文件，不生成持久 `.bak`。
