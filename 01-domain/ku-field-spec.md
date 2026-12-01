# 知识元内容与字段规范（第②步草稿）v0.1

> 本文件只整理 `知识元分析(1)` 中 **PNP-KU** 与 **INFO-KU** 已有的字段规范，不新增字段、不写实例、不写正文内容。
> 状态：**草稿，待确认后再写入 `knowledge-unit-field-contract.md` 与 `body-template.md`**。
>
> 2026-12-01：§0 v2 已生效（`01-domain/00-naming-and-envelope.md` #3 / #4 / #5 / #9）。本文件**不再构成契约，仅为提议清单**，供后续类型专有字段批次参考；所有命名与结构以 §0 v2 为准。

## 来源标记

| 标记 | 含义 |
|---|---|
| `PNP` | 来自 `PNP-KU/按类型/01-09` 的“写作字段”表 |
| `INFO` | 来自 `INFO-KU/知识元内容与字段详细说明.md` 的 6.1-6.8 |
| `PNP+INFO` | 两套都有，取并集 |
| `派生` | 源材料没有独立类型，由邻近类型 + 类型边界映射得到，**待确认** |
| `待定` | 源材料没有对应类型，**不自行编字段** |

---

## 一、公共元数据（13 类共用）

以下字段已存在于 `knowledge-unit-field-contract.md`，本步骤只确认字段名与来源，不改变存储规则。

### 1.1 必需字段

| 字段 | 来源 | 说明 |
|---|---|---|
| `title` | PNP+INFO | `中文名（English name）` |
| `name_en` | PNP+INFO | 英文名，与 title 指向同一对象 |
| `type` | PNP+INFO | 13 类之一 |
| `evidence_status` | PNP+INFO | `unverified / source_backed / partially_verified / externally_verified / model_supported` |
| `sources` | PNP+INFO | 来源列表，至少 1 条 |
| `sources[].citation` | PNP+INFO | Chicago 17 可引用条目 |
| `sources[].location` | PNP+INFO | 章节 / 印刷页 / 行段 / 网页小节 |
| `sources[].evidence_ref` | PNP+INFO | `doc_id` / `source_file` / `source_span` |
| `created` | PNP+INFO | `YYYY-MM-DD` |
| `updated` | PNP+INFO | `YYYY-MM-DD` |
| `confidence` | INFO | `low / medium / high` |
| `consensus` | INFO | `tentative / disputed / confirmed` |
| `source_count` | INFO | 去重后来源绑定数 |
| `last_verified` | INFO | 最近实际核对日期 |
| `review_due` | INFO | 计划复核日期 |
| `version` | INFO | 记录版本 |

### 1.2 公共可选字段

| 字段组 | 字段 | 来源 |
|---|---|---|
| 类型细分 | `sub_type` | PNP+INFO |
| 检索 | `tags` | PNP+INFO |
| 名称 | `name_original`、`language_original`、`script_original`、`name_latinized`、`name_ascii`、`name_zh`、`aliases` | INFO |
| 身份消歧 | `disambiguation`、`authority_sources`、`translation_status`、`translation_note` | INFO |
| 验证 | `verification_level`、`verification_methods` | INFO |
| 层级 | `primary_domain`、`secondary_domains`、`primary_dimension`、`secondary_dimensions`、`primary_theme`、`secondary_themes`、`role_in_theme`、`topic_memberships`、`hierarchy_scope_note` | PNP+INFO |
| 关系 | `relations`、`weak_associations`、`related`、`conflicts` | PNP+INFO |
| 过程 | `process_ref` | PNP |

> `sources[].sentence_summary`、`sources[].original_quotes[]` 来自 PNP，属于来源记录的可选子字段；有原书直接出处时启用。

---

## 二、13 类字段

### 2.1 `person`（人物）

来源：PNP 01 + INFO 6.1。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 姓名 | `name_original`、`aliases`、`name_zh`、`name_latinized`、`name_ascii` | PNP+INFO | 不把不同对象混成别名 |
| 称号与头衔 | `titles[]` | PNP | 每条：名称；性质；授予者；授予 / 适用时间；证据 |
| 基本信息 | `birth_death`、`birthplace`、`deathplace`、`nationality`、`gender`、`period`、`domain` | PNP+INFO | 生卒、地点、国籍 / 文化归属分开 |
| 身份与职业 | `occupation`、`roles[]` | PNP+INFO | 每条：身份标签；活动时期 / 语境；证据 |
| 亲缘 | `kinship[]` | PNP | 父 / 母 / 配偶 / 子女 / 兄弟姐妹 / 其他；每条：对象、关系性质、时间、证据 |
| 家族归属 | `family`、`family_memberships[]` | PNP+INFO | 家族、支系、归属方式、时间、证据 |
| 教育与师承 | `education`、`associated_institutions`、`education_and_associations` | PNP+INFO | 师承、受教、合作分别表达 |
| 履历 | `career_history[]` | PNP | 每条：时间；活动类型；内容；关联人物 / 机构；地点；证据 |
| 贡献 | `contribution_scope`、`major_contributions` | INFO | 区分本人贡献与后世应用 |
| 作品与著作 | `representative_works`、`key_works`、`key_publications` | INFO | 代表作与著作分开；著述 / 书信另列 archive |
| 影响与接收 | `influenced_by`、`influences`、`awards` | INFO | 直接影响、相似性、后人评价分开 |
| 评价与研究 | `evaluations[]`、`research[]` | PNP | 依通用评价 / 研究文献格式 |
| 边界 | `research_boundary` | INFO | 实质性对象边界 |

### 2.2 `family`（家族）

来源：PNP 02（组名；逐字段名为建议，待确认）。

| 字段组 | 建议字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `name_zh`、`name_en`、`name_original`、`aliases`、`historical_names[]` | PNP | 历史名称逐条 |
| 基本信息 | `family_type`、`origin_place`、`active_period`、`end_time`、`main_regions` | PNP | 家族 / 支系性质、起源地、活动期 |
| 起源与支系 | `origins[]`、`branches[]`、`parent_family` | PNP | 每条：对象、时期、依据；不预设完整族谱 |
| 成员 | `members[]` | PNP | 每条：人物；角色；支系；活动时期；归属依据 |
| 联姻 | `marriages[]` | PNP | 每条：时间；双方人物；相关家族 / 支系；证据 |
| 称号与继承 | `titles_and_inheritance[]` | PNP | 每条：称号；持有人；适用时期；继承前后对象；方式；证据 |
| 赞助 | `patronage[]` | PNP | 每条：时间；行动者；受助者；作品 / 项目；行为；地点；证据 |
| 财产与收藏 | `property[]`、`collections[]` | PNP | 宅邸、地产、作品 / 收藏分别登记 |
| 沿革 | `family_history[]` | PNP | 迁徙、分支、继承按时间逐条 |
| 评价与研究 | `evaluations[]`、`research[]` | PNP | 依通用格式 |

### 2.3 `institution`（机构）

来源：INFO 6.2（逐字段名）+ PNP 03（组名）。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `official_name`、`name_zh`、`aliases`、`historical_names[]` | PNP+INFO | 正式名称及语言 |
| 基本信息 | `institution_type`、`active_period`、`founding_year`、`functions` | PNP+INFO | 存续、成立、职能分开 |
| 隶属与组织 | `parent_institution`、`founders[]`、`predecessors[]`、`successors[]` | PNP+INFO | 创设者、上属、前身、继承 |
| 地点 | `location`、`geographic_boundary` | PNP+INFO | 机构、地址、建筑、历史地名分开 |
| 负责人 | `leaders[]` | PNP | 每条：人物；职位；任职起止；职责；证据 |
| 成员 | `members[]` | PNP | 每条：人物 / 机构；身份；加入 / 退出时间；证据 |
| 馆藏与出版 | `collections`、`representative_holdings`、`catalogue_identifiers`、`publishing_roles` | INFO | 全藏与个例分开 |
| 访问 | `access_conditions`、`digital_access` | INFO | 标注核对日期 |
| 关联 | `associated_persons`、`associated_works`、`associated_publications` | INFO | 关系理由分开 |
| 保存角色 | `preservation_role` | INFO | 保存、编目、修复、传播 |
| 活动与变更 | `events_and_changes[]` | PNP | 成立、合并、拆分、制度调整 |
| 赞助与收藏 | `patronage[]`、`collections[]` | PNP+INFO | 赞助对象与收藏对象分开 |
| 评价与研究 | `academic_significance`、`evaluations[]`、`research[]` | PNP+INFO | 对具体研究问题的价值 |

### 2.4 `place`（地点）

来源：INFO 6.3（逐字段名）+ PNP 04（组名）。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `modern_name`、`historical_names[]`、`aliases` | PNP+INFO | 历史名称逐条，不覆盖现名 |
| 基本信息 | `place_type`、`country`、`coordinates`、`spatial_scope` | INFO | 区域与线路不强行变单点 |
| 行政与分区 | `administrative_context`、`subregions` | INFO | 不拼不同体系的分区 |
| 分期归属 | `period_affiliations[]` | PNP | 每条：时间；行政 / 政治归属；层级；证据 |
| 历史角色 | `historical_roles[]` | PNP | 每条：时间；功能 / 地位；关联政权 / 机构；证据 |
| 空间沿革 | `spatial_history[]` | PNP | 建置、范围、功能变化按时间 |
| 历史语境 | `historical_context`、`related_events` | PNP+INFO | 事件与地域联系分开 |
| 关联 | `associated_persons`、`associated_works` | INFO | 关系理由分开 |
| 数据与地图 | `data_context`、`map_boundary` | INFO | 统计口径与图示覆盖范围 |
| 相关活动 | `related_activities[]` | PNP | 每条：事件；时间；参与者；场所；证据 |
| 评价与研究 | `academic_significance`、`evaluations[]`、`research[]` | PNP+INFO | 对具体研究问题的价值 |

### 2.5 `polity`（政治实体）— 派生

来源：PNP 03 的“机构与政治实体”边界 + 机构字段映射。**字段名待确认。**

| 字段组 | 建议字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `official_name`、`name_zh`、`aliases`、`historical_names[]` | 派生 | 政权正式名与历史名 |
| 基本信息 | `polity_type`、`active_period`、`founding_year`、`functions` | 派生 | 国家 / 王朝 / 帝国 / 城邦 / 联邦 |
| 疆域与都城 | `territory`、`capital`、`geographic_boundary` | 派生 | 领土、都城与城市实体分开 |
| 统治结构 | `ruling_institutions[]`、`rulers[]`、`constituent_units[]` | 派生 | 统治机构、统治者、下属单元 |
| 沿革 | `predecessor_polities[]`、`successor_polities[]`、`territorial_changes[]` | 派生 | 前身、继承、疆域变化 |
| 关联 | `associated_civilization[]`、`associated_persons[]` | 派生 | 与文明、人物分开建档 |
| 评价与研究 | `academic_significance`、`evaluations[]`、`research[]` | 派生 | 对具体研究问题的价值 |

### 2.6 `civilization`（文明）— 待定

来源：**无**。PNP 与 INFO 都没有 civilization 类型。

**本步骤不定义字段，不自行编造。** 待第③步实例或用户给出文明的对象边界后再定。

### 2.7 `work`（作品）

来源：INFO 6.4（逐字段名）+ PNP 05（组名）。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 题名 | `title_original`、`aliases`、`title_nature` | PNP+INFO | 原题 / 后拟 / 描述性暂题 |
| 基本信息 | `work_type`、`material_medium`、`medium`、`format`、`depicted_subject` | PNP+INFO | `medium` 与 `material_medium` 对照 |
| 尺寸与质量 | `dimensions`、`mass` | INFO | 测量对象、项目、数值、单位分开 |
| 创作者 | `creator[]` | PNP+INFO | 人物 / 作坊；角色；部位；时期；归属状态 |
| 委托与赞助 | `commissioner`、`commission_history[]` | PNP+INFO | 委托人、赞助人、付款人分开 |
| 创作过程 | `date`、`year`、`creation_process[]` | PNP+INFO | 委托、开始、完成、草图、方案分开 |
| 版本与存世 | `versions_and_survival[]`、`instance_boundary` | PNP+INFO | 原作 / 复制 / 草图 / 方案 / 构件 |
| 所有权与流传 | `ownership_history[]` | PNP | 不把中介、借展机构视为所有者 |
| 保管与存放 | `collection`、`current_location`、`custody[]` | PNP+INFO | 保管机构与实际存放地点分开 |
| 视觉与编码 | `visual_features`、`encoding`、`intended_audience` | INFO | 画面、编码、预期读者 |
| 语境与分析 | `cultural_context`、`design_analysis`、`critiques` | INFO | 分析归属要写明 |
| 图像资产 | `image_assets[]` | INFO | 路径、图注、版本、来源 |
| 评价与研究 | `academic_significance`、`evaluations[]`、`research[]` | PNP+INFO | 对具体研究问题的价值 |

### 2.8 `architecture`（建筑）— 派生

来源：PNP 04 的“建筑与内部空间（place 的 building 子类）”。**字段名待确认。**

| 字段组 | 建议字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `name_zh`、`name_en`、`name_original`、`aliases`、`historical_names[]` | 派生 | 建筑名与历史名 |
| 基本信息 | `building_type`、`use`、`construction_start`、`construction_end`、`current_status` | 派生 | 类型、用途、建造起止、现存状态 |
| 位置 | `location`、`coordinates`、`spatial_scope` | 派生 | 建筑本体与所在地分开 |
| 营建参与者 | `designers[]`、`builders[]`、`commissioners[]`、`patrons[]` | 派生 | 各角色逐条注明人物 / 机构、时间、范围 |
| 营建沿革 | `construction_history[]` | 派生 | 新建 / 扩建 / 改建 / 修复 / 毁损 |
| 所有权 | `ownership[]` | 派生 | 时期、所有者、取得 / 转移方式 |
| 管理与使用 | `management_and_use[]` | 派生 | 管理者、使用者分开 |
| 内部空间与作品 | `interior_spaces_and_works[]` | 派生 | 空间归建筑，独立作品归 work |
| 评价与研究 | `academic_significance`、`evaluations[]`、`research[]` | 派生 | 对具体研究问题的价值 |

### 2.9 `publication`（出版物）

来源：INFO 6.5（PNP 无 publication，只有 archive）。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 出版身份 | `publication_type`、`edition`、`bibliographic_boundary` | INFO | 单书 / 系列 / 论文 / 报告；版次与系列层分开 |
| 题名 | `title_original`、`aliases` | INFO | 原题及已知变体 |
| 责任者 | `author[]`、`editor[]`、`chapter_contributor[]` | INFO | 作者、编者、章节贡献者分开 |
| 出版项 | `publisher`、`publication_place`、`publication_year`、`language`、`volume_issue`、`pages` | INFO | 绑定具体版本 |
| 标识 | `doi`、`isbn`、`worldcat`、`archive_url` | INFO | 只填确有标识 |
| 内容 | `contents`、`core_arguments`、`methodology`、`key_concepts_introduced` | INFO | 图集不强行虚构总论点 |
| 影响 | `impact`、`citation_count` | INFO | 引用数注明平台、日期、口径 |
| 关联 | `related_ku[]` | INFO | 涉及的知识元及关系理由 |
| 引用 | `chicago_citation`、`apa_citation` | INFO | 以实际核对到的出版项为限 |

### 2.10 `archive`（文献与档案）

来源：PNP 06（组名；逐字段名为建议，待确认）。

| 字段组 | 建议字段 | 来源 | 说明 |
|---|---|---|---|
| 题名 | `title_zh`、`title_en`、`title_original`、`aliases`、`title_nature` | PNP | 原题 / 自拟题性质 |
| 基本信息 | `archive_type`、`language`、`carrier`、`content_summary`、`subjects[]` | PNP | 文献类型、语言、载体、摘要 |
| 责任者 | `authors[]`、`editors[]`、`translators[]`、`scribes[]` | PNP | 各自责任范围与时期 |
| 通信对象 | `correspondents[]` | PNP | 发信人、收信人、抄送人；非通信文献不用 |
| 成文 | `creation_time`、`creation_place`、`signing_time`、`sending_time`、`sending_place` | PNP | 按实际文献选用 |
| 版本 | `versions[]` | PNP | 版本名 / 版次、日期、与其他版本关系、引用、证据 |
| 出版 | `publication_info` | PNP | 出版者 / 地 / 年、期刊、卷、期、页、DOI / ISBN |
| 保管 | `custody` | PNP | 机构、馆藏 / 档案系列、索书号、卷册、叶码 / 页码、记录日期 |
| 刊录与转引 | `transcriptions_and_citations[]` | PNP | 刊录 / 引用文献、版本、位置、全文 / 节录 / 转述 |
| 相关研究 | `related_research[]` | PNP | 依通用研究文献格式 |

### 2.11 `term`（术语）

来源：INFO 6.6（逐字段名）+ PNP 07（组名）。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `term_original`、`term_original_language`、`term_zh`、`aliases` | PNP+INFO | 原语词形、变体、缩略语 |
| 定义 | `definition`、`characteristics`、`scope_note` | PNP+INFO | 定义、必要特征、适用范围与排除项 |
| 语境 | `domain`、`historical_context` | INFO | 领域与历史语境 |
| 提出 | `proposed_by[]`、`proposed_period` | INFO | 未确定不等于不存在 |
| 关系 | `broader_terms[]`、`narrower_terms[]`、`related_terms[]`、`distinctions` | INFO | 上位 / 下位 / 邻近 / 辨析 |
| 实例 | `examples[]`、`applications[]` | INFO | 实例不全部提升为通用定义 |
| 沿革 | `theoretical_lineage[]`、`historical_usages[]` | PNP+INFO | 历史用法与待证谱系分开 |
| 译名 | `academic_translation_status`、`term_zh_variants[]`、`avoid_translations[]`、`preferred_translation_note` | INFO | 译名状态、变体、误译、依据 |
| 评价与研究 | `critiques[]`、`source_interpretation`、`evaluations[]`、`research[]` | PNP+INFO | 具名批评与分析分开 |

### 2.12 `procedure`（程序 / 方法）

来源：INFO 6.7（逐字段名）+ PNP 08（组名）。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `action_name`、`name_en`、`term_zh`、`aliases` | PNP+INFO | 动作对象与目标 |
| 基本信息 | `period_developed`、`developed_by[]`、`significance` | PNP+INFO | 发展、成熟、流行分别判断 |
| 输入与材料 | `inputs[]`、`materials_used[]` | INFO | 材料、信息、前提、工具 |
| 步骤 | `process_steps[]`、`step_attribution` | INFO | 顺序、触发、行动、角色、输入、输出；每步一条 |
| 机制 | `operating_mechanism` | INFO | 输入如何产生结果 |
| 输出 | `outputs[]` | INFO | 实体、数据、图形等 |
| 条件与例外 | `constraints[]`、`quality_checks[]`、`rules_and_exceptions[]` | PNP+INFO | 局限、参数、变体、例外 |
| 参与角色 | `roles[]` | PNP+INFO | 角色、职责、环节 |
| 历史变化 | `historical_changes[]`、`historical_context` | PNP+INFO | 改变的环节、规则、语境 |
| 实例 | `example_works[]`、`implementation_cases[]` | PNP+INFO | 作品实例与实施案例分开 |
| 前身与后续 | `predecessor_procedures[]`、`successor_procedures[]` | INFO | 保留地区、时期、用途限定 |
| 评价与研究 | `evaluations[]`、`research[]` | PNP | 依通用格式 |

### 2.13 `event`（事件）

来源：INFO 6.8（逐字段名）+ PNP 09（组名）。

| 字段组 | 字段 | 来源 | 说明 |
|---|---|---|---|
| 名称 | `event_original`、`title_zh`、`title_en`、`aliases` | PNP+INFO | 原称 / 别称 / 题名性质 |
| 基本信息 | `date_range`、`location`、`event_type` | PNP+INFO | 起止、地点、事件性质 |
| 参与者 | `participants[]`、`participant_roles[]` | PNP+INFO | 人物 / 机构 / 家族与角色，参与阶段 |
| 背景与缘起 | `cause`、`background[]`、`causation_boundary` | PNP+INFO | 事实背景与因果解释分开 |
| 经过 | `process[]`、`key_dates[]` | PNP+INFO | 时间、阶段、行动者、行动、地点、直接结果 |
| 结果与后续 | `result`、`outcome_boundary`、`aftermath[]` | PNP+INFO | 即时结果与后续影响分开 |
| 相关对象 | `associated_works[]`、`associated_publications[]`、`related_objects[]` | PNP+INFO | 作品、文献、地点、程序 |
| 来源与叙述 | `source_basis`、`source_narratives[]` | PNP+INFO | 不同来源叙述与异文 |
| 评价与研究 | `academic_significance`、`evaluations[]`、`research[]` | PNP+INFO | 对具体研究问题的价值 |

---

## 三、字段命名冲突与别名

| 冲突 | 采用 | 别名 / 对照 | 来源 |
|---|---|---|---|
| `medium` vs `material_medium` | `material_medium` | `medium` | INFO |
| `steps` vs `process_steps` | `process_steps` | `steps` | INFO |
| `date` vs `date_range` | `date`（work）；`date_range`（event） | 按类型使用 | INFO |
| `key_participants` vs `participants` | `participants` | `key_participants` | INFO |
| `outcome` vs `result` | `result` | `outcome` | INFO |
| `key_works` vs `representative_works` | `representative_works` | `key_works` | INFO |
| `period_active` vs `active_period` | `active_period` | `period_active` | INFO |
| `location_coords` vs `coordinates` | `coordinates` | `location_coords` | INFO |
| `name_original` vs `title_original` | person / term 用 `name_original`；work / publication / archive 用 `title_original` | — | INFO |

---

## 四、待确认

1. **`family` / `archive` 的逐字段名**：源材料只给字段组，未给逐字段名；当前建议字段名待确认。
2. **`polity` / `architecture` 的派生字段**：源材料把政治实体放在 institution、建筑放在 place(building)；当前映射是派生，待确认。
3. **`civilization` 的字段**：源材料没有该类型，本步骤**不定义、不编造**，等第③步实例或用户给出边界。
4. **是否立即写入权威契约**：本文件是草稿；确认后再更新 `knowledge-unit-field-contract.md` 与 `body-template.md`。

---

## 五、下一步

- 确认以上字段组与字段名。
- 对 `civilization` 给出对象边界或等第③步实例。
- 确认后，把本规范并入 `knowledge-unit-field-contract.md` 与 `body-template.md`。
