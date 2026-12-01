# 知识元类型分类体系（Knowledge Unit Taxonomy）

> 完整定义以 `AGENTS.md` 与 `01-domain/` 为准。类型生命周期、新类型候选和晋升条件详见 `01-domain/taxonomy-registry.md`。
> 本文件描述**默认 13 类**的命名与子类型习惯；实际类型集以 `01-domain/taxonomy-registry.md` 为准。

## 一、文件命名规范

### 命名原则

英文优先、描述性、短横线分隔、目录自洽。

### 各类型命名规则

```text
# person（人物）：英文姓名转写（小写、短横线）
<firstname-lastname>.md
例：ada-lovelace.md、maria-montessori.md

# family（家族）：家族名 + -family 后缀（小写、短横线）
<surname>-family.md
例：aldobrandini-family.md、borghese-family.md
规则：以血缘 / 婚姻 / 继承定义的家族或支系。与同名人物区分时保留 -family 后缀；不以同姓推定成员。

# work（作品）：作品英文名 + 年份后缀（YYYY 或 YYYY-YYYY）
<work-title-dashed>-<year>.md
例：origin-of-species-1859.md、guernica-1937.md
规则：所有有日期的作品必须带年份后缀；无日期的抽象作品可省略。

# publication（著作）：书名 / 文章名（无冗余后缀）
<title-dashed>.md
例：the-structure-of-scientific-revolutions.md、on-computable-numbers.md
规则：目录已标识类型，文件名不得再带 -publication、-book、-article 等冗余后缀。

# term（术语）：概念 / 术语定义
<english-term-dashed>.md
例：natural-selection.md、peer-review.md、open-access.md
规则：抽象概念、通用类别名、理论标签。回答"这个术语是什么意思"。
与 procedure 的区别：term 描述"是什么"，procedure 描述"怎么做"。

# procedure（规程）：具体操作方法
<english-gerund-dashed>.md
例：systematic-reviewing.md、double-entry-bookkeeping.md
规则：文件名优先使用动词 / 动作形式。包含明确操作步骤的技术方法；抽象类别名归入 term。

# event（事件）：单一历史发生项
<event-description-dashed>.md
例：1854-broad-street-cholera-outbreak.md、moon-landing-1969.md
规则：含日期的前置；可定位到特定时间、地点、参与者。
大型历史过程 / 运动谱系 / 案例组 -> topic / theme / cluster。

# institution（机构）：组织实体
<english-name-dashed>.md
例：british-library.md、world-health-organization.md
规则：博物馆、图书馆、档案馆、学校、报社、出版社、政府机构等。区别于 place（地理坐标点）。

# place（地点）：英文地名
<english-place-name-dashed>.md
例：london.md、yangtze-river.md
规则：自然地理或行政地理位置。不得与上级地点重复（如已有 london.md，不得新建 london-city.md）。
不以政权或文明为主体的对象归 place；政权归 polity，长期文明体归 civilization。

# polity（政治实体）：英文名（小写、短横线）
<polity-name>.md
例：china.md、egypt.md
规则：国家、王朝、帝国、城邦、联邦等有政权组织的实体。区别于 place（纯地理）与 civilization（长期文明体）。

# civilization（文明）：英文名（小写、短横线）
<civilization-name>.md
例：sumerian.md、ancient-egypt.md
规则：具有共同文化、语言、制度或物质特征的长期文明体。目录已标识类型，不加 -civilization 后缀。

# architecture（建筑）：建筑英文名（小写、短横线）
<architecture-name>.md
例：parthenon.md、forbidden-city.md
规则：人工建造的固定结构（单体建筑、建筑群、纪念性构筑物）。区别于 work（非建筑类创作对象）与 place（地理位置）。

# archive（文献与档案）：题名（小写、短横线）
<archive-title-dashed>.md
例：montaiglon-academy-correspondence.md
规则：未刊档案、手稿、书信、卷宗、记录，及其原件 / 抄本 / 版本 / 刊录 / 转引关系。已正式出版的专著 / 论文归 publication。

# claim（断言）：不作为知识元目录
claim 存储在 quality/claim-registry.yml 索引中。
回答"A 关于 B 说了什么"。
```

### 命名禁忌（必须遵守）

```text
1. 禁止使用 doc-id 前缀
   ❌ 2019-smith-ada-lovelace.md
   ✅ ada-lovelace.md

2. 禁止在 publications 目录使用 -publication 后缀
   ❌ origin-of-species-publication.md
   ✅ origin-of-species.md

3. 禁止使用中文拼音作为文件名
   ❌ zhongguo.md、ZhangSan.md

4. 禁止使用空格（用短横线 - 代替）
   ❌ Ada Lovelace.md
   ✅ ada-lovelace.md

5. 禁止使用特殊字符（只允许 a-z、0-9、连字符 -）
   ❌ 亚伯拉罕·林肯.md、data-vis.md

6. 禁止 type 值使用复数形式
   ❌ type: persons / works / techniques
   ✅ type: person / work / procedure

7. 禁止在 works 目录的文件名中包含 -work/-product 后缀

8. 禁止在 procedures 目录的文件名中包含 -procedure/-method 后缀

9. 禁止在 places 目录的文件名中包含 -place/-location 后缀
```

### 同名区分规则

| 类型组合 | 规则 | 示例 |
|---|---|---|
| term + procedure 同名 | 从对象本体区分：术语名保留 noun，操作过程用 action / gerund | `peer-review.md`（term）+ `peer-reviewing.md`（procedure） |
| term + place 同名 | place 用全地名或历史名消歧 | `paris.md`（place） |
| polity + place 同名 | 政权用 polity，地理区域用 place；确属不同指称时分别建档并建 relation | `egypt.md`（polity）+ `egypt-region.md`（place） |
| polity + civilization 同名 | 政权与文明分别建档，不得混写 | `egypt.md`（polity）+ `ancient-egypt.md`（civilization） |
| 同一 type 内同名 | 必须为不同实体 | 用中间名、机构或年代消歧 |

### 年份后缀规则（works / events）

```text
强制添加年份后缀：
  ✅ origin-of-species-1859.md
  ✅ moon-landing-1969.md

可省略年份（仅限无具体日期的抽象作品）：
  ✅ great-wave-off-kanagawa.md（古代作品无确切日期）

年份格式：
  - 精确年份：-1859
  - 年代范围：-1849-1854（不超过 4 位数字则用连字符分隔）
  - 世纪描述：19th-century-statistics-movement.md（用序数词非数字）
```

## 二、类型总览

```text
Knowledge Units（默认 10 类）
│
├── Person             ── 可被指认为个人的行动者
├── Family             ── 以血缘 / 婚姻 / 继承定义的家族或支系
├── Institution        ── 具有组织结构、制度目标的实体
├── Place              ── 自然地理或行政地理位置
├── Polity             ── 政治实体（国家 / 王朝 / 帝国 / 城邦）
├── Civilization       ── 具有共同文化 / 制度 / 物质特征的长期文明体
├── Work               ── 可被观看 / 分析 / 复制的创造对象（非建筑类）
├── Architecture       ── 人工建造的固定结构（建筑 / 建筑群 / 纪念性构筑物）
├── Publication        ── 已正式出版、有书目身份的文本
├── Archive            ── 未刊档案与文献（手稿 / 书信 / 卷宗 / 记录）
├── Term               ── 稳定术语、概念名称、分类名称
├── Procedure          ── 可被执行 / 复用 / 传授的操作性知识
└── Event              ── 特定时间 / 地点 / 参与者的历史发生项

Structure Nodes（4 类）
│
├── Domain             ── Level 1 总问题域
├── Dimension          ── Level 2 分析轴
├── Theme              ── Level 3 稳定问题群
└── Topic              ── Level 4 可研究问题

Cluster                 ── 发现候选，不是 structure node
```

### 废弃类型映射

若历史数据存在以下旧类型，按映射迁移；迁移前先登记 `taxonomy-migration-map.json`：

| 旧 type | 新 type |
|---|---|
| `concept` | `term` 或 `claim` |
| `technique` | `procedure` 或 `term` |
| `case` | `event` 或 `topic` / `theme` |
| `idea` | `claim` 或 `term` |

---

## 三、默认类型子字段建议

> 以下为**内容组织提示**，不是必需字段。只有来源支持时才写入。

### Person（人物）

```yaml
sub_type: scholar | artist | engineer | leader | explorer | other
name_en: <标准英文名>
birth_death: <生卒年>
nationality: <国籍 / 文化背景>
period: <所属历史时期>
domain: [<专业领域>]
major_contributions: []
key_works: []
key_publications: []
influences: []
influenced_by: []
```

### Institution（机构）

```yaml
sub_type: museum | library | archive | school | university | publisher | newspaper | research_institute | government_agency | other
name_en: <标准英文名>
name_original: <原语言名>
language_original: <ISO 639-1>
name_zh: <中文名>
location: <国家 / 城市>
period_active: <存续时期>
associated_persons: []
associated_works: []
associated_publications: []
```

### Term（术语）

```yaml
sub_type: concept_name | principle | theoretical_framework | methodology | classification | other
name_en: <标准英文名>
term_original: <原文术语>
term_original_language: <ISO 639-1>
term_zh: <中文学术译名>
academic_translation_status: confirmed | provisional | disputed | machine_suggested
proposed_by: []
definition: >
  <核心定义>
domain: [<适用领域>]
related_terms: []
```

### Procedure（规程）

```yaml
sub_type: manufacturing | design_method | process | workflow | analytical_method | other
name_en: <英文名，优先 gerund>
period_developed: <发展时期>
developed_by: []
materials_used: []
process_steps:
  - step: 1
    description: <步骤描述>
    tools: []
significance: <技术 / 方法意义>
predecessor_procedures: []
successor_procedures: []
```

### Event（事件）

```yaml
sub_type: historical_occurrence | movement | exhibition | discovery | experiment | other
name_en: <标准英文名>
date_range: <时间范围或精确日期>
location: []
key_participants: []
cause: >
  <起因 / 背景>
process: >
  <过程要点>
outcome: >
  <结果 / 影响>
```

### Work（作品）

`## 核心内容` 建议使用粗体键值对列表：

```markdown
## 核心内容

- **name_en**:
- **creator**:
- **date**:
- **material_medium**:
- **dimensions**:
- **current_location**:
- **cultural_context**:
- **academic_significance**:
- **content_features**:
```

### Publication（著作）

```yaml
sub_type: monograph | journal_article | manifesto | report | textbook | edited_volume
name_en: <标准英文书名 / 文章名>
author: []
year: <出版年>
publisher: <出版机构>
language: <原始语言>
doi: <DOI（如有）>
isbn: <ISBN（书籍）>
journal: <期刊名（论文）>
volume_issue: <卷期>
pages: <页码>
core_arguments: []
methodology: <研究方法>
key_concepts_introduced: []
impact: >
  <学界影响>
related_ku: []
chicago_citation: >
  <完整 Chicago 17th 引用字符串>
```

### Place（地点）

```yaml
sub_type: archaeological_site | city | geographical_region | institution_site | other
name_en: <标准英文名>
location_coords: <地理位置（国家 / 地区）>
period_active: <活跃 / 存续时期>
associated_persons: []
associated_events: []
academic_significance: >
  <学术意义>
```

### Polity（政治实体）

```yaml
sub_type: <按领域定义；如 state / kingdom / empire / city_state / dynasty / confederation>
name_en: <标准英文名>
official_name: <正式国名 / 政权名>
active_period: <存续时期>
capital: <首都 / 政治中心>
territory: <主要疆域范围>
ruling_institutions: []
predecessor_polities: []
successor_polities: []
associated_civilization: []
```

### Civilization（文明）

```yaml
sub_type: <按领域定义；如 ancient / classical / medieval / modern>
name_en: <标准英文名>
period: <时间范围>
core_regions: []
languages: []
material_culture: []
political_entities: []
key_institutions: []
historiographical_scope: >
  <该文明作为研究对象的边界说明>
```

## 四、通用规则

1. `## 核心内容` 中的字段不包含 `sources`；`sources` 在 frontmatter 声明。
2. 字段中的链接使用相对路径，如 `../persons/ada-lovelace.md`。
3. `evidence_ref.source_file` 记录 `02-sources/<doc-id>/...` 下真实存在的来源文件；不得假定固定 `original.md` 路径。
4. 多行文本使用 `>` 或 `|` 折叠标量；列表项使用 `-` 前缀。
5. 外部检索无结果时标注 `unverified` / `external_not_found`，不得删除或否定该 KU。
6. `place` / `polity` / `civilization` 的边界：地理区域归 `place`；政权归 `polity`；长期文明体归 `civilization`。同一对象不得混写多个 `type`；确属不同指称时分别建档并建立 relation。
7. `work` / `architecture` / `place` 的边界：建筑本体归 `architecture`；非建筑类创作对象归 `work`；建筑所在地归 `place`。不得因为建筑可被观看而写成 `work`。
8. `family` / `person` / `institution` / `polity` 的边界：家族归 `family`；单个人物归 `person`；正式机构归 `institution`；政权归 `polity`。同姓不证明同族，受雇不自动成为成员。
9. `archive` / `publication` / `work` 的边界：已正式出版的专著 / 论文归 `publication`；未刊手稿 / 书信 / 卷宗 / 记录归 `archive`；非文献类创作对象归 `work`。同一文献的出版本与档案原件分别建档并建 relation。
10. `civilization` 与 `architecture` 是 KU 类型，不承担层级组织功能；需要组织多个 KU 时另建 theme / topic。
