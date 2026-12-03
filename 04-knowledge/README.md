# 04-knowledge — 知识本体

三层结构：

- `types.yaml` — 13 类类型注册表（目录成立的唯一凭据；不构成实例许可）
- 类型目录 — 由 `types.yaml` 登记，例如 `places/`、`persons/`
- `structure/` — 结构节点（domain / dimension / theme / topic）
- `quality/` — 断言与证据（claim / evidence）
- `other-pool/` — 未归类暂存池（不是 KU 类型）；不建卡、不计入类型统计
- `migrations/` — 枚举与字段迁移对照表（Step 3 前不得删除）
- `audit/` — 第④步边界清单与审查记录

写入前必须通过 `.agents/guards/apply-gates.md`。
`claim` 不是 knowledge unit；不要把它放进 `units/`。
