# 00 命名与信封契约（§0 v2 定稿）

> 本文件是 §0 全文的唯一载体；`knowledge-unit-field-contract.md` 第 0 章只做引用，不重复条文。
> 本文件是 §0 的唯一权威，吸收 #1–#12 裁决。
> 前置原则：
> A. 标识与类型只能有一个真相来源，不得双写。
> B. 对象事实与研究观点分离——评价、意义、影响不进入对象正文。
>
> 本文件只定义结构与命名，不提供内容；不得自行增补任何层级、字段或枚举项。

---

## 0. 通用规约（承 §0 原文，按 #1–#12 修订）

### 0.1 编写纪律

| # | 约束 |
|---|---|
| 1 | 本契约只定义结构与命名，不提供内容。除已列字段名与枚举值外，不得自行增补任何层级、字段或枚举项。 |
| 2 | 禁止自行编造实例。在获得明确来源材料前，不得生成任何 unit 实例、示例数据、样例正文或占位条目，也不得先建目录「占位待填」。 |
| 3 | 实例统一在第三步调试工作流时由提供方给出。此前一律不自建、不预填、不以假数据验证结构。若需回答「这结构能不能用」，只做纸面推演并说明依据，不落实例文件。 |
| 4 | 材料未载即填 `null`。不得以「合理推测」「通行说法」「据常理」「学界一般认为」等自行补足任何字段值。 |
| 5 | 需新增字段或枚举值时，先在产出中单列提议并说明依据，不得直接写入契约或实例。 |
| 6 | 材料与契约冲突时，停止并报告冲突点，不得自行择一、折中或改写契约以迁就材料。 |
| 7 | 不得为求结构完整而补全关系。典型：已有 `seat_ref` 不构成补 `sponsor_ref` 的理由。 |
| 8 | 本契约中若出现示例字符串，仅用于说明类型格式，不得复制为实例内容。 |

### 0.2 通用规约

| 规约 | 内容 |
|---|---|
| 键名 | 一律英文 snake_case。值可为中文。不得使用中文键。 |
| 前缀语义 | `_id` 自身标识 · `_ref` 单引用 · `_refs` 多引用 · `_at` 时间点 · `_from` / `_to` 区间端点 · `_kind` / `_type` 枚举 · `_note` / `summary` / `abstract` 自由文本 |
| 组名位置 | 组名只能作为一级容器键，不得作为叶子字段名。容器键用复数：`members` / `alliances` / `custody` / `records`。 |
| 叶子可判定性 | 每个叶子字段必须能回答是 / 否 / 未知，或落入确定枚举。纯叙述一律放 `_note` / `summary` / `abstract`。**#9 修订：每类型至多一个主叙述出口。** |
| 空值语义 | `null` = 材料未载（不知道）；`[]` = 材料明示「无」。不可混用，不得以空字符串代替。 |
| 数值缺失 | 未知数值填 `null`，不得填 0。0 只在材料明载为零时使用。 |
| 引用完整性 | 所有 `_ref` 必须可解析到本库内 unit；解析不到时显式写 `unresolved:<原文>`，禁止把原文直接当 id 写入。 |
| 派生标注 | 凡从 `institution` / `place(building)` 映射而来的字段，必须在 unit 级 `derived_from` 登记来源位置。**#11 修订：`derived_from` 为 map。** |
| 时间粒度 | 时间统一为 `{from, to}` 区间，单点即 `from = to`。任一端未知填 `null`，不得把「约」「前后」等词写入值内，精度说明写 `_note`。 |

#### 时间值格式（全库）

所有时间字段一律 `{from, to}`，两端各为日期字符串或 `null`。本节约束全库所有时间字段（含 `_at` / `_period` / `period` / `existed_period` 一类），不只当前已定义类型。

允许的字符串形式仅三种：
- `"YYYY"`（例：`"1200"`）
- `"YYYY-MM"`（例：`"1200-03"`）
- `"YYYY-MM-DD"`（例：`"1200-03-15"`）

公元前：年份加负号，负号后仍补足四位：`"-0500"`、`"-0500-03"`。

禁止：
- 值内出现任何非数字、非连字符字符：约 / 前后 / 左右 / 年 / 月 / 日 / BC / BCE / AD / 公元前 / 公元。
- 省略写法：`"12xx"` / `"1200s"` / `"12世纪"` / `"1200?"`。
- 空字符串 `""`；未知写 `null`，或整个字段省略。

语义：
- 闭区间，`from` 与 `to` 两端均含。
- 单点时间即 `from = to`。
- 精度由字符串长度表达：`"1200"` 表示 1200-01-01 至 1200-12-31。
- 世纪级必须展开为区间：「十二世纪」→ `{from: "1201", to: "1300"}`，原文表述写 `note`。
- 精度不足（约、前后、左右）：仅当材料本身支持该范围时才写区间；无依据则整块省略，原文表述写 `note`。禁止机械外扩（如把「约 1200」写成 1195–1205）——那是伪精确。
- `from` 与 `to` 同时为 `null` 时，整个字段省略，不写 `{from: null, to: null}`。
- 历法采用 proleptic Gregorian 的月份 / 日期规则；年份编号采用历史纪年（无公元 0 年）：负号即公元前年份，`"-0500"` 表示公元前 500 年；本库不沿用 ISO 8601 的年份编号规则。年号、回历、佛历等原始纪年不得入值，记 `note`。
- 仅有朝代无年份（如「唐」）→ 无法换算，整块省略，`note` 记「原记仅朝代」。

### 0.3 信封字段

| 字段 | 必填 | 类型 | 说明 |
|---|---|---|---|
| `unit_id` | 是 | string | 稳定标识，一经分配不改。前缀区分类型，见 #2。 |
| `label` | 是 | string | 人类可读名，允许重名，不作唯一键。 |
| `provenance` | 是 | array | 来源锚点数组，每项含 `citation` / `locator` / `quote` / `paraphrase` / `evidence_ref`，至少 1 项。 |

### 0.4 不写入正文的字段

`unit_type` 由目录结构与 `04-knowledge/types.yaml` 推导，不写入 unit 正文。
`status` 按 #5 彻底废弃；`type` 按 #5 删除。

### 0.5 unit 文件命名与存放

- 目录以 `04-knowledge/types.yaml` 的 `dir` 为准，不引入 `04-knowledge/units/` 中间层。
  例：`dir: families/` → `04-knowledge/families/fam-0001.yaml`。
- 文件名：`<unit_id>.yaml`。
- `unit_id` 按 `04-knowledge/types.yaml` 的 `id_format` 生成，全局递增，作废号不回收。
- 不得用 `label` 作文件名（可改、允许重名）。
- 不得在文件名中重复类型名（目录已表达类型）。
- 一文件一 unit，不得合并、不得单文件多条。
- 不采用 `.md` + front-matter。

### 0.6 处理工件值域（非 unit 字段）

以下值域用于 `03-processing/<doc-id>/candidate-ledger.jsonl` 与准入记录，不写入 unit 正文。

#### candidate-ledger.state（五值）

| 值 | 含义 |
|---|---|
| `pending` | 未处理（默认） |
| `applied` | 已建卡并落盘 |
| `blocked` | 字段准入未过，未建卡 |
| `deferred` | 可建但须先建被引用者，或补卡机制未定 |
| `duplicate_skipped` | 与已处理输入完全重复，跳过 |

#### 准入四问结果（四值）

| 值 | 含义 |
|---|---|
| `pass` | 通过 |
| `fail` | 对象不属 13 类，或无 provenance |
| `blocked` | 必填字段无法满足 |
| `existing_target` | 命中已建 unit（第三值，不视为 fail） |

两值域均封闭。新增值须走裁决，不得在账本中就地使用新词。

---

## #1 类型名与前缀

- 类型保留 `architecture`。
- 前缀 `ach-`。
- `bld-` 废弃；`arc-` 禁用（与 `arv-` 近形）。
- 目录 `architectures/` 不动。

## #2 13 类前缀

13 类全部纳入信封层，无例外。

| 类型 | 目录 | 前缀 |
|---|---|---|
| civilization | `civilizations/` | `civ-` |
| family | `families/` | `fam-` |
| person | `persons/` | `per-` |
| institution | `institutions/` | `ins-` |
| polity | `polities/` | `pol-` |
| place | `places/` | `plc-` |
| architecture | `architectures/` | `ach-` |
| archive | `archives/` | `arv-` |
| work | `works/` | `wrk-` |
| publication | `publications/` | `pub-` |
| term | `terms/` | `trm-` |
| procedure | `procedures/` | `prc-` |
| event | `events/` | `evt-` |

禁用 `arc-` / `bld-` / `ku-`。类型表落在 `04-knowledge/types.yaml`。

## #3 label / label_alt

- `label` 为全库唯一名称字段；`title` 全库删除，不设类型例外。
- 新增 `label_alt` 承载所有非主名。
- `name_en` / `name_zh` / `name_original` / `aliases` / `historical_names` 全部并入 `label` / `label_alt`，落地后不存在任何独立名称字段。

映射表：

| 现有字段 | 去向 | script | kind |
|---|---|---|---|
| `name_zh` | `label`（若 `label` 未定）；否则 → `label_alt` | `zh` | `别名` |
| `name_en` | `label_alt` | `en` | `外文` |
| `name_original` | `label_alt` | 原语种标记 | `原名` |
| `aliases[]` | `label_alt`（逐项展开） | 按值判定 | `别名` |
| `historical_names[]` | `label_alt`（逐项展开） | 按值判定 | `旧称` |

`kind` 枚举六项：`别名 / 异写 / 外文 / 旧称 / 副题 / 原名`。

`script` 为语言标记字符串：`zh / en / la / zh-Hant / ja …`，未知填 `unknown`。

去重规则：

| 情况 | 动作 |
|---|---|
| 两字段值完全相同 | 只保留一条，`kind` 取优先级高者：`原名 > 外文 > 旧称 > 别名 > 异写 > 副题` |
| 值不同但同源（繁简、异体） | 两条都保留，`kind` 分别为 `原名` 与 `异写` |
| `label` 与 `name_zh` 值不同 | `label` 不动，`name_zh` → `label_alt[kind: 别名]` |
| `aliases` 内含与 `label` 同值项 | 丢弃该项，不写入 `label_alt` |
| 字段为空数组或空字符串 | 不产生 `label_alt` 项（按 #10：未处理则省略，已核无则 `[]`） |

## #4 provenance 取代 sources

`provenance` 为五键对象数组：

| 原键 | 新键 | 说明 |
|---|---|---|
| `citation` | `citation` | 不变 |
| `location` | `citation` + `locator` | 出处属性并入 `citation`，可定位部分拆入 `locator` |
| `original_quotes` | `quote` | 数组拆为多条 `provenance` 条目 |
| `sentence_summary` | `paraphrase` | 改名 |
| `evidence_ref` | `evidence_ref` | 不变 |

约束：

- 一条目 = 一处引用；多处引用即多条目。
- `quote` 与 `paraphrase` 至少一项非 `null`；两者皆 `null` 的条目无效，应删。
- `provenance` 至少 1 条，否则该 unit 不成立。
- #9 中被移出字段的叙述内容，其原文依据一律落在此处；无对应条目者按 #9 迁移约束处理。

## #5 三层结构与追踪层

- `type`：删除，由目录与 `types.yaml` 推导。
- `status`：从契约中彻底废弃；目录推不出证据状态。
- `evidence_status` / `confidence` / `consensus` / `last_verified` / `review_due` / `version`：全部保留，移入追踪层。

| 层 | 字段 | 必填 |
|---|---|---|
| 信封层 | `unit_id` / `label` / `label_alt` / `provenance` | `unit_id`、`label`、`provenance` |
| 追踪层 | 下表六项 | 全可选 |
| 类型层 | 各类型专有字段 | 按类型定义 |

追踪层：

| 字段 | 枚举 / 类型 | 说明 |
|---|---|---|
| `evidence_status` | `原始 / 转录 / 二次 / 存疑 / 推测` | 该 unit 的证据层级；`推测` = 无直接证据，由模型推断或逻辑推演 |
| `confidence` | `高 / 中 / 低` | 本库对该条目的确信度；三档，不用 0–1 |
| `consensus` | `定论 / 主流 / 分歧 / 孤证` | 学界共识状态 |
| `last_verified` | date | |
| `review_due` | date | |
| `version` | int | |

`confidence` 与 `consensus` 是两个独立维度，可同时存在「高确信 + 学界分歧」。

## #6 引用字段命名

- 只装 id → 必须 `_ref` / `_refs` 结尾。
- 装带属性对象 → 复数容器名，容器内叶子带 `_ref`。

| 现有 | 改为 |
|---|---|
| `associated_persons` | `associated_person_refs` |
| `associated_works` | `associated_work_refs` |
| `representative_works` | `representative_work_refs` |
| `key_publications` | `key_publication_refs` |
| `members`（仅 id 列表处） | `member_refs` |
| `participants` | `participant_refs` |
| `related_ku` | `related_unit_refs` |

`ku` 缩写全库废弃，统一 `unit`（含目录名、字段名、注释、文件名前缀说明）。

唯一例外：`family.members` 是容器（每项含 `person_ref / role / generation / lineage_status / period / evidence`），不改名。

## #7 容器名冲突

| 现有 | 改为 | 理由 |
|---|---|---|
| `marriages[]` | `alliances[]` | 含盟约、过继、入赘；`union_kind` 区分婚姻与盟约 |
| `transcriptions_and_citations[]` | `records[]` | 即「刊录」组，覆盖谱 / 志 / 碑 / 契 / 册 |
| `related_research[]` | 不设容器，改 `related_unit_refs` | 外部研究引用，指向 publication / work |

`records` 不扩大到保管物；保管物走 `holdings[]`。

## #8 时间字段

- 值一律 `{from, to}` 区间对象，禁止扁平单值。
- `_at`：时刻（生、卒、始建、刊刻、发送）；`from = to`；精度不足则 `from ≠ to`。
- `_period` / `period`：时段（任职、活跃、存续、在族）。

| 现有 | 改为 |
|---|---|
| `birth_death` | 拆为 `birth_at` / `death_at` |
| `creation_time` | `created_at` |
| `sending_time` | `sent_at` |
| `active_period` | `active_period`，值为区间对象 |
| `date_range` | 按语义归入 `_at` 或 `_period` |
| `period` | 保留，值 `{from, to}` |

约束：`from` 与 `to` 同时为 `null` 的区间对象无意义，应整体置 `null`。不把「约」「前后」「左右」写进值；精度说明放 `_note`。

## #9 叙述字段

每类型至多一个主叙述出口，其余全部不进字段。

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

迁移约束：删除这些字段时，其原文依据必须在 `provenance.quote` 中已有对应条目；若无，则该段直接丢弃，并在迁移清单中标注「无出处叙述，已删」，不得倒推出处。

## #10 null / [] 三态

| 写法 | 含义 |
|---|---|
| 字段省略 | 尚未处理 |
| `null` | 已核，材料未载 |
| `[]` | 已核，材料明示无 |

逐字段遵守；不要求写满所有字段；不适用即省略，不以 `null` 占位；批量改写时不自动补 `null`。

## #11 derived_from

- `derived_from` 是对象（map），不是数组。
- 键必须是本 unit 实际存在的字段；引用不存在的字段视为错误。
- 键使用点路径（`container.field`），不带 `[]` 或序号；字段级映射对所有容器条目生效。
- `source_type` 必须是 `04-knowledge/types.yaml` 中登记的类型名，不得写自由文本。

## #12 类型注册目录与 types.yaml

- 保留空目录，定性为类型注册目录，并补 `04-knowledge/types.yaml`。
- 有实例前，目录内唯一允许的文件是 `.gitkeep`。
- `types.yaml` 是目录成立的唯一凭据；无 `types.yaml` 登记的目录应删。
- 注册目录不等于实例许可；实例仍由第三步统一提供。

`04-knowledge/types.yaml` 全文：

```yaml
version: 1
id_format: "{prefix}-{seq:04d}"        # 例：fam-0001
instance_source: step-3                 # 实例统一由第三步提供；本表不构成实例许可

types:
  - {name: civilization, dir: civilizations/, prefix: civ, fields: undefined}
  - {name: family,       dir: families/,      prefix: fam, fields: defined}
  - {name: person,       dir: persons/,       prefix: per, fields: defined}
  - {name: institution,  dir: institutions/,  prefix: ins, fields: defined}
  - {name: polity,       dir: polities/,      prefix: pol, fields: defined}
  - {name: place,        dir: places/,        prefix: plc, fields: defined}
  - {name: architecture, dir: architectures/, prefix: ach, fields: defined}
  - {name: archive,      dir: archives/,      prefix: arv, fields: defined}
  - {name: work,         dir: works/,         prefix: wrk, fields: defined}
  - {name: publication,  dir: publications/,  prefix: pub, fields: defined}
  - {name: term,         dir: terms/,         prefix: trm, fields: defined}
  - {name: procedure,    dir: procedures/,    prefix: prc, fields: defined}
  - {name: event,        dir: events/,        prefix: evt, fields: defined}

reserved_prefixes:
  - {prefix: arc, reason: "与 arv- 近形，禁用"}
  - {prefix: bld, reason: "已废弃，architecture 改用 ach-"}
  - {prefix: ku,  reason: "缩写不统一，统一为 unit"}

fields_enum: [undefined, envelope-only, defined]
```

`fields: defined` 表示类型专有字段已落定（除 civilization 外的 12 类）；`civilization` 为 `undefined`；`envelope-only` 当前无类型使用。

---

## 落地顺序（六步，不可乱）

1. 建 `04-knowledge/types.yaml`。
2. 目录与注册表对账：无注册删；有注册无目录建 + `.gitkeep`；非 `.gitkeep` 文件报告，不擅自删。
3. §0 v2 定稿落盘（本文件）。
4. 批量字段改写：4.1 删 `type`；4.2 状态字段移入追踪层；4.3 `sources` → `provenance`；4.4 五类名称字段 → `label` / `label_alt`；4.5 引用字段加 `_refs`；4.6 容器改名；4.7 时间区间化；4.8 删叙事字段；4.9 `derived_from` 改 map。
5. 校验：§0 校验规则 1–7 + 三态检查。
6. 提交一次：`contract: apply §0 v2 (12 rulings), add types.yaml, retire title/status`。

每步必须产出可回查记录：第 2 步出目录对账表；第 4 步出逐条迁移清单。

## 仍禁止

- 改 `body-template.md`（待第 2 批之后）。
- 造任何实例、示例数据、假条目、占位条目。
- 整篇覆盖 `knowledge-unit-field-contract.md`（只做逐节替换 + 附 diff 说明）。
- 将本次改动与现有 103 个暂存文件混在同一 commit。
