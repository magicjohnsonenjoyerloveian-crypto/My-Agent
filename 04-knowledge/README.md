# 04-knowledge — 知识本体

三层结构：

- `units/` — 知识元（默认 13 类）
- `structure/` — 结构节点（domain / dimension / theme / topic）
- `quality/` — 断言与证据（claim / evidence）
- `other-pool/` — 未归类暂存池（不是 KU 类型）；不建卡、不计入类型统计

写入前必须通过 `.agents/guards/apply-gates.md`。
`claim` 不是 knowledge unit；不要把它放进 `units/`。
