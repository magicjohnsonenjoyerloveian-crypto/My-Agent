# Known gaps

## 1. object 类型缺口（器物 / 田产 / 牌位）

- 状态：**待第③步评估是否新增 `object` 类**。
- 影响字段：`family.custody[].object_ref`、`archive.holdings[].item_ref`。
- 当前允许目标：`arv-` / `wrk-`；实物无 unit 时写 `unresolved:<原文>`。
- 禁止：现在新造类型、建占位 unit、用 `work` 硬代实物。
- 评估前不处理；本项不得在 Step 3 前删除。
