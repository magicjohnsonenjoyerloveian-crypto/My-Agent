# version 基线定义（已裁）

日期：2026-12-03

## 选择

选 **甲**：`version = 1` 定义为「首次成卡基线」。

- tracking 回填（`version` / `evidence_status` 等）不计入版本递增。
- summary 末尾「依据：行 N」补录不计入版本递增。
- 只有**结构化内容字段**或 **provenance 的实质变更**才 `+1`。
- 批 2 改动的 4 张卡保持 `version: 1`，不改。

## 理由

`version` 表示卡片内容基线，不是编辑次数。把 tracking 回填和说明性后缀计入，会让每次补录都涨版本，版本号失去语义。

## plc-0002 version 追溯

- `c2424f7`：`version` 1 → 2。批 3 迁移：新增 `place.existed_period`，从 summary / paraphrase 移除年代区间。
- `cd7113d`：`version` 2 → 3。批 4 恢复 summary / paraphrase 年代区间。
- 两次改动在不同提交，`version: 3` 成立；不是凭空多出的一档。

## 与 §7.3 的关系

`01-domain/workflow/reading-extraction.md` §7.3 的「字段或 provenance 每次变更 +1」，按本记录解释为：**结构化内容字段或 provenance 实质变更**；不含 tracking 回填与 summary 依据行后缀。不得并行使用「所有字段变更都 +1」的算法。
