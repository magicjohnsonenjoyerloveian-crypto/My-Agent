# 待复核卡清单（Q1 / 必填分列）

日期：2026-12-03

| unit_id | Q1 合格 | 必填完整 | 缺失拆分 | 待复核项 | 依据行号 | 日期 |
|---|---|---|---|---|---|---|
| `per-0001` | 是 | 否（缺 `version` / `evidence_status`） | 2 可补 | 补 tracking | 行 65 | 2026-12-03 |
| `plc-0001` | 否（存疑） | 否（缺 `version` / `evidence_status`） | 2 可补 | Q1 + tracking | 行 29 | 2026-12-03 |
| `plc-0002` | 是 | 否（缺 `version` / `evidence_status`） | 2 可补 | 补 tracking | 行 70（图注） | 2026-12-03 |
| `trm-0001` | 是 | 否（缺 `version` / `evidence_status`） | 2 可补 | 补 tracking | 行 37 / 39 | 2026-12-03 |
| `evt-0001` | 是 | 否（缺 `evidence_status` + 2 条 `participants[].evidence_ref`） | 1 可补 + 2 待裁 | 补 tracking；evidence_ref 待裁 | 行 65 | 2026-12-03 |
| `per-0002` | 是 | 否（缺 `evidence_status`） | 1 可补 | 补 tracking | 行 65 | 2026-12-03 |

统计口径：

- **Q1 合格**：5 张（`plc-0001` 不过，存疑）。
- **必填完整**：0 张；6 张均有缺失。
- **必填缺失合计**：12 处 = **10 可补 + 2 待裁**。
  - 可补 10：`version` ×4 + `evidence_status` ×6。
  - 待裁 2：`evt-0001` 的 `participants[0/1].evidence_ref`，受 B1b 阻断。
    - 修复不是「补值」，是二选一：引入 evidence 类型，或把 `participants[].evidence_ref` 改为可选。
- 「Q1 合格」与「必填完整」不是同一个「5」；不得合并成「5 张卡合格」。

> 卡首 `# 待复核` 是 YAML 注释，机器不可检，不作为统计依据；本表为台账。
