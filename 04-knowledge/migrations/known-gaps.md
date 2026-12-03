# Known gaps

## 1. object 类型缺口（器物 / 田产 / 牌位）

- 状态：**待第③步评估是否新增 `object` 类**。
- 影响字段：`family.custody[].object_ref`、`archive.holdings[].item_ref`。
- 当前允许目标：`arv-` / `wrk-`；实物无 unit 时写 `unresolved:<原文>`。
- 禁止：现在新造类型、建占位 unit、用 `work` 硬代实物。
- 评估前不处理；本项不得在 Step 3 前删除。

## 待第③步评估（本单挂账）

- superseded_by — 待第③步评估
- existed_period — 待第③步评估
- attested_period — 待第③步评估
- 枚举补「其他」 — 待第③步评估
- term 的 senses[] 拆分 — 待第③步评估
- function_secondary — 待第③步评估
- 归属判定表 — 待第③步评估
- 反查索引机制 — 待第③步评估
- civilization 定义 — 待第③步评估
- place 无结构化时间字段 — 待第③步评估
- place 缺「位于某地理区域内」关系（admin_parent_ref 仅限行政区）— 待第③步评估
- term_kind 无「考古学文化」值，且 term 无 summary 兜底 — 待第③步评估
- 「补卡」操作未定义（已有 unit 再次被扫到时的处置）— 待第③步
- ownership 问返回值域未定义（pass / fail 之外存在 existing_target）— 待第③步
- 容器内 evidence_ref 必填但库无 evidence 类型，不可解析 — 待第③步
- candidate-ledger.state 值域未定义（applied/deferred/duplicate_skipped/blocked）— 待第③步
- 准入四问结果值域未定义（pass/fail/blocked/existing_target）— 待第③步

## 待第④步评估

- place 建卡门槛过低（仅 place_kind 必填）— 待第④步评估

## 待第④步边界审查

- 生产场地类对象（采石场 / 矿场 / 工场）place 与 architecture 均不合身 — 待第④步边界审查
- 关系层无谓词，"前驱/后继"等语义关系只能进 related_unit_refs（无类型）— 待第④步
- event_kind 六值全为政治史/自然史事件，无学术·技术·文化类 — 待第④步
- summary 与结构化字段重叠时无自动判定，仅靠人工 — 待第④步
