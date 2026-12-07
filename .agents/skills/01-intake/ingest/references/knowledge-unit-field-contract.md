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

## 一之二、通用正式关系字段 `relations`（changeset RD，2026-12-06）

`relations` 是**可选通用顶层字段**，不属 13 类的信封层、追踪层或类型层，
因此不进入任何 `### 6.x` 类型段，也不改变类型必填字段。它是正式关系断言的
**权威输入**；`04-knowledge/quality/relation-index.yml` 只是由它生成的可重建 R2 投影，
不得反过来充当关系事实源。

- 字段结构与最低要求以 `.agents/skills/01-intake/ingest/references/relation-types.md`
  「二、字段」为准；受控 `relation_type` 与 inverse 映射唯一事实源是 `relation-types.yml`。
- 允许键：`relation_type` / `inverse_relation_type` / `target` / `target_type` /
  `note` / `evidence_ref` / `claim_id` / `confidence` / `relation_source` / `review_status`。
- 语义、方向、强度、inverse 与端点由 Agent 裁决；脚本只校验受控值、端点存在与字段边界，
  不得从 `related`、共现、共享标签或 Cluster 自动生成正式关系。
- 写入流程与禁止项见 `.agents/skills/05-quality/lint/references/relation-governance.md`
  「类型化写回」：approved exact apply plan → dry-run diff → 受控执行器 → index rebuild。
  `validate_body_template.py` 已把 `relations` 列入顶层白名单并校验条目字段边界。

## 二、信封层

### 2.1 unit_id

- 格式：`{prefix}-{seq:04d}`，例如 `fam-0001`。
- 前缀来自 `04-knowledge/types.yaml`；13 类全部纳入。
- 稳定标识，一经分配不改、不复用。
- 禁用 `arc-` / `bld-` / `ku-`。

### 2.2 label

- 全库唯一名称字段，替代 `title`、`name_en`、`name_zh`、`name_original`、`aliases`、`historical_names`。
- 必填，字符串；允许重名，不作唯一键。
- term 类型例外：`label` 允许为规范化术语，不要求逐字出现在 `provenance[].quote` 中（依据 changeset AI，2026-12-05）。其余 12 类仍要求 `label` 为所选 quote 的逐字子串。`quote` 本身必须逐字来自源文，此项不放宽。
- 源文无专名例外：当源文只以通称指称该对象、全库无其专名时，`label` 允许取编者概括名，但必须在 `provenance[]` 中标 `label_basis: 编者概括`，且 `summary`（term 为 `definition`）正文须写明「源文未给专名」（依据 changeset AJ，2026-12-05）。未标注、或标注了但正文未注明的，仍按非逐字判 FAIL。此项同样不放宽 `quote` 的逐字要求。

### 2.3 label_alt

- 可选数组，每项 `{value, script, kind}`。
- `kind` 六项：`别名 / 异写 / 外文 / 旧称 / 副题 / 原名`。
- `script` 为语言标记字符串：`zh / en / la / zh-Hant / ja …`，未知写 `unknown`。
- 映射与去重见第四节。

### 2.4 provenance

- 必填数组，至少 1 条。
- 每项五键：`citation` / `locator` / `quote` / `paraphrase` / `evidence_ref`；另有可选第六键 `label_basis`，仅取 `编者概括`（见 §2.2，依据 changeset AJ）。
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

- 除 `civilization` 为 `undefined` 外，其余 12 类均已 `defined`。
- civilization 定稿前只允许信封字段（`unit_id` / `label` / `label_alt` / `provenance`）；不得写追踪层或类型层字段，不得使用 TODO 占位字段名，不得从其他类型反推字段。
- 不得在类型字段落定前自行增补任何类型专有字段（civilization 仍为 `undefined`，不得为其增补字段）。
- `unit_type` 由目录与 `types.yaml` 推导，不写入正文。
- 类型边界见 `01-domain/taxonomy-registry.md` 与 `taxonomy.md`。
- `fields: defined` 当前用于除 `civilization` 外的 12 类；`civilization` 为 `undefined`，不得写成 `defined`。

### 6.1 family（家族）

类型层顶层：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `related_unit_refs` | ref[] | 否 | 跨类型关联，任意类型均可，不得用于替代 members / alliances 等专用关系 |
| `summary` | text (≤300) | 否 | 本类型唯一叙述出口 |
| `derived_from` | map | 否 | 仅当字段值取自 place(building) / institution 时登记（#11） |

约束：`related_unit_refs` 只承载无法归入本类型专用关系字段的关联。人物关系必须走 `members[].person_ref`，联姻必须走 `alliances[]`，不得图省事一律塞 `related_unit_refs`。

#### `members[]` — 成员

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `person_ref` | ref | 是 | 指向 person unit |
| `role` | enum | 是 | 主支 / 旁支 / 配偶 / 附籍 / 仆从 / 客 |
| `generation` | int \| null | 否 | 相对始祖代数；不明 `null`，不填 0 |
| `lineage_status` | enum | 是 | 在籍 / 出籍 / 绝嗣 |
| `period` | `{from, to}` | 否 | 在族时段（#8 时段型） |
| `evidence_ref` | ref | 是 | 该条成员关系的直接依据 |
| `note` | text (≤120) | 否 | |

#### `alliances[]` — 联姻

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `counterpart_ref` | ref | 是 | 对方家族 unit |
| `union_kind` | enum | 是 | 初婚 / 再婚 / 纳妾 / 入赘 / 盟约 |
| `person_refs` | ref[] | 是 | 涉及人物，至少 1 项 |
| `direction` | enum | 是 | 嫁出 / 娶入 / 对等 |
| `period` | `{from, to}` | 否 | |
| `terms_note` | text \| null | 否 | 聘财、附加约定；无则 `null` |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | |

#### `custody[]` — 保管

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `object_ref` | ref | 是 | 被保管物 unit；目标限 `arv-` / `wrk-`，实物无 unit 写 `unresolved:<原文>` |
| `object_kind` | enum | 是 | 谱牒 / 契书 / 器物 / 田产 / 牌位 / 其他 |
| `custody_kind` | enum | 是 | 自管 / 代管 / 寄管 / 失管 |
| `holder_ref` | ref | 是 | 实际保管方，可跨家族 / 机构 |
| `place_ref` | ref \| null | 否 | 存置地点 → place unit |
| `period` | `{from, to}` | 否 | |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | |

派生登记要求：`place_ref` 若取自 place(building) 材料，须在 `derived_from` 登记：

```yaml
derived_from:
  custody.place_ref:
    source_type: place
    source_field: <原字段名>
```

字段级映射，对该字段在所有容器条目中生效；若某一条目的来源位置不同，不得为该条目单开第二条映射，而应在该条目 `note` 中说明差异。

#### `records[]` — 刊录

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `entry_ref` | ref | 是 | 指向 archive unit（前缀 `arv-`） |
| `medium` | enum | 是 | 谱 / 志 / 碑 / 契 / 册 / 其他 |
| `issued_at` | `{from, to}` | 否 | 刊录时刻（#8 时刻型） |
| `issuer_ref` | ref \| null | 否 | 刊录主体 |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | 取代原 `abstract` |

连接方向（强制）：`family.records[].entry_ref` 单向指向 archive。archive 侧不设 `family_refs` 反查字段；反查由索引生成，禁止双写。

### 6.2 archive（文献与档案）

archive 是实体档案单位，不是家族。只按 PNP「保管 / 刊录」两组建，不设第三组。

类型层顶层：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `custodian_ref` | ref | 是 | 保管方（人 / 机构 / 家族） |
| `custody_kind` | enum | 是 | 自管 / 代管 / 寄管 / 失管 |
| `summary` | text (≤300) | 否 | 本类型唯一叙述出口（原 `scope` 并入此处） |
| `related_unit_refs` | ref[] | 否 | 外部研究引用 → publication / work（原 `related_research`，按 #7 不设容器） |
| `derived_from` | map | 否 | 按 #11 |

#### `holdings[]` — 保管

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `item_ref` | ref | 是 | 条目 unit；目标限 `arv-` / `wrk-`，实物无 unit 写 `unresolved:<原文>` |
| `item_kind` | enum | 是 | 卷 / 册 / 单件 / 拓片 / 抄本 |
| `period` | `{from, to}` | 否 | 该批材料年代跨度 |
| `condition` | enum | 是 | 完整 / 残缺 / 佚存目录 |
| `note` | text (≤120) | 否 | |

#### `entries[]` — 刊录

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `entry_ref` | ref | 否 | 著录条目；有对应 unit 时填，目标 `wrk-` / `arv-`；未建 unit 时省略，不得写 `unresolved:` 或空字符串 |
| `entry_title` | text | 是 | 原 `title`，按 #3 改名 |
| `medium` | enum | 是 | 同 `family.records.medium` |
| `issued_at` | `{from, to}` | 否 | |
| `issuer_ref` | ref \| null | 否 | |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | |

不设 `scope`。收录范围由 `holdings` + `entries` 实际内容推导；需声明边界时写 `summary`。

#### 类型级校验规则

| # | 规则 |
|---|---|
| F1 | `members[].person_ref` 必须可解析至 `per-` |
| F2 | `alliances[].person_refs` 至少 1 项，且每项可解析至 `per-` |
| F3 | `alliances[].counterpart_ref` 不得等于本 unit 的 `unit_id`（自婚） |
| F4 | `custody[].holder_ref` 必填，不得为 `null`（「不知道谁在管」应整条省略，不是留空引用） |
| F5 | `records[].entry_ref` 必须可解析至 `arv-` |
| F6 | `custody[].object_ref` 必须解析至 `arv-` / `wrk-`，或以 `unresolved:` 开头 |
| F7 | `holdings[].item_ref` 必须解析至 `arv-` / `wrk-`，或以 `unresolved:` 开头 |
| W1 | `related_unit_refs` 含 `per-` 且同一人物已在 `members` 内 → WARN |
| A1 | `entries[].entry_title` 必填，禁止用 `label` 填充（`label` 是 unit 名，条目名不是 unit 名） |
| A2 | `holdings[].item_ref` 与 `entries[].entry_ref` 是两类不同引用，不得互相顶替 |
| A3 | 全类型：容器内 `note` 与类型顶层 `summary` 不得重复同一内容（重复时保留 `summary`，容器 `note` 删） |
| D1 | `derived_from` 的键必须能解析到本 unit 的顶层字段，或容器内字段的点路径（`container.field`） |
| D2 | 键中出现 `[ ]` 或数字序号的，判 FAIL |
| D3 | `derived_from` 的键所指字段若本 unit 不存在，判 FAIL |
| G1 | 任何 `_ref` / `_refs` 解析失败，必须写 `unresolved:<原文>`，不得留空字符串。唯一例外：`work_ref`；`work_ref` 解析失败一律 FAIL。硬约束字段要增，必须在契约本处显式登记，不许默认延伸。 |

> D1–D3 适用于所有 unit，不限于 family / archive。

#### 骨架（仅字段名，无值）

```yaml
# family
unit_id: ""
label: ""
label_alt: []
provenance: []
# 追踪层（可选）
members: []
alliances: []
custody: []
records: []
related_unit_refs: []
summary: null
derived_from: {}

# archive
unit_id: ""
label: ""
label_alt: []
provenance: []
# 追踪层（可选）
custodian_ref: ""
custody_kind: ""
holdings: []
entries: []
related_unit_refs: []
summary: null
derived_from: {}
```

> 空串 / 空数组仅为占位示意，不得作为实际条目内容。

### 6.3 polity（政治实体）

类型层顶层：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `authority_bearer_refs` | ref[] | 是 | 持有统治权的主体。持不出即尚未达到可建 unit 的程度 |
| `legitimation` | enum | 是 | 世袭 / 受命 / 推举 / 征服 / 契约 / 混合 / 未载 |
| `succession_rule` | enum \| null | 否 | 父死子继 / 兄终弟及 / 选举 / 指定 / 无定制 |
| `jurisdiction_territory_refs` | ref[] | 否 | 辖域。材料未载则省略，不得填 `[]`（`[]` = 明示无辖域） |
| `jurisdiction_note` | text (≤120) | 否 | 辖域的人口 / 范围补充。仅陈述事实，不得评价 |
| `fiscal_basis` | enum[] | 否 | 田赋 / 户税 / 商税 / 贡纳 / 役 |
| `seat_ref` | ref \| null | 否 | 治所 → `ach-`（architecture） |
| `procedure_unit_refs` | ref[] | 否 | 已规范化的程序 unit → `prc-`；与内嵌 `procedure[]` 不得并存同一规则 |
| `related_unit_refs` | ref[] | 否 | 跨类型关联 |
| `summary` | text (≤300) | 否 | 本类型唯一叙述出口 |
| `derived_from` | map | 否 | 按 #11 + 补丁 1 |

**「未载」取值（AJ-2）**：`legitimation` 允许取「未载」，**仅当源文未言及权力正当性来源**；填「未载」时 `summary` 须写明，不得据此推定任何正当性类型。`authority_bearer_refs` 无统治主体线索时用 `unresolved: 源文未载`（P1 已允许）。依据 changeset AJ，2026-12-05。

已删除的字段及理由：

| 原字段 | 处置 | 理由 |
|---|---|---|
| `legitimation_note` | 删除 | 属叙述。#9 规定每类型只有一个叙述出口，`legitimation` 已由枚举定性，细节并入 `summary` |
| `jurisdiction`（对象） | 拆为 `jurisdiction_territory_refs` + `jurisdiction_note` | 见 3.1 平铺裁决 |

#### `procedure[]` — 议事 / 任免 / 审议规则

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `kind` | enum | 是 | 议事 / 任免 / 审议 / 征发 / 司法 |
| `actor_refs` | ref[] | 是 | 参与者，至少 1 项 |
| `note` | text (≤120) | 是 | 规则本身。原 `rule_note` 改名，统一为容器内 `note` |
| `evidence_ref` | ref | 是 | |

约束：`procedure[]` 只记录规则，不记录某一次具体议事的过程。具体事件属 event，用 `related_unit_refs` 关联。

#### procedure 容器与 procedure 类型的边界

- `polity.procedure[]`（内嵌）：材料直接给出、尚未规范化的规则要点；建库初期快速记录，不建 unit。
- `procedure` 类型（`prc-`）：需独立标识、被多个 unit 引用的规范程序；要跨政体复用，或被 event / institution 引用时。
- `polity.procedure_unit_refs`：指向已规范化的 `prc-` unit；上者建立后使用。
- 迁移规则（强制）：一旦某内嵌条目建立对应的 `prc-` unit，该内嵌条目必须删除，改由 `procedure_unit_refs` 指向。不得两侧并存同一规则。

#### polity 类型级校验

| # | 规则 |
|---|---|
| P1 | `authority_bearer_refs` 至少 1 项，且每项必须解析至 `per-` / `ins-` / `fam-` / `pol-`，或用 `unresolved:` |
| P2 | `jurisdiction_territory_refs` 与 `jurisdiction_note` 若同时省略，表示辖域未载，合法；若填 `[]`，必须同时给出 `jurisdiction_note` 说明「明示无辖域」的依据 |
| P3 | `seat_ref` 必须解析至 `ach-`，或用 `unresolved:` |
| P4 | `procedure[].actor_refs` 至少 1 项，且每项必须解析至 `per-` / `ins-` / `pol-`，或用 `unresolved:` |
| P5 | `procedure[]` 中不得出现单次事件的日期字段（如 `occurred_at`），出现即判 FAIL——事件应入 event |
| W2 | 同一 polity 的 `procedure[].note` 与 `procedure_unit_refs` 所指 unit 的 `summary` 高度重合（表述同一规则）→ FAIL，要求删除内嵌条目 |
| W3 | `procedure_unit_refs` 必须解析至 `prc-`，或用 `unresolved:` |

### 6.4 architecture（建筑）

类型层顶层：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `site_ref` | ref | 是 | 所在地点 → `plc-`。无地点即非建筑 |
| `footprint_area` | number \| null | 否 | 占地，单位平方米；缺失 `null`，不填 0 |
| `storey_count` | int \| null | 否 | 层数；缺失 `null`，不填 0 |
| `function_primary` | enum | 是 | 居住 / 祭祀 / 行政 / 仓储 / 防御 / 生产 / 交通 / 展示 / 商业 / 教育 / 医疗 / 其他 / 未载 |
| `condition` | enum | 是 | 存 / 残 / 毁 / 已改建 / 仅存基址 / 未载 |
| `related_unit_refs` | ref[] | 否 | 跨类型关联 |
| `summary` | text (≤300) | 否 | 本类型唯一叙述出口 |
| `derived_from` | map | 否 | 按 #11 + 补丁 1 |

已删除的字段及理由：

| 原字段 | 处置 | 理由 |
|---|---|---|
| `footprint`（对象） | 拆为 `footprint_area` + `storey_count`，朝向等形制信息放弃 | 朝向缺乏可靠枚举（坐北朝南 / 南北向 / 面南…），做成文本即变成第二个叙述出口，与 #9 冲突；形制细节并入 `summary` |
| `function_history` | 保留为容器（见下），不设顶层 | 功能变更本质是序列，必须有 `period` |

#### `construction_phases[]` — 营建分期

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `period` | `{from, to}` | 是 | 该期起讫（#8 时段型） |
| `change_kind` | enum | 是 | 始建 / 扩建 / 重修 / 改建 / 废毁 / 未载 |
| `sponsor_ref` | ref \| null | 否 | 营建主体 → `pol-` / `ins-` |
| `note` | text (≤120) | 否 | |
| `evidence_ref` | ref | 是 | |

约束：`construction_phases` 至少 1 项。营建分期是建筑的核心信息，缺失即该 unit 不成立。

**「未载」取值（AJ-1）**：`function_primary` / `condition` / `change_kind` 允许取「未载」，**仅当源文确无相应线索**；填「未载」时 `summary` 须写明源文未载该项，不得以「未载」代替可从源文判定的取值。`site_ref` 无地点线索时用 `unresolved: 源文未载`（R1 已允许）。`construction_phases[].evidence_ref` 无独立证据单元时用 `unresolved: 源文未载`。依据 changeset AJ，2026-12-05。

**「展示 / 商业 / 教育 / 医疗 / 其他」取值（AJ-2）**：原枚举未覆盖博览会时代以降的公共建筑类型，故扩充五个值。`展示` 用于博览会场馆、展览馆、展会临时建筑与展台、演出场馆；`商业` 用于百货商店、交易所、茶馆咖啡馆、营业性工作室、旅店；`教育` 用于学校、艺术学院、培训机构；`医疗` 用于疗养院、医院；`其他` 用于公园、园林、纪念碑等上列均不贴切的公共游憩/纪念物。**「其他」只表示类型不在枚举内，不得用来代替「未载」**——源文确无线索仍取「未载」并写明。依据 changeset AJ-2，2026-12-05。

**`site_ref` 库内缺卡的写法（AJ-2）**：源文载明所在地、但 `04-knowledge/places/` 无对应 `plc-` 卡时，写 `unresolved: 源文载「<地点原文>」，库内无 plc 卡`。不得因缺卡而改填「源文未载」。

#### `function_history[]` — 功能变更

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `period` | `{from, to}` | 是 | |
| `function` | enum | 是 | 同 `function_primary` 枚举 |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | |

约束：`function_history` 中不得出现与 `function_primary` 完全重复的首项；`function_primary` 即当前或最晚一次功能。

#### architecture 类型级校验

| # | 规则 |
|---|---|
| R1 | `site_ref` 必须解析至 `plc-`，或用 `unresolved:` |
| R2 | `construction_phases` 至少 1 项 |
| R3 | `construction_phases[].sponsor_ref` 必须解析至 `pol-` / `ins-`，或用 `unresolved:` |
| R4 | `construction_phases` 按 `period.from` 升序；存在无法排序项（`from` 为 `null`）时须置于末尾并不得多于 1 项 |
| R5 | `footprint_area` 与 `storey_count` 不得为 0（0 只用于「材料明载为零」，建筑学上无意义） |
| R6 | `function_history[].function` 不得与 `function_primary` 同值 |

#### 跨源边（第 3 批正式落定）

| 边 | 方向 | 语义 | 校验 |
|---|---|---|---|
| `polity.seat_ref` | polity → architecture | 该政体设于何处 | P3 |
| `architecture.construction_phases[].sponsor_ref` | architecture → polity / institution | 谁营建 | R3 |

两条边均单向，反查由索引生成，禁止双写。不得因存在 `seat_ref` 而自动补 `sponsor_ref`。

### 6.5 person（per-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `birth_at` | `{from, to}` | 否 | 时刻型（#8）。只知生年不知月日时 `from = to` |
| `death_at` | `{from, to}` | 否 | 同上 |
| `gender` | enum | 否 | `男` / `女`。不可判定则省略，不得写「不详」 |
| `origin_place_ref` | ref \| null | 否 | 籍贯 / 出身地 → `plc-` |
| `summary` | text (≤300) | 否 | |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

#### `affiliations[]` — 隶属 / 任职

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `org_ref` | ref | 是 | → `ins-` / `pol-` |
| `role` | enum | 是 | `任职` / `受学` / `隶属` / `寄居` |
| `period` | `{from, to}` | 否 | |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | |

#### person 类型级校验

| # | 规则 |
|---|---|
| N1 | `birth_at` 与 `death_at` 同时存在时，`birth_at.from` 不得晚于 `death_at.to` |
| N2 | `affiliations[].org_ref` 必须解析至 `ins-` / `pol-`，或用 `unresolved:` |
| N3 | `gender` 不得作为筛选默认条件出现在任何自动流程中（本库不做性别推断，缺失即缺失） |

### 6.6 institution（ins-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `institution_kind` | enum | 是 | `官署` / `书院` / `寺院` / `行会` / `军府` / `其他` |
| `founded_at` | `{from, to}` | 否 | |
| `dissolved_at` | `{from, to}` | 否 | |
| `seat_ref` | ref \| null | 否 | 驻地 → `plc-` |
| `parent_ref` | ref \| null | 否 | 上级机构 → `ins-`。自引用，单向 |
| `summary` | text (≤300) | 否 | |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

#### `offices[]` — 职官设置

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `office_name` | text | 是 | 职名。**不得用 `title`**（#3 该键全库退役） |
| `holder_refs` | ref[] | 否 | → `per-`。职名可先建、任职者后补 |
| `period` | `{from, to}` | 否 | 该职设置存续期 |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | |

#### institution 类型级校验

| # | 规则 |
|---|---|
| I1 | `parent_ref` 不得指向自身；链路不得成环 |
| I2 | `offices[].holder_refs` 中每项必须解析至 `per-`，或用 `unresolved:` |
| I3 | `founded_at` / `dissolved_at` 同时存在时先后不得颠倒 |

### 6.7 place（plc-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `place_kind` | enum | 是 | `城` / `镇` / `村` / `山川` / `道路` / `区域` / `其他` |
| `existed_period` | `{from,to}` | 否 | 该地点被使用或存在的时期；单点 `from = to` |
| `admin_parent_ref` | ref \| null | 否 | 上级行政区 → `plc-`。自引用，单向 |
| `coord_lat` | number \| null | 否 | 十进制度，WGS84 |
| `coord_lng` | number \| null | 否 | 同上 |
| `summary` | text (≤300) | 否 | |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

不设 `name_history` 容器：历史地名、别称、旧称一律走 `label_alt`（#3）。地名沿革若需时间维度，写 `summary`，不新开字段。

#### place 类型级校验

| # | 规则 |
|---|---|
| L1 | `coord_lat` 与 `coord_lng` 必须同时存在或同时省略，不得只填一项 |
| L2 | `coord_lat` ∈ [-90, 90]，`coord_lng` ∈ [-180, 180]，越界判 FAIL |
| L3 | `admin_parent_ref` 不得指向自身，链路不得成环 |
| L4 | 坐标不得由古籍里程反算后直接写入，须标 `unresolved:` 或省略——反算坐标是研究结论，不是材料记载 |

### 6.8 work（wrk-）与 publication（pub-）的边界

边界（FRBR 式，一句话）：

- `work` = 著作本身（抽象文本实体，《资治通鉴》）
- `publication` = 具体版本 / 刊本（某年某坊刻本、某影印本）

判断标准：**「这东西会不会有两个内容相同但版本不同的东西？」** 会 → 上层是 work，下层是 publication。

### 6.9 work（wrk-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `work_kind` | enum | 是 | `史书` / `文集` / `方志` / `谱牒` / `碑铭` / `图` / `其他` |
| `creator_refs` | ref[] | 否 | → `per-`。著者不明则省略，不写「佚名」 |
| `composed_at` | `{from, to}` | 否 | 成书时段 |
| `summary` | text (≤300) | 否 | |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

不设 `publication_refs`。work ← publication 单向，反查由索引生成（见 6.14 单向边清单）。

### 6.10 publication（pub-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `work_ref` | ref | 是 | 所属著作 → `wrk-` |
| `medium` | enum | 是 | `刻本` / `抄本` / `活字` / `石印` / `影印` / `数字` / `其他` |
| `issued_at` | `{from, to}` | 否 | 刊行时刻 |
| `publisher_ref` | ref \| null | 否 | → `ins-` / `per-` |
| `abstract` | text (≤500) | 否 | **本类型唯一叙述出口**（#9 白名单指定为 `abstract`，非 `summary`） |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

#### publication 类型级校验

| # | 规则 |
|---|---|
| K1 | `work_ref` 必须解析至 `wrk-`，不得用 `unresolved:` 绕过（版本必有著作归属） |
| K2 | `medium` 必填；不得以「未知」占位，未载则整条不成立。`其他` 仅用于源文未载具体刊印形态、但确有版本实体者，须在 `abstract` 中写明依据，不得作为缺省值 |
| B1 | `publisher_ref` 必须解析至 `ins-` / `per-`，或用 `unresolved:` |

建卡前提：`work_ref` 必须解析成功。缺对应 `wrk-` 时不建卡，候选账本 `state: pending`，`reason` 写明缺哪张 `wrk-`（对象名 + 需要什么材料）。`work_ref: unresolved:<原文>` 一律 FAIL，不放行。

**work_ref 入口与书目条目的类型裁决**

- 候选若只给出书名 / 篇名 / 刊名（著作本身），按 §6.8 裁决为 `work`（`wrk-`），不建 `publication`；此类卡不含 `work_ref` / `medium`。
- 候选若明确为某著作的具体版本 / 刊本（如某年某出版社印本），须先确保对应 `wrk-` 卡存在，再建 `pub-` 卡，`work_ref` 指向该 `wrk-`；不得用 `unresolved:` 或空引用绕过。
- `publication.work_ref` 的解析目标只能是本库内真实存在的 `wrk-` unit；缺目标时该候选保持 `pending`，`reason` 写明缺哪张 `wrk-`。
- 本条不放松 K1 / G1：G1 的「`work_ref` 解析失败一律 FAIL」与 K1 的「不得用 `unresolved:` 绕过」继续有效。
- 类型裁决由 Agent 依 `apply-gates.md` §一.6 完成；机械覆盖检查不替代该判断。守卫 `check_apply` 的 `effective_type = unit_type or payload_type` 允许 Agent 以 `--unit-type` 显式声明重裁决后的类型。

### 6.11 term（trm-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `definition` | text (≤300) | 是 | **本类型唯一叙述出口**（#9） |
| `term_kind` | enum | 是 | `官名` / `地名` / `制度名` / `器物名` / `概念` / `其他` |
| `parent_term_ref` | ref \| null | 否 | 上位 / 相关术语 → `trm-`。自引用，单向 |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

注意：term 是唯一以 `definition` 必填的类型。理由：术语没有定义即不构成术语 unit，这与「禁止编造」不冲突——定义来自材料，无材料则不建 unit。

**label 与 quote 的关系（AI-1）**：term 的 `label` 是术语的命名，源文常以描述性措辞表达同一概念，因此 term 的 `label` 不要求逐字命中 `quote`；但 `quote` 仍须为源文原句，且 `definition` 叙述的事实必须能在该句中找到对应。校验口径见 `validate_body_template.py` 的 `label_issues()`，非逐字 term 记 warning 而非 failure。

#### term 类型级校验

| # | 规则 |
|---|---|
| T1 | `definition` 必填且非空；不得写「见某书」代替定义 |
| T2 | `parent_term_ref` 不得指向自身，链路不得成环 |

### 6.12 procedure（prc-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `procedure_kind` | enum | 是 | `礼仪` / `科举` / `司法` / `赋役` / `军事` / `其他` |
| `performer_refs` | ref[] | 否 | 执行主体 → `ins-` / `pol-` / `per-` |
| `period` | `{from, to}` | 否 | 该程序施行时段 |
| `summary` | text (≤300) | 否 | |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

#### `steps[]` — 步骤

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `seq` | int | 是 | 步骤序号，从 1 起，连续不跳号 |
| `action` | text (≤120) | 是 | 该步做什么 |
| `actor_refs` | ref[] | 否 | 该步执行者 |
| `evidence_ref` | ref | 是 | |
| `note` | text (≤120) | 否 | |

#### procedure 类型级校验

| # | 规则 |
|---|---|
| C1 | `steps[].seq` 从 1 起连续，缺号或重号判 FAIL |
| C2 | `procedure_kind` 必填 |
| C3 | 本类型不得记录单次举行的日期与参与者名单——那是 event。本类型只记程序本身 |

### 6.13 event（evt-）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `event_kind` | enum | 是 | `战争` / `灾异` / `政变` / `营建` / `迁徙` / `制度变更` / `其他` |
| `occurred_at` | `{from, to}` | 是 | 发生时刻（#8）。**必填**，无时间即不构成事件 unit |
| `place_ref` | ref \| null | 否 | → `plc-` |
| `cause_refs` | ref[] | 否 | 起因指向，任意类型（原 `cause` 字段的结构化替代，#9） |
| `outcome_refs` | ref[] | 否 | 结果指向（原 `result`，#9） |
| `summary` | text (≤300) | 否 | |
| `related_unit_refs` | ref[] | 否 | |
| `derived_from` | map | 否 | |

#### `participants[]` — 参与者

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `actor_ref` | ref | 是 | → `per-` / `ins-` / `pol-` |
| `role` | enum | 是 | `主使` / `参与` / `受害` / `旁观` |
| `evidence_ref` | ref | 否 | 一般省略；事件参与关系的证据以卡级 `provenance` 为准 |
| `note` | text (≤120) | 否 | |

#### event 类型级校验

| # | 规则 |
|---|---|
| E1 | `occurred_at` 必填；`from` 与 `to` 同时为 `null` 判 FAIL |
| E2 | `cause_refs` / `outcome_refs` 中每项须可解析，或用 `unresolved:` |
| E3 | `participants[].role` 为 `主使` 者不得多于 2 项（多方交战除外，需在 `summary` 说明） |

event 与 procedure 的边界：procedure 是「怎么办这件事」，event 是「这件事发生了一次」。同一制度性活动，规则入 procedure，单次举行入 event，二者用 `related_unit_refs` 关联，不合并。

### 6.14 单向边清单（全库，禁止反向字段）

| 边 | 方向 | 禁止的反向字段 |
|---|---|---|
| `publication.work_ref` → work | 多对一 | work 不设 `publication_refs` |
| `person.affiliations[].org_ref` → institution / polity | 多对一 | institution 不设 `member_refs` |
| `institution.parent_ref` → institution | 自引用 | 不设 `children_refs` |
| `place.admin_parent_ref` → place | 自引用 | 不设 `children_refs` |
| `term.parent_term_ref` → term | 自引用 | 不设 `children_refs` |
| `event.place_ref` → place | 多对一 | place 不设 `event_refs` |
| `family.records[].entry_ref` → archive | 已在第 2 批 | archive 不设 `family_refs` |
| `polity.seat_ref` → architecture | 已在第 3 批 | architecture 不设 `polity_refs` |
| `architecture.construction_phases[].sponsor_ref` → polity / institution | 已在第 3 批 | — |

统一理由：原则 A。反查一律由索引生成，字段层不双写。

### 6.15 civilization

本批不动：`civilization` 维持 `fields: undefined`，只允许信封字段。本批不定义、不推测、不建 `civ-` unit。

第③步交付三件事后才定字段：对象边界声明、至少 2 个实例、与其余 12 类的包含 / 并列 / 正交关系。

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

时间值字符串格式见 `01-domain/00-naming-and-envelope.md` §0.2「时间值格式」。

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
