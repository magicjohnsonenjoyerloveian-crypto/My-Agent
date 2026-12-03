# B1b 实测：procedure.steps[].evidence_ref 仍必填

日期：2026-12-03

**标注：实测撞出**

## 实测

- full2 第2章建卡时，范铸法（行 182）具备完整步骤描述，可入 `procedure`。
- `procedure.steps[].evidence_ref` 按 `required-field-priority.md` 仍为必填；库内无 evidence 类型，无法解析。
- 结果：范铸法候选 `state: blocked`，未建卡。

## 待裁决

- 将 B1b 的「不逐条标注、证据以卡级 `provenance` 为准」扩到 `procedure.steps`；或
- 明确 `procedure` 不使用逐条 evidence，步骤证据统一由卡级 `provenance` 承载。

## 本轮边界

- 不改契约、字段清单、`body-template.md`、校验器。
- 不新建 evidence 类型。
