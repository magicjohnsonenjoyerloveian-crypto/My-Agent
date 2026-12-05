# Taxonomy Registry — 类型体系成长注册表 v0.1

本文件定义当前知识库的知识元类型注册规则。

## 一、设计原则

1. **基础类型先行**：默认 13 类 knowledge unit，4 类 structure node；Cluster 属于发现候选，不是结构类型。
2. **发现优先于预设**：新类型必须来自摄入、查询、审查中的反复结构性需求。
3. **类型晋升有证据**：候选类型必须证明现有类型无法清晰表达其语义角色。
4. **迁移可恢复**：新增、合并、弃用类型须保留映射记录（见 `taxonomy-migration-map.json`）。
5. **领域可替换**：不同垂直领域可扩展不同类型，但共享同一套生命周期和审查协议。

## 二、Knowledge Units（默认 13 类基础类型）

| 目录 | type | 角色 |
|------|------|------|
| `persons/` | `person` | 自然人行动者 |
| `families/` | `family` | 以血缘 / 婚姻 / 继承定义的家族或支系 |
| `institutions/` | `institution` | 组织实体 |
| `places/` | `place` | 自然地理或行政地理位置 |
| `polities/` | `polity` | 政治实体（国家 / 王朝 / 帝国 / 城邦 / 联邦） |
| `civilizations/` | `civilization` | 具有共同文化 / 制度 / 物质特征的长期文明体 |
| `works/` | `work` | 视觉 / 物质 / 设计 / 创作对象 |
| `architectures/` | `architecture` | 建筑与建成结构（单体建筑 / 建筑群 / 纪念性构筑物） |
| `publications/` | `publication` | 已正式出版、有书目身份的文本 |
| `archives/` | `archive` | 未刊档案与文献（手稿 / 书信 / 卷宗 / 记录） |
| `terms/` | `term` | 稳定术语 / 概念名称 |
| `procedures/` | `procedure` | 可操作知识 / 流程 / 方法 |
| `events/` | `event` | 单一历史发生项 |

> 这是**默认起点**，不是永久上限。若你的领域需要别的类型，按第五节流程登记，不要直接建目录。

### 类型边界：place / polity / civilization

- `place`：自然地理与行政地理位置（城市、河流、区域、遗址所在地）。不用于以政权或文明为主体的对象。
- `polity`：有政权组织、领土与制度边界的政治实体（国家、王朝、帝国、城邦、联邦）。
- `civilization`：具有共同文化、语言、制度或物质特征的长期文明体；一个文明可包含多个 polity。
- 同一名称若确指不同对象（政权 / 文明 / 地理区域），分别建档并用 relation 关联；不得在同一 KU 上混写多个 type。
- `civilization` 是 KU 类型，用于描述文明实体；若要用它组织大量 KU，应另建 theme / topic 结构节点，不让文明 KU 承担层级功能。

### 类型边界：work / architecture / place

- `architecture`：人工建造的固定结构（建筑、建筑群、纪念性构筑物、城市构筑物）。
- `work`：非建筑类、自身承载可独立阅读文本或本身即文本实体 / 视觉作品的对象（史书、文集、方志、谱牒、碑铭、图、设计作品）；`work_kind` 取值见 `body-template.md`。
- 器物本体（家具、棺椁、钱币、陶器、工具等）**不归 `work`**，归 `term`，`term_kind: 器物名`。器物上的铭文、纹饰、题记属器物自身，不使其成为 `work`。
- `place`：自然地理或行政地理位置；建筑所在的地点归 `place`，建筑本体归 `architecture`。
- 一个对象若主要是建筑物，归 `architecture`，不因它可被观看而写成 `work`。
- 同一建筑若同时是作品和地点，按主要指称建档；确需并列时分别建档并用 relation 关联。

### 类型边界：family / person / institution / polity

- `family`：以血缘、婚姻、继承或家户关系定义的家族 / 支系；不要求完整族谱。
- `person`：单个自然人。
- `institution`：有正式组织结构与制度目标的机构。
- `polity`：政权 / 国家 / 王朝 / 帝国 / 城邦。
- 同姓不证明同族；受雇 / 服务不自动成为家族成员；家族与政权 / 机构分别建档并用 relation 关联。
- 王朝可作为 `family` 与 `polity` 的关系表达，不另设 `dynasty` 类型。

### 类型边界：archive / publication / work

- `publication`：已正式出版、有书目身份的文本（专著、论文、报告、期刊文章）。
- `archive`：未刊档案、手稿、书信、卷宗、记录，及其原件 / 抄本 / 版本 / 刊录 / 转引关系。
- `work`：非文献类的视觉 / 设计 / 创作对象；器物本体不归 `work`，归 `term(器物名)`，见上「work / architecture / place」小节。
- 同一文献若既有出版本又有档案原件，按主要身份建档，并用 relation 关联（如 `derived_from` / `source_of`）。
- 未出版不妨碍登记为 `archive`；`archive` 不因有书目信息就自动等同 `publication`。

### 类型边界：event / person

- `event`：有可指认发生时间的单一发生项（战争、征服、颁布、迁都、毁坏、发表等）。
- 三条**同时**满足才单建：
  1. 材料给出可指认的时间（年份，或材料明确锚定的时段）；
  2. 有施事，且动作具体到能与同类发生项区分；
  3. 材料对该动作有超出「某人做过某事」的叙述 —— 结果、规模、后果、影响，至少一项。
- 只满足 1、2 两条，材料无结果 / 规模 / 后果 → 并入施事者 `person` 卡的 `summary`，不单建 `event`。
- 长期过程（衰落、崛起、迁徙、传播）不单建 `event`，除非材料把它锚定为一个可指认的发生项。
- 依据：现有三张 `event` 卡分别以规模（战车数）、结果（征服）、结果（术语进入英语）为叙述落点，第 3 条即由此归纳。同一行「某人在某年做了某事」是否单建，按此三条判，不按「这段的主角是谁」判。

## 三、Structure Nodes（4 类）

| 目录 | node_type | 角色 | 判断规则 |
|------|-----------|------|---------|
| `structure/domains/` | `domain` | Level 1 总问题域 | 能独立提出问题、组织多个维度 |
| `structure/dimensions/` | `dimension` | Level 2 分析维度 | 领域内的稳定切面 |
| `structure/themes/` | `theme` | Level 3 稳定问题群 | 多个 Topic 的上位问题群 |
| `structure/topics/` | `topic` | Level 4 可研究问题 | 组织多类 KU 材料 |

> structure node 不是 knowledge unit。如果一个对象可包含多个 unit，应提升为 structure node。
> canonical hierarchy 为 `domain -> dimension -> theme -> topic -> KU`。Cluster 仅存在于 discovery candidate / work package，可对任意层级形成召回信号，但不能作为正式 structure node。

## 四、Assertion & Evidence 层

| 元素 | 存储 | 格式 |
|------|------|------|
| `claim` | `04-knowledge/quality/claim-registry.yml` | YAML |
| `evidence` | `04-knowledge/quality/` | JSON |
| `source` | 嵌入 claim / evidence | 内联 |

> claim 不作为 knowledge unit 目录存在。

> changeset AK（2026-12-05）：`claim-registry.yml` 字段表见 `01-intake/ingest/references/claim-registry-schema.md`。`evidence` 记录仅由 `verify collect` 产生；intake 阶段抽取的「来源线索」写入 `04-knowledge/quality/source-lead-log.jsonl` 或并入既有卡 `provenance`，**不写 evidence 记录、不新增 evidence 类型**（B1b 裁决，见 `04-knowledge/migrations/2026-12-03-b1b-evidence-ref-decision.md`）。`source-lead-log.jsonl` 不是 evidence 类型，不计入 13 类统计。

## 五、类型变更流程

1. 在 work package 中提出类型候选，说明现有 13 类为何无法表达。
2. 做边界测试：用真实样本验证新类型的必要性。
3. 同步修改：本文件、`scripts/` 中受影响的校验、`tests/`。
4. 写 `taxonomy-migration-map.json`，记录旧类型 → 新类型的映射。
5. 不直接批量重命名；通过 `reconcile` 的已批准 change-set 执行。

## 六、当前状态

- 类型集：默认 13 类，已按用户指令完成三轮调整：新增 `polity`（政治实体）、`civilization`（文明）、`architecture`（建筑）、`family`（家族）、`archive`（文献与档案）；其余类型待后续定制。
- 迁移映射：本次为新增类型，不涉及旧数据迁移；历史映射文件尚未建立。

## 七、未归类暂存池（Other Pool）

other pool **不是第 14 类，也不是任何类型的子类**，不进入 `04-knowledge/units/`。

- 对象完成语义分析后仍无法归入现有 13 类，进入 `04-knowledge/other-pool/`。
- 不建卡，**不计入 13 类的类型统计**、健康分数、图谱节点数和 `by_type`。
- 保留完整记录：来源、摘要、分类尝试、失败理由、独立来源组、状态与决策。
- 阈值：**≥5 个同类项**，或 **≥3 个独立来源支持同一同类项**。
- 阈值触发类型涌现判断；结果只能是：**新增类型 / 新增子类 / 并入现有类型 / 继续留池（写明理由）**。
- 详细契约：`01-domain/other-pool-contract.md`。
