# §0 v2 字段迁移清单（第 4 步）

日期：2026-12-01
范围：字段契约层。当前库**无 unit 实例**，因此“值是否变动”一律为 `N/A（无实例）`；本清单记录旧键 → 新键 → 处理方式 → 丢弃 / 移出原因。
迁移顺序按 §0 v2 六步第 4 步：4.1 → 4.9。

---

## 4.1 删除 type / status

| 旧键 | 新键 | 值变动 | 处理 |
|---|---|---|---|
| `type` | — | N/A | 删除；`unit_type` 由目录与 `04-knowledge/types.yaml` 推导，不写入正文 |
| `status` | — | N/A | 删除；§0 v2 明确废弃该词，目录推不出证据状态 |

## 4.2 状态字段移入追踪层

| 旧键 | 新键 | 值变动 | 处理 |
|---|---|---|---|
| `evidence_status` | `evidence_status` | 枚举改为 `原始 / 转录 / 二次 / 存疑` | 保留，移入追踪层 |
| `confidence` | `confidence` | 枚举改为 `高 / 中 / 低` | 保留，移入追踪层；不用 0–1 |
| `consensus` | `consensus` | 枚举改为 `定论 / 主流 / 分歧 / 孤证` | 保留，移入追踪层 |
| `last_verified` | `last_verified` | 类型 date | 保留，移入追踪层 |
| `review_due` | `review_due` | 类型 date | 保留，移入追踪层 |
| `version` | `version` | 类型 int | 保留，移入追踪层 |
| `source_count` | — | N/A | 移出契约（§0 v2 未列入追踪层） |
| `verification_level` | — | N/A | 移出契约（§0 v2 未列入追踪层）；verify 工作流待第 3 步 |
| `verification_methods` | — | N/A | 移出契约（§0 v2 未列入追踪层） |
| `created` | — | N/A | 移出契约（§0 v2 未列；不得擅自指定新承载） |
| `updated` | — | N/A | 移出契约（§0 v2 未列；不得擅自指定新承载） |

## 4.3 sources → provenance

| 旧键 | 新键 | 值变动 | 处理 |
|---|---|---|---|
| `sources` | `provenance` | N/A（无实例） | 结构重写为五键对象数组 |
| `sources[].citation` | `provenance[].citation` | 不变 | 保留 |
| `sources[].location` | `provenance[].citation` + `provenance[].locator` | 拆分 | 出处属性并入 `citation`，可定位部分拆入 `locator` |
| `sources[].original_quotes[]` | `provenance[].quote` | 数组拆为多条 | 每条 `original_quotes` 成为独立 `provenance` 条目 |
| `sources[].sentence_summary` | `provenance[].paraphrase` | 改名 | 保留 |
| `sources[].evidence_ref` | `provenance[].evidence_ref` | 不变 | 保留 |
| `sources[].url` | — | N/A | 移出契约（§0 v2 五键未列）；如需要，按 #5 单列提议，不得直接写入 |

约束：`quote` 与 `paraphrase` 至少一项非 `null`；两者皆 `null` 的条目删除；`provenance` 至少 1 条。

## 4.4 五类名称字段 → label / label_alt

| 旧键 | 新键 | 值变动 | 处理 |
|---|---|---|---|
| `title` | `label` | N/A（无实例） | 删除旧键，主名进 `label` |
| `name_zh` | `label`（若 `label` 未定）；否则 `label_alt` | N/A | `script: zh`，`kind: 别名` |
| `name_en` | `label_alt` | N/A | `script: en`，`kind: 外文` |
| `name_original` | `label_alt` | N/A | `script: 原语种标记`，`kind: 原名` |
| `aliases[]` | `label_alt`（逐项） | N/A | `script: 按值判定`，`kind: 别名` |
| `historical_names[]` | `label_alt`（逐项） | N/A | `script: 按值判定`，`kind: 旧称` |
| `language_original` | — | N/A | 移出契约；`label_alt.script` 承载语言标记 |
| `script_original` | — | N/A | 移出契约；`label_alt.script` 承载 |
| `name_latinized` | — | N/A | 移出契约；如确有非主名，按 #5 单列提议 |
| `name_ascii` | — | N/A | 移出契约；如确有非主名，按 #5 单列提议 |
| `translation_status` | — | N/A | 移出契约；§0 v2 未列 |
| `translation_note` | — | N/A | 移出契约；§0 v2 未列 |

去重规则见 `knowledge-unit-field-contract.md` 第四节；迁移清单逐 unit 落地时须标出被去重丢弃的项。

## 4.5 引用字段加 _refs

| 旧键 | 新键 | 值变动 | 处理 |
|---|---|---|---|
| `associated_persons` | `associated_person_refs` | N/A | 改名 |
| `associated_works` | `associated_work_refs` | N/A | 改名 |
| `representative_works` | `representative_work_refs` | N/A | 改名 |
| `key_publications` | `key_publication_refs` | N/A | 改名 |
| `members`（仅 id 列表处） | `member_refs` | N/A | 改名；`family.members` 容器例外 |
| `participants` | `participant_refs` | N/A | 改名 |
| `related_ku` | `related_unit_refs` | N/A | 改名；`ku` 缩写全库废弃 |

## 4.6 容器改名

| 旧键 | 新键 | 值变动 | 处理 |
|---|---|---|---|
| `marriages[]` | `alliances[]` | N/A | 改名；`union_kind` 区分婚姻与盟约 |
| `transcriptions_and_citations[]` | `records[]` | N/A | 改名；即「刊录」组 |
| `related_research[]` | `related_unit_refs` | N/A | 不设容器，改引用字段 |
| `holdings[]` | `holdings[]` | N/A | 保管物容器，保留；不与 `records` 混用 |
| `family.members` | `family.members` | N/A | 容器例外，不改名 |

## 4.7 时间字段区间化

| 旧键 | 新键 | 值变动 | 处理 |
|---|---|---|---|
| `birth_death` | `birth_at` / `death_at` | N/A | 拆分；各为 `{from, to}` |
| `creation_time` | `created_at` | N/A | 改名；`{from, to}` |
| `sending_time` | `sent_at` | N/A | 改名；`{from, to}` |
| `active_period` | `active_period` | N/A | 值改为 `{from, to}` |
| `date_range` | 按语义归入 `_at` 或 `_period` | N/A | 拆分 / 改名 |
| `period` | `period` | N/A | 值改为 `{from, to}` |

约束：`from` 与 `to` 同时为 `null` 的区间对象整体置 `null`；不把「约」「前后」「左右」写入值。

## 4.8 叙述字段

| 旧键 | 新键 / 去向 | 值变动 | 处理 |
|---|---|---|---|
| `academic_significance` | 评价，由 publication 承载 | N/A | 移出对象正文 |
| `impact` | 评价，由 publication 承载 | N/A | 移出对象正文 |
| `significance` | 评价，由 publication 承载 | N/A | 移出对象正文 |
| `historical_context` | `related_unit_refs` + event | N/A | 移出对象正文 |
| `core_arguments` | `publication.abstract` | N/A | 并入 |
| `process` | event `cause_refs` / `outcome_refs` | N/A | 改为结构化引用 |
| `result` | event `outcome_refs` | N/A | 改为结构化引用 |
| `cause` | event `cause_refs` | N/A | 改为结构化引用 |
| `content_summary` | `summary` | N/A | 并入 |

白名单：`term.definition`（300 字）、`publication.abstract`（500 字）、其余类型 `summary`（300 字）；`civilization` 未定义。

迁移约束：实例迁移时，被删叙述的原文依据必须已在 `provenance.quote` 中有对应条目；若无，则标注「无出处叙述，已删」，不得倒推出处。当前库无实例，故无实际删除项。

## 4.9 derived_from 改 map

| 旧状态 | 新状态 | 值变动 | 处理 |
|---|---|---|---|
| 无 `derived_from` | `derived_from` map | N/A | 新增；键必须是本 unit 实际字段 |
| 自由文本来源 | `source_type` 取 `types.yaml` 类型名 | N/A | 不得写自由文本 |

## 5. 移出契约、待后续类型字段批次的字段

以下旧字段未进入 §0 v2 的信封层或追踪层，也不在当前 `types.yaml` 的 `envelope-only` 范围；按 0.1 #1 不得保留，按 0.1 #5 如需恢复须单列提议：

`sub_type`、`tags`、`disambiguation`、`doc_id`（顶层）、`authority_sources`、`primary_domain`、`secondary_domains`、`primary_dimension`、`secondary_dimensions`、`primary_theme`、`secondary_themes`、`role_in_theme`、`topic_memberships`、`hierarchy_scope_note`、`relations`、`weak_associations`、`related`、`conflicts`。

> `related_unit_refs` 是 §0 v2 第 6/7/9 节列出的字段，可用于关系引用；不得把未列出的 `relations` 等旧键直接恢复。

## 6. 实例层说明

- 当前 `04-knowledge/units/` 下 13 个类型目录均只有 `.gitkeep`，无任何 unit 实例。
- 因此本清单的“值是否变动”均为 `N/A（无实例）`；不存在批量值改写、丢弃或补 `null`。
- 实例统一由第三步提供；本清单不构成实例许可。
