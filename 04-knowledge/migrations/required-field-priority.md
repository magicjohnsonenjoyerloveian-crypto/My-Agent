# 必填字段优先级表（已定）

日期：2026-12-03

## 口径

- **卡片级必填**：省略 = **缺失** → FAIL。
- **容器条目字段**：仅当条目存在时检查；省略 = **缺失** → FAIL。
- **可选容器整体省略**：**未处理** → 跳过，不检查其条目字段。
- `provenance.quote` / `provenance.paraphrase`：至少一项；两者皆省 = **缺失**。
- `version` / `evidence_status`：本轮裁决为必填，省略 = **缺失**。
- `confidence` / `consensus` / `last_verified` / `review_due`：可选，不进入本表。
- `provenance.locator` / `provenance.evidence_ref`：可选，不进入本表。
- `civilization`：类型层未定义，仅信封层，不适用。

## 卡片级

| 字段 | 省略时 | 说明 |
|---|---|---|
| `unit_id` | 缺失 | 身份字段 |
| `label` | 缺失 | 身份字段 |
| `provenance` | 缺失 | 至少 1 条 |
| `provenance.citation` | 缺失 | Q1 要求非空 |
| `provenance.quote` / `provenance.paraphrase` | 缺失（两者皆省） | 至少一项 |
| `version` | 缺失 | 追踪层必填 |
| `evidence_status` | 缺失 | 追踪层必填 |

## family

顶层无必填类型字段。以下容器整体均可省略 = 未处理。

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `family.members[]`（容器） | 未处理 | 容器省略时跳过 |
| `family.members[].person_ref` | 缺失 | 条目存在 |
| `family.members[].role` | 缺失 | 条目存在 |
| `family.members[].lineage_status` | 缺失 | 条目存在 |
| `family.members[].evidence_ref` | 缺失 | 条目存在 |
| `family.alliances[]`（容器） | 未处理 | 容器省略时跳过 |
| `family.alliances[].counterpart_ref` | 缺失 | 条目存在 |
| `family.alliances[].union_kind` | 缺失 | 条目存在 |
| `family.alliances[].person_refs` | 缺失 | 条目存在；至少 1 项 |
| `family.alliances[].direction` | 缺失 | 条目存在 |
| `family.alliances[].evidence_ref` | 缺失 | 条目存在 |
| `family.custody[]`（容器） | 未处理 | 容器省略时跳过 |
| `family.custody[].object_ref` | 缺失 | 条目存在 |
| `family.custody[].object_kind` | 缺失 | 条目存在 |
| `family.custody[].custody_kind` | 缺失 | 条目存在 |
| `family.custody[].holder_ref` | 缺失 | 条目存在 |
| `family.custody[].evidence_ref` | 缺失 | 条目存在 |
| `family.records[]`（容器） | 未处理 | 容器省略时跳过 |
| `family.records[].entry_ref` | 缺失 | 条目存在；目标 `arv-` |
| `family.records[].medium` | 缺失 | 条目存在 |
| `family.records[].evidence_ref` | 缺失 | 条目存在 |

## archive

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `archive.custodian_ref` | 缺失 | 顶层必填 |
| `archive.custody_kind` | 缺失 | 顶层必填 |
| `archive.holdings[]`（容器） | 未处理 | 容器省略时跳过 |
| `archive.holdings[].item_ref` | 缺失 | 条目存在 |
| `archive.holdings[].item_kind` | 缺失 | 条目存在 |
| `archive.holdings[].condition` | 缺失 | 条目存在 |
| `archive.entries[]`（容器） | 未处理 | 容器省略时跳过 |
| `archive.entries[].entry_title` | 缺失 | 条目存在 |
| `archive.entries[].medium` | 缺失 | 条目存在 |
| `archive.entries[].evidence_ref` | 缺失 | 条目存在 |

`archive.entries[].entry_ref` 可选，不进入本表。

## polity

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `polity.authority_bearer_refs` | 缺失 | 顶层必填；至少 1 项 |
| `polity.legitimation` | 缺失 | 顶层必填 |
| `polity.procedure[]`（容器） | 未处理 | 容器省略时跳过 |
| `polity.procedure[].kind` | 缺失 | 条目存在 |
| `polity.procedure[].actor_refs` | 缺失 | 条目存在；至少 1 项 |
| `polity.procedure[].note` | 缺失 | 条目存在 |
| `polity.procedure[].evidence_ref` | 缺失 | 条目存在 |

## architecture

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `architecture.site_ref` | 缺失 | 顶层必填 |
| `architecture.function_primary` | 缺失 | 顶层必填 |
| `architecture.condition` | 缺失 | 顶层必填 |
| `architecture.construction_phases[]`（容器） | 缺失 | 至少 1 项；整体不可省 |
| `architecture.construction_phases[].period` | 缺失 | 条目存在 |
| `architecture.construction_phases[].change_kind` | 缺失 | 条目存在 |
| `architecture.construction_phases[].evidence_ref` | 缺失 | 条目存在 |
| `architecture.function_history[]`（容器） | 未处理 | 容器省略时跳过 |
| `architecture.function_history[].period` | 缺失 | 条目存在 |
| `architecture.function_history[].function` | 缺失 | 条目存在 |
| `architecture.function_history[].evidence_ref` | 缺失 | 条目存在 |

## person

顶层无必填类型字段。

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `person.affiliations[]`（容器） | 未处理 | 容器省略时跳过 |
| `person.affiliations[].org_ref` | 缺失 | 条目存在 |
| `person.affiliations[].role` | 缺失 | 条目存在 |
| `person.affiliations[].evidence_ref` | 缺失 | 条目存在 |

## institution

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `institution.institution_kind` | 缺失 | 顶层必填 |
| `institution.offices[]`（容器） | 未处理 | 容器省略时跳过 |
| `institution.offices[].office_name` | 缺失 | 条目存在 |
| `institution.offices[].evidence_ref` | 缺失 | 条目存在 |

## place / work / publication / term

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `place.place_kind` | 缺失 | 顶层必填 |
| `work.work_kind` | 缺失 | 顶层必填 |
| `publication.work_ref` | 缺失 | 顶层必填 |
| `publication.medium` | 缺失 | 顶层必填 |
| `term.definition` | 缺失 | 顶层必填 |
| `term.term_kind` | 缺失 | 顶层必填 |

## procedure

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `procedure.procedure_kind` | 缺失 | 顶层必填 |
| `procedure.steps[]`（容器） | 未处理 | 容器省略时跳过 |
| `procedure.steps[].seq` | 缺失 | 条目存在 |
| `procedure.steps[].action` | 缺失 | 条目存在 |
| `procedure.steps[].evidence_ref` | 缺失 | 条目存在 |

## event

| 字段 | 省略时 | 适用条件 |
|---|---|---|
| `event.event_kind` | 缺失 | 顶层必填 |
| `event.occurred_at` | 缺失 | 顶层必填 |
| `event.participants[]`（容器） | 未处理 | 容器省略时跳过 |
| `event.participants[].actor_ref` | 缺失 | 条目存在 |
| `event.participants[].role` | 缺失 | 条目存在 |
| `event.participants[].evidence_ref` | 缺失 | 条目存在 |

## civilization

| 字段 | 省略时 | 说明 |
|---|---|---|
| 类型层字段 | 不适用 | `fields: undefined`，仅信封层 |

## 规则项计数（不是 6 张卡的实际缺失数）

- **缺失（FAIL）**：69
- **未处理（跳过）**：12 个容器整体
- **不适用**：1（civilization）
- 合计：82 行必填 / 容器判定项。

> 本表已定。B12 关闭，断点由 13 改为 12。

## 6 张卡实际缺失

| 卡 | 本卡必填字段 | 省略的必填字段 | 省略判定 | 本卡 FAIL |
|---|---|---|---|---:|
| `per-0001` | `unit_id` / `label` / `provenance` / `provenance.citation` / `provenance.quote` 或 `paraphrase` / `version` / `evidence_status` | `version` / `evidence_status` | 缺失 | 2 |
| `plc-0001` | 同上 + `place.place_kind` | `version` / `evidence_status` | 缺失 | 2 |
| `plc-0002` | 同上 + `place.place_kind` | `version` / `evidence_status` | 缺失 | 2 |
| `trm-0001` | 同上 + `term.definition` / `term.term_kind` | `version` / `evidence_status` | 缺失 | 2 |
| `evt-0001` | 同上 + `event.event_kind` / `event.occurred_at` / `participants[].actor_ref` / `participants[].role` / `participants[].evidence_ref` | `evidence_status`（1 可补）；`participants[0].evidence_ref` / `participants[1].evidence_ref`（2 可省，B1b 已裁） | 缺失 | 3 |
| `per-0002` | 同上（`version` 已有） | `evidence_status` | 缺失 | 1 |
| **合计** | — | — | — | **12** |

对照你的推算：`version` 缺 4（per-0001 / plc-0001 / plc-0002 / trm-0001）+ `evidence_status` 缺 6（全部 6 张）+ evt-0001 `participants[].evidence_ref` 缺 2 = **12**，一致。

### 缺失拆分：10 可补 + 2 可省

- **可补 10**：`version` ×4 + `evidence_status` ×6。
- **可省 2**：`evt-0001` 的 `participants[0].evidence_ref` / `participants[1].evidence_ref`。
  - B1b 已裁：`participants[].evidence_ref` 改为可选；需要证据时改用 `{doc_id, locator}`。
  - 字段清单未更新，本轮校验仍报 FAIL，并标注「B1b 已裁 · 待字段清单更新后消失」。
  - 真实返工量：12 → 10。

本表没有「跳过」项：6 张卡里的可选容器（如 affiliations、holdings 等）均未出现；evt 的 participants 容器已存在，所以其 `evidence_ref` 缺失按 FAIL 计。

> 脚本落地轮再改校验脚本。本轮不改脚本、不改卡内容。
