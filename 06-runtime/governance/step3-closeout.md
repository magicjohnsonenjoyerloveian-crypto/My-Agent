# 第三步收尾判定

日期：2026-12-03

依据：第七轮验收 PASS；第八轮验收 PASS（识别层）。

## 已完成覆盖

- 平铺字段
- 容器
- ref 解析
- 时间格式（单点 / 公元前）
- 三态
- 规则拦截
- 字面级重复检测

## 校验口径

- `field list vs template (12 types)` 的 12 = 13 − `civilization`。排除依据：`civilization` 在 `types.yaml` 为 `fields: undefined`，仅允许信封字段（契约 6.15），且 `body-template.md` 不提供骨架（V5）。

## 未覆盖

以下均移交第④步：

- `family` / `archive` / `polity` / `architecture` / `procedure` / `civilization`：结构已定、无材料未检验 — 移第④步
- 跨源边（`seat_ref` / `sponsor_ref`）：结构已定、无材料未检验 — 移第④步
- 补卡机制：未定义，未实测 — 已转 B6
- 同物异名判定：仅验证包含关系一例 — 已转 B7
- mentioned_no_update 值域缺失 — 已转 B4

## 安排

- 第三步结束。第③步内不再安排建卡。
