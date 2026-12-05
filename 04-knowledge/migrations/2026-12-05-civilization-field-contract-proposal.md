# civilization 字段契约提案（未生效）

日期：2026-12-05
状态：`proposed_blocked`

## 背景

第 2 章材料给出至少 9 个可指认的 civilization 实例（奥贝德、苏美尔、腓尼基、埃及、爱琴海、基克拉迪、克里特、迈锡尼、印度河流域）。按用户 2026-12-05 指示，先提出字段契约；但 `agent_guard.py` 将 `04-knowledge/types.yaml` 与 `knowledge-unit-field-contract.md` 列入 `PROTECTED_PATHS`，且 `check_apply` 要求 `types.yaml` 的 `fields=defined`。用户同日决定“保持 blocked”，不改保护文件。

## 对象边界

- 与 `place`：地理区域归 place；civilization 不是地理区域本身。
- 与 `polity`：政权归 polity；civilization 是跨政权/城邦的长期文明体。
- 与 `term`：term 是可定义名称/概念/器物；civilization 是历史文明实体。
- 与 `event`：civilization 是长期实体；event 是单次发生。
- 与 `work` / `publication`：civilization 不是文本、器物或出版物。

## 拟议类型层字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `existed_period` | `{from,to}` | 否 | 材料明确给出的文明存续期；器物/遗址年代不得挪用 |
| `core_place_refs` | ref[] → plc- | 否 | 材料明示的核心地理范围 |
| `polity_refs` | ref[] → pol- | 否 | 材料明示属于该文明的政权/城邦 |
| `summary` | text ≤300 | 否 | 唯一叙述出口 |
| `related_unit_refs` | ref[] | 否 | 跨类型关联 |
| `derived_from` | map | 否 | 按 §0 #11 |

- 无类型层必填字段；信封层仍为 `unit_id` / `label` / `provenance`。
- 单向边：`core_place_refs` → place，`polity_refs` → polity；不设反向字段。

## 解除阻断所需

1. 用户明确授权修改 `04-knowledge/types.yaml`（civilization 的 `fields` 由 `undefined` 改为 `defined`）。
2. 用户明确授权修改 `knowledge-unit-field-contract.md` 6.15，或由新的等价权威文件承载。
3. 记录 `agent_guard.py` 的 `PROTECTED_PATHS` 例外，并复跑 `check_apply`。
4. 之后才可把 9 个候选从 `blocked` 转入 `approved` / `applied`。

## 当前处置

- 9 个 civilization 候选保持 `blocked`，不建卡。
- 不修改 `types.yaml`、`00-naming-and-envelope.md`、`body-template.md`。
- 本文件是提案，不是生效契约。
