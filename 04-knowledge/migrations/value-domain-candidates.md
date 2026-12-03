# 值域候选池

## `label_alt.kind`: 规范名

- 来源：B9 裁决（2026-12-03）。
- 现状：`01-domain/00-naming-and-envelope.md` #3 的 `label_alt.kind` 六值为 `别名 / 异写 / 外文 / 旧称 / 副题 / 原名`，不含「规范名」。
- 用途：规范化名进 `label_alt`；原文写法留在 `label`。
- 实例计数：**2**。
  1. `per-0002`：`label_alt` 因缺「规范名」一档留空。
  2. `per-0001`：Jurgensen / Jürgensen 拼写差异，规范名待入 `label_alt`。
- 状态：候选，未写入契约、未用于任何卡。
- 转正条件：契约裁决后写入；未转正前不得在卡中使用该值。

## `candidate-ledger.state`: mentioned_no_update

- 来源：B4（新材料提及既有对象但无新增内容）。
- 现状：`candidate-ledger.state` 五值（`pending` / `applied` / `blocked` / `deferred` / `duplicate_skipped`）不含此值。
- 用途：区分「只提及、无新增」与 `deferred`（可建 / 补卡机制未定）。
- 状态：候选，未写入契约、未用于任何账本。
- 转正条件：B4 的「新增内容」阈值定稿后裁决；未转正前不得在账本中使用。

