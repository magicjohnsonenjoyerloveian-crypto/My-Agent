# B1a 裁决：K1 优先（已裁，待落地）

日期：2026-12-03

## 裁决

- `publication.work_ref` 禁止 `unresolved:`；K1 优先于 G1。
- G1 改为：「任何 `_ref` / `_refs` 解析失败，必须写 `unresolved:<原文>`，不得留空字符串。唯一例外：`work_ref`；`work_ref` 解析失败一律 FAIL。硬约束字段要增，必须在契约本处显式登记，不许默认延伸。」
- `publication` 无对应 `wrk-` 时：
  - 记 `pending`；
  - 不建卡；
  - `decision.reason` 写明缺哪张 work。
- 全库扫描 `unresolved:`，逐条判：
  - 能补 → 补卡；
  - 不能补 → 留痕。

## 扫描结果

- `04-knowledge/*/*.yaml` 卡内 `unresolved:`：**0 条**。
- `evt-0001` 原先的 `unresolved:丹尼尔·威尔逊` 已由 `per-0002` 替换。
- 文档 / feedback 中的 `unresolved:` 字样不是卡内引用，不计入本清单。

## 未落地

- 未改契约 G1 原文。
- 未改 `types.yaml`、字段清单、校验脚本。
- 未新建 publication 卡，未改任何卡内容。

## 影响

- `publication` 的 `work_ref` 无解时不再建卡，改记 `pending`；`pub-0001` 的既有 blocked 记录保持。
- G1 的例外条文待契约修订时落地。
