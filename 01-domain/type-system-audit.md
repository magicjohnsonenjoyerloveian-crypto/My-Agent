# 知识元类型体系 — 调试清单 v0.1

> 本文件只记录**现有类型体系的既有定义、一致性和待确认问题**，不新增领域类型、不编写示例。
> 状态：已完成第一轮类型调整（新增 `polity`、`civilization`）；其余边界待确认。
>
> 变更记录：
> - 2026-12-01：用户指令，从 `place` 分出 `polity`（政治实体），新增 `civilization`（文明）。
> - 2026-12-01：用户指令，新增 `architecture`（建筑），从 `work` 中分出建筑本体。
> - 2026-12-01：用户指令，新增 `family`（家族）与 `archive`（文献与档案）；`archive` 只收未刊材料，已出版文本仍归 `publication`。
> - 2026-12-01：用户指令，建立 `other pool` 暂存池；不是第 14 类、不是子类，阈值触发类型涌现判断。

---

## 一、当前类型模型

### 1. Knowledge Units（默认 13 类）

| 目录 | type | 现有定义 | 判断规则 |
|---|---|---|---|
| `persons/` | `person` | 自然人行动者 | 可被指认为个人 |
| `families/` | `family` | 家族 / 支系 | 以血缘 / 婚姻 / 继承定义 |
| `institutions/` | `institution` | 组织实体 | 有组织结构、制度目标 |
| `places/` | `place` | 自然地理或行政地理位置 | 地理 / 空间位置 |
| `polities/` | `polity` | 政治实体 | 有政权组织、领土与制度边界 |
| `civilizations/` | `civilization` | 长期文明体 | 共同文化 / 制度 / 物质特征 |
| `works/` | `work` | 视觉 / 物质 / 设计 / 创作对象 | 可被观看 / 分析 / 复制的创造物（非建筑类） |
| `architectures/` | `architecture` | 建筑与建成结构 | 人工建造的固定结构 |
| `publications/` | `publication` | 已出版书目文本 | 已正式出版、有书目身份 |
| `archives/` | `archive` | 文献与档案 | 未刊手稿 / 书信 / 卷宗 / 记录 |
| `terms/` | `term` | 稳定术语 / 概念名称 | 回答"是什么" |
| `procedures/` | `procedure` | 可操作知识 / 流程 / 方法 | 回答"怎么做" |
| `events/` | `event` | 单一历史发生项 | 可定位到特定时间、地点、参与者 |

> `other pool` 不是类型、不是子类；池对象不建卡、不计入类型统计。见 `01-domain/other-pool-contract.md`。

### 2. Structure Nodes（4 类）

| 目录 | node_type | 现有定义 |
|---|---|---|
| `structure/domains/` | `domain` | Level 1 总问题域 |
| `structure/dimensions/` | `dimension` | Level 2 分析轴 |
| `structure/themes/` | `theme` | Level 3 稳定问题群 |
| `structure/topics/` | `topic` | Level 4 可研究问题 |

`cluster` 是发现候选，**不是** structure node，也不写入 `04-knowledge/structure/`。

### 3. Assertion & Evidence

`claim`、`source`、`evidence` 属于断言与证据层，**不是** KU 类型。

---

## 二、跨文件一致性检查（2026-12-01）

| 检查项 | 结果 |
|---|---|
| 13 类 KU 名称在各文件一致 | ✅ 一致 |
| 4 类 structure node 一致 | ✅ 一致 |
| cluster 不被当作 structure node | ✅ 一致 |
| claim 不被当作 KU | ✅ 一致 |
| 技能数量与参考文件 | ✅ 18 / 26，0 断链 |
| frontmatter 重名 / 重复触发词 | ✅ 无 |

**结论：当前文档之间没有字段级矛盾。问题不在"写错"，而在"改起来不安全"。**

---

## 三、发现的结构性问题

### 1. 类型集没有单一机器可读来源（最高优先级）

8 类 KU 目前分散在至少 7 个文件中：

- `AGENTS.md`
- `01-domain/taxonomy-registry.md`（人类可读主表）
- `.agents/skills/01-intake/ingest/references/taxonomy.md`
- `.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md`
- `.agents/skills/01-intake/ingest/references/body-template.md`
- `.agents/skills/03-verification/verify/references/type-verification.md`
- `.agents/skills/09-display/knowledge-graph/references/data-schema.md`

改一个类型要同步 7 处；Step 3 的脚本还需要从某处读取受控词表。**建议建立 `01-domain/taxonomy.yml` 作为唯一机器事实源，Markdown 只做说明。**

### 2. 受控词表只存在于散文表格

`taxonomy-registry.md` 是 Markdown 表格，不是可解析数据。`lint`、`audit_repo`、`skill_registry` 等脚本需要稳定的类型列表，不能靠正则从散文里猜。

### 3. `sub_type` 是半开放枚举，且带领域色彩

现有子类型示例包括：

- person：`scholar | artist | engineer | leader | explorer | other`
- institution：`museum | library | archive | school | university | publisher | newspaper | research_institute | government_agency | other`
- work：无固定枚举
- term：`concept_name | principle | theoretical_framework | methodology | classification | other`

这些是"默认起点"还是"固定受控值"，需要你决定。若固定，换领域会受限；若开放，脚本无法校验拼写。

### 4. 硬编码"8 类"的位置

- `.agents/guards/apply-gates.md`：写死"类型在当前 8 类 KU 受控词表中"。
- `.agents/skills/09-display/knowledge-graph/references/data-schema.md`：`by_type` 写死 8 个键。

类型一旦调整，这两处会悄悄过期。

### 5. 边界规则有定义、缺裁决

现有定义能区分大部分对象，但没有明确"同一对象同时像两类时选哪个"：

| 边界 | 现有区分 | 尚缺的裁决 |
|---|---|---|
| `work` vs `publication` | 创造对象 vs 书目文本 | 一本书、一篇论文、一幅画分别归哪类 |
| `institution` vs `place` | 组织 vs 地理点 | 有固定地址的机构、遗址型博物馆 |
| `term` vs `procedure` | 是什么 vs 怎么做 | 既是方法又是概念的词 |
| `event` vs `topic` / `theme` | 单一发生项 vs 问题群 | 大型运动、长期过程 |

---

## 四、需要你确认的问题（不需要具体例子也能回答）

> 已确认：`place` / `polity` / `civilization` 三者分开。`place` 只保留地理区域；政权归 `polity`；长期文明体归 `civilization`。

1. **默认 13 类是否保留？** 已新增 `polity`、`civilization`、`architecture`、`family`、`archive`；剩余 8 类是否删除、合并、新增？
2. **`work` 与 `publication` 是否继续分开？**
3. **`institution` 与 `place` 是否继续分开？**
4. **`term` 与 `procedure` 是否继续分开？**
5. **`event` 与 `topic` / `theme` 的边界**是否按"单一发生项 vs 问题群"处理？
6. **`sub_type` 是固定受控词表，还是开放字符串？**

> 你不需要现在给例子。先定"类型有哪些、边界怎么判"，例子留到第三步调整工作流时再补。

---

## 五、类型变更时必须同步的清单

确认类型集后，按以下顺序一次性调整，不逐文件零改：

1. `01-domain/taxonomy.yml`（新建，唯一机器事实源）
2. `01-domain/taxonomy-registry.md`（人类可读主表）
3. `AGENTS.md`（三层架构摘要）
4. `.agents/skills/01-intake/ingest/references/taxonomy.md`（命名与子类型）
5. `.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md`（type 枚举与类型专有字段）
6. `.agents/skills/01-intake/ingest/references/body-template.md`（正文模板）
7. `.agents/skills/03-verification/verify/references/type-verification.md`（按类型验证）
8. `.agents/skills/09-display/knowledge-graph/references/data-schema.md`（类型与颜色）
9. `.agents/guards/apply-gates.md`（受控词表引用）
10. `04-knowledge/units/` 目录结构
11. Step 3 脚本与测试中的类型常量
12. `06-runtime/governance/system-upgrade-log.md`（记录变更）

---

## 六、下一步

1. 你确认或调整第四节的问题。
2. 我按第五节清单一次性落地类型变更。
3. 类型稳定后，再进入脚本与工作流调整。
