# 系统升级日志

## v0.7 — 2026-12-01

- 第②步开始：新增 `01-domain/ku-field-spec.md` 字段规范草稿。
- 只整理 `知识元分析(1)` 中 PNP / INFO 已有字段；不写实例。
- `family` / `archive` 的逐字段名为建议；`polity` / `architecture` 为派生；`civilization` 无源材料，标记待定，不编造。
- 权威契约 `knowledge-unit-field-contract.md` 与 `body-template.md` 暂未修改，等待确认。

## v0.6 — 2026-12-01

- 建立未归类暂存池 `04-knowledge/other-pool/`：不是第 14 类知识元，不是任何类型的子类。
- 池中对象不建卡、不计入 13 类类型统计、健康分数、图谱和 `by_type`；保留完整记录。
- 阈值：≥5 个同类项，或 ≥3 个独立来源支持同一同类项；达到阈值触发类型涌现判断。
- 判断结果：新增类型 / 新增子类 / 并入现有类型 / 继续留池（写明理由）。
- 新增契约 `01-domain/other-pool-contract.md`；同步 `taxonomy-registry.md`、`AGENTS.md`、`.agents/pipeline.md`、`ingest`、`synthesize`、`system-upgrade`、图谱数据 schema、`04-knowledge/README.md`。
- 计数脚本待第③步落地。

## v0.5 — 2026-12-01

- 类型调整：新增 `family`（家族）与 `archive`（文献与档案）。
- 类型集由 11 类变为 13 类；新增目录 `04-knowledge/units/families/`、`04-knowledge/units/archives/`。
- 边界规则：家族归 `family`；已正式出版的专著 / 论文归 `publication`，未刊手稿 / 书信 / 卷宗 / 记录归 `archive`；同一文献的出版本与档案原件分别建档并建 relation。
- 同步更新：`taxonomy-registry.md`、`AGENTS.md`、`taxonomy.md`、`knowledge-unit-field-contract.md`、`body-template.md`、`type-verification.md`、`data-schema.md`、`knowledge-graph/SKILL.md`、`04-knowledge/README.md`。
- 字段、正文模板、验证流程仍留待第②③步。

## v0.4 — 2026-12-01

- 类型调整：新增 `architecture`（建筑），从 `work` 中分出建筑本体。
- 类型集由 10 类变为 11 类。
- 新增目录 `04-knowledge/units/architectures/`。
- 边界规则：建筑本体归 `architecture`；非建筑类创作对象归 `work`；建筑所在地归 `place`。
- 同步更新：`taxonomy-registry.md`、`AGENTS.md`、`taxonomy.md`、`knowledge-unit-field-contract.md`、`body-template.md`、`type-verification.md`、`data-schema.md`、`knowledge-graph/SKILL.md`、`04-knowledge/README.md`。
- 字段、正文模板、验证流程仍留待第②③步。

## v0.3 — 2026-12-01

- 类型调整：从 `place` 分出 `polity`（政治实体），新增 `civilization`（文明）。
- 类型集由默认 8 类变为 10 类。
- 新增目录 `04-knowledge/units/polities/`、`04-knowledge/units/civilizations/`。
- 边界规则：地理区域归 `place`；政权归 `polity`；长期文明体归 `civilization`；同名异指时分别建档并建 relation。
- 同步更新：`taxonomy-registry.md`、`AGENTS.md`、`taxonomy.md`、`knowledge-unit-field-contract.md`、`body-template.md`、`type-verification.md`、`data-schema.md`、`knowledge-graph/SKILL.md`、`apply-gates.md`、`04-knowledge/README.md`。
- 未处理：其余类型边界仍待确认。

## v0.2 — 2026-12-01

- 落地完整 Skill 层：18 个 leaf skills + 26 份 direct reference。
- 通用化：移除信息图表史、A–E 维度、33 个 Theme、原项目脚本名与品牌文案。
- 验证 collector 改为可替换的 `verify_collect_web / authority / bibliographic / academic` 设计。
- 新增 `01-domain/dimension-registry.md`。
- 机械自检：18 skills、26 references、0 broken refs、无重名、无重复触发词。
- 脚本与测试、Hook 仍未落地，属于 Step 3。

## v0.1 — 2026-12-01

- 从 `COPYS/knowledge-distillation-workflow` v5.3.0 提取通用决策层。
- 建立 My-Agent 骨架：`AGENTS.md`、`.agents/pipeline.md`、三个 guards、客户端配置、领域模板。
- 移除信息图表史领域绑定；8 类 KU 与 5 级层级保留为默认起点。
- 脚本、测试、技能尚未落地，属于后续 Step 2 / Step 3。
- 未启用 Hook，未执行 commit / push。
