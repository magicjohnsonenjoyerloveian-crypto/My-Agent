# Knowledge Unit 字段与存储契约 v3.0（§0 v2）

本文件是 `04-knowledge/units/**/*.md` 的唯一字段与 frontmatter 存储权威。
命名与结构以 `01-domain/00-naming-and-envelope.md`（§0 v2 全文）为准；类型与前缀以 `04-knowledge/types.yaml` 为准。
默认 13 类 unit 为 `person`、`family`、`institution`、`place`、`polity`、`civilization`、`work`、`architecture`、`publication`、`archive`、`term`、`procedure`、`event`；structure node、claim 和 Cluster 不使用 unit 类型。
本版本按 §0 v2 的 12 项裁决改写；`body-template.md` 本批不改（待第 2 批之后）。

## 第 0 章 §0 命名与结构契约（引用）

本节以 `01-domain/00-naming-and-envelope.md` #1–#12 为准；本文件不重复 §0 条文。

## 一、三层结构与必填字段

本契约按 §0 v2 把 unit 分为三层：

| 层 | 字段 | 必填 |
|---|---|---|
| 信封层 | `unit_id` / `label` / `label_alt` / `provenance` | `unit_id`、`label`、`provenance` |
| 追踪层 | `evidence_status` / `confidence` / `consensus` / `last_verified` / `review_due` / `version` | 全可选 |
| 类型层 | 各类型专有字段 | 按类型定义；当前 `04-knowledge/types.yaml` 为 `envelope-only` 或 `undefined` |

- `unit_type` 由目录与 `04-knowledge/types.yaml` 推导，不写入正文。
- `status` 已废弃，不写入正文。
- `title` 已删除，不得出现。
- `type` 已删除，不得出现。
- `sources` 已由 `provenance` 取代。

## 二、信封层

### 2.1 unit_id

- 格式：`{prefix}-{seq:04d}`，例如 `fam-0001`。
- 前缀来自 `04-knowledge/types.yaml`；13 类全部纳入。
- 稳定标识，一经分配不改、不复用。
- 禁用 `arc-` / `bld-` / `ku-`。

### 2.2 label

- 全库唯一名称字段，替代 `title`、`name_en`、`name_zh`、`name_original`、`aliases`、`historical_names`。
- 必填，字符串；允许重名，不作唯一键。

### 2.3 label_alt

- 可选数组，每项 `{value, script, kind}`。
- `kind` 六项：`别名 / 异写 / 外文 / 旧称 / 副题 / 原名`。
- `script` 为语言标记字符串：`zh / en / la / zh-Hant / ja …`，未知写 `unknown`。
- 映射与去重见第四节。

### 2.4 provenance

- 必填数组，至少 1 条。
- 每项五键：`citation` / `locator` / `quote` / `paraphrase` / `evidence_ref`。
- `quote` 与 `paraphrase` 至少一项非 `null`；两者皆 `null` 的条目无效，删除。
- 旧 `sources` 字段映射见第三节。

## 三、provenance 结构与旧 sources 映射

```yaml
provenance:
  - citation: "Chicago 17th 可引用条目"
    locator: "章节 / 印刷页 / 行段 / 网页小节"
    quote: "原书摘录；无则 null"
    paraphrase: "句意摘要；无则 null"
    evidence_ref:
      doc_id: "YYYY-creator-keyword"
      source_file: "02-sources/YYYY-creator-keyword/original.md"
      source_span: "lines / page / section"
```

| 旧 `sources` 键 | 新 `provenance` 键 | 说明 |
|---|---|---|
| `citation` | `citation` | 不变 |
| `location` | `citation` + `locator` | 出处属性并入 `citation`，可定位部分拆入 `locator` |
| `original_quotes` | `quote` | 数组拆为多条 `provenance` 条目 |
| `sentence_summary` | `paraphrase` | 改名 |
| `evidence_ref` | `evidence_ref` | 不变 |

- 一条目 = 一处引用；多处引用即多条目。
- `quote` 与 `paraphrase` 至少一项非 `null`；两者皆 `null` 的条目无效。
- `provenance` 至少 1 条。
- `evidence_ref.doc_id` 必须对应真实来源目录。
- `evidence_ref.source_file` 只能写真实存在的仓库路径。
- 无法精确定位时使用 `source_file_status: needs_precise_source_file` 并记录原因。
- citation 格式见 `citation.md`；文件路径不是来源主标识。

## 四、label / label_alt 名称收口

| 旧字段 | 去向 | `script` | `kind` |
|---|---|---|---|
| `name_zh` | `label`（若 `label` 未定）；否则 → `label_alt` | `zh` | `别名` |
| `name_en` | `label_alt` | `en` | `外文` |
| `name_original` | `label_alt` | 原语种标记 | `原名` |
| `aliases[]` | `label_alt`（逐项展开） | 按值判定 | `别名` |
| `historical_names[]` | `label_alt`（逐项展开） | 按值判定 | `旧称` |

- 五个旧字段全部删除；不保留任何类型的名称例外。
- 去重：
  - 两字段值完全相同：只保留一条，`kind` 取优先级高者：`原名 > 外文 > 旧称 > 别名 > 异写 > 副题`。
  - 值不同但同源（繁简、异体）：两条都保留，`kind` 分别为 `原名` 与 `异写`。
  - `label` 与 `name_zh` 值不同：`label` 不动，`name_zh` → `label_alt[kind: 别名]`。
  - `aliases` 内含与 `label` 同值项：丢弃该项，不写入 `label_alt`。
  - 字段为空数组或空字符串：不产生 `label_alt` 项（按 #10：未处理则省略，已核无则 `[]`）。

类型边界见 `01-domain/taxonomy-registry.md` 与 `taxonomy.md`；本文件不复制第二套类型边界。

## 五、追踪层

追踪层字段全部可选：

| 字段 | 枚举 / 类型 | 说明 |
|---|---|---|
| `evidence_status` | `原始 / 转录 / 二次 / 存疑 / 推测` | 该 unit 的证据层级；`推测` = 无直接证据，由模型推断或逻辑推演 |
| `confidence` | `高 / 中 / 低` | 本库对该条目的确信度；三档，不用 0–1 |
| `consensus` | `定论 / 主流 / 分歧 / 孤证` | 学界共识状态 |
| `last_verified` | date | |
| `review_due` | date | |
| `version` | int | |

`confidence` 与 `consensus` 是两个独立维度，可同时存在「高确信 + 学界分歧」。

## 六、类型层与 types.yaml

- 类型专有字段当前未落定；`04-knowledge/types.yaml` 的 `fields` 值为 `envelope-only`（civilization 为 `undefined`）。
- civilization 定稿前只允许信封字段（`unit_id` / `label` / `label_alt` / `provenance`）；不得写追踪层或类型层字段，不得使用 TODO 占位字段名，不得从其他类型反推字段。
- 不得在类型字段落定前自行增补任何类型专有字段。
- `unit_type` 由目录与 `types.yaml` 推导，不写入正文。
- 类型边界见 `01-domain/taxonomy-registry.md` 与 `taxonomy.md`。
- `fields: defined` 只在类型字段真正落定后使用；当前不得写成 `defined`。

## 七、引用字段与容器命名

判定标准：

- 只装 id → 必须 `_ref` / `_refs` 结尾。
- 装带属性对象 → 复数容器名；容器内叶子带 `_ref`。

| 现有 | 改为 |
|---|---|
| `associated_persons` | `associated_person_refs` |
| `associated_works` | `associated_work_refs` |
| `representative_works` | `representative_work_refs` |
| `key_publications` | `key_publication_refs` |
| `members`（仅 id 列表处） | `member_refs` |
| `participants` | `participant_refs` |
| `related_ku` | `related_unit_refs` |

容器改名：

| 现有 | 改为 | 理由 |
|---|---|---|
| `marriages[]` | `alliances[]` | 含盟约、过继、入赘；`union_kind` 区分婚姻与盟约 |
| `transcriptions_and_citations[]` | `records[]` | 即「刊录」组 |
| `related_research[]` | 不设容器，改 `related_unit_refs` | 外部研究引用，指向 publication / work |

- `ku` 缩写全库废弃，统一 `unit`。
- 唯一例外：`family.members` 是容器，每项含 `person_ref / role / generation / lineage_status / period / evidence`，不改名。
- `records` 不扩大到保管物；保管物走 `holdings[]`。
- 所有 `_ref` 必须可解析到本库内 unit；解析不到时显式写 `unresolved:<原文>`，禁止把原文直接当 id 写入。

## 八、时间字段

- 值一律 `{from, to}` 区间对象，禁止扁平单值。
- `_at`：时刻（生、卒、始建、刊刻、发送）；`from = to`；精度不足则 `from ≠ to`。
- `_period` / `period`：时段（任职、活跃、存续、在族）。

| 现有 | 改为 |
|---|---|
| `birth_death` | 拆为 `birth_at` / `death_at` |
| `creation_time` | `created_at` |
| `sending_time` | `sent_at` |
| `active_period` | `active_period`，值为 `{from, to}` |
| `date_range` | 按语义归入 `_at` 或 `_period` |
| `period` | 保留，值 `{from, to}` |

- `from` 与 `to` 同时为 `null` 的区间对象无意义，整体置 `null`。
- 不把「约」「前后」「左右」写入值；精度说明放 `_note`。

## 九、叙述字段

每类型至多一个主叙述出口：

| 类型 | 字段 | 上限（字） |
|---|---|---|
| `term` | `definition` | 300 |
| `publication` | `abstract` | 500 |
| `work / person / event / institution / polity / family / place / architecture / archive` | `summary` | 300 |
| `civilization` | 未定义 | — |

白名单之外全部不进字段：

| 原字段 | 去向 |
|---|---|
| `academic_significance` / `impact` / `significance` | 属评价，由 publication 承载 |
| `historical_context` | 由 `related_unit_refs` + event 承载 |
| `core_arguments` | 并入 `publication.abstract` |
| `process` / `result` / `cause` | event 的结构化字段：`cause_refs` / `outcome_refs` |
| `content_summary` | 并入 `summary` |

迁移约束：删除叙述字段时，其原文依据必须在 `provenance.quote` 中已有对应条目；若无，则直接丢弃，并在迁移清单中标注「无出处叙述，已删」，不得倒推出处。

## 十、null / [] 三态

| 写法 | 含义 |
|---|---|
| 字段省略 | 尚未处理 |
| `null` | 已核，材料未载 |
| `[]` | 已核，材料明示无 |

- 逐字段遵守；不要求写满所有字段。
- 不适用即省略；不以 `null` 占位。
- 批量改写时不自动补 `null`。

## 十一、derived_from

- `derived_from` 是对象（map），不是数组。
- 键必须是本 unit 实际存在的字段；引用不存在的字段视为错误。
- `source_type` 必须是 `04-knowledge/types.yaml` 中登记的类型名，不得写自由文本。

## 十二、文件与正文边界

1. 每个 unit 只有一组起止 `---` frontmatter，文件编码为 UTF-8。
2. 正文从 `## 描述`、`## 定义` 或 `body-template.md` 允许的类型章节开始，不残留第二段 YAML。
3. `body-template.md` 本批不改，待第 2 批之后；当前正文模板与 §0 v2 的字段差异按已知遗留处理，不得据此回填实例。
4. 正文与 frontmatter 的追踪状态不得冲突；`## 相关知识元` 不能覆盖 relation index 的权威口径。
5. 字段、来源路径和 relation 涉及不同语义，不使用通用 normalize writer 猜测；正式修订先形成 exact change-set，再跑最近邻门禁。

## 十三、状态诚实

- 无人工工作流下，新建 unit 不得直接写为 `定论` 或 `原始`。
- 证据不足时保留 `null` 或省略字段，不得伪造确定状态。
- 单一来源、标识符或脚本分数不得自动晋级。

## 十四、验收

- 必需字段：`unit_id`、`label`、`provenance`。
- `evidence_status` 枚举为 `原始 / 转录 / 二次 / 存疑 / 推测`；`推测` 表示无直接证据、由模型推断或逻辑推演。
- `title`、`type`、`status`、`sources`、`name_en`、`name_zh`、`name_original`、`aliases`、`historical_names` 不得出现。
- `unit_id` 前缀来自 `04-knowledge/types.yaml`；禁用 `arc-` / `bld-` / `ku-`。
- `provenance` 至少 1 条；`quote` / `paraphrase` 至少一项非 `null`。
- `label_alt` 的 `kind` 六项枚举；`script` 为语言标记或 `unknown`。
- 时间字段为 `{from, to}`。
- 叙述字段只允许白名单出口。
- `null` / `[]` / 省略三态不得混用。
- `derived_from` 为 map，键存在，`source_type` 在 `types.yaml` 中。
- `body-template.md` 本批不改；其字段差异作为已知遗留记录。
- 机械校验通过不等于语义验收；`audit_repo` 等脚本待第 3 步落地。
