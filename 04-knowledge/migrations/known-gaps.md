# Known gaps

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

## 待第④步评估

- place 建卡门槛过低（仅 place_kind 必填）— 待第④步评估

## 待第④步边界审查

- 生产场地类对象（采石场 / 矿场 / 工场）place 与 architecture 均不合身 — 待第④步边界审查
- 关系层无谓词，"前驱/后继"等语义关系只能进 related_unit_refs（无类型）— 待第④步
- event_kind 六值全为政治史/自然史事件，无学术·技术·文化类 — 待第④步
- summary 与结构化字段重叠时无自动判定，仅靠人工 — 待第④步

## 待裁决（full2 批次，2026-12-04 合并）

- 考古学文化 10 个：走 term 还是 civilization 两种读法均通，未裁决；B3a 值域候选（term_kind 缺「考古学文化」值），实例 10 已超阈值 5
- 人群 / 族属 8 个：不属 13 类，未入 other-pool；入池会触发类型涌现判断，需裁决
- procedure 范铸法：steps[].evidence_ref 必填，库内无 evidence 类型（B1b 只覆盖 participants，未扩到 steps）
- 全库 47 张 evidence_status 均为「二次」，该字段当前等于常量（O3 枚举混轴实证），待第二份一手材料复评
