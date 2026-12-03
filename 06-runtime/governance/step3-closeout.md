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

以上为流程覆盖；校验器只覆盖 V1–V5 与 YAML parse，不含必填性与 ref 解析（B12 及其伴随项）。

## Q1 复核（2026-12-03）

- 原「5 张卡合格」结论作废。按新 Q1 复核：`per-0001`、`plc-0002`、`trm-0001`、`evt-0001`、`per-0002` 通过；`plc-0001` 不过（存疑），卡上标记待复核。
- 统计口径：**Q1 合格 5；必填完整 0；Q1 不合格 1（plc-0001）；必填缺失 12**（见 `04-knowledge/migrations/review-queue.md`）。

## Tracking 现状

- 原 5 张卡 0 项 tracking；本轮 `evt-0001`、`per-0002` 仅写 `version: 1`；其余五项 0 张。`consensus` / `confidence` 重算尚无载体。
- 裁决：`version` 必填；`evidence_status` 必填；`confidence` / `consensus` 可选；`last_verified` / `review_due` 可选。
- 本轮不改卡内容；补齐待脚本与 FAIL 处理阶段。

## 校验口径

- `field list vs template (12 types)` 的 12 = 13 − `civilization`。排除依据：`civilization` 在 `types.yaml` 为 `fields: undefined`，仅允许信封字段（契约 6.15），且 `body-template.md` 不提供骨架（V5）。

## 未覆盖

以下均移交第④步：

- `family` / `archive` / `polity` / `architecture` / `procedure` / `civilization`：结构已定、无材料未检验 — 移第④步
- 跨源边（`seat_ref` / `sponsor_ref`）：结构已定、无材料未检验 — 移第④步
- 补卡动作：已实测（per-0002），可关账；冲突路径未测 — B6 部分闭环
- 同物异名判定：仅验证包含关系一例 — 已转 B7
- mentioned_no_update 值域缺失 — 已转 B4

## 安排

- 第三步结束。第③步内不再安排建卡。
