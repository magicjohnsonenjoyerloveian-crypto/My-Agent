# My-Agent — 我的个人知识系统

> 状态：Step 1（Agent 层）已完成 · Step 2（Skills）待开始 · Step 3（脚本与测试）待开始
> 设计来源：`../COPYS/knowledge-distillation-workflow` v5.3.0
> 最后更新：2026-12-01

## 这是什么

一套通用型知识蒸馏系统：把原始资料整理成「有出处、可核查、可成长」的结构化知识。

三个已确认的定位：

| 维度 | 选择 |
|---|---|
| 领域 | 通用骨架（不绑定具体领域） |
| 形态 | 完整版（保留校验脚本、测试、Git 门禁） |
| 版本管理 | Git |

## 设计取舍

从 COPYS 保留的 4 个决策层设计：

1. **三条工作循环**（生产 / 成长 / 治理）
2. **候选制**（候选不直接变成正式知识）
3. **风险分级 L0–L3**（机械自动化，语义由 Agent 裁决）
4. **状态诚实**（证据不足就显式标记，不伪装成已确认）

从 COPYS 移除的领域绑定：

- 信息图表史、A–E 维度、33 个 Theme
- 原项目的健康分数、验收状态、迁移映射
- 原项目的品牌文案与展示数据

## 目录

```text
My-Agent/
├── AGENTS.md                  权威总纲
├── CLAUDE.md                  Claude Code 薄适配入口
├── .agents/
│   ├── pipeline.md            事件路由
│   ├── settings.json          权限策略（供 agent_guard 使用）
│   ├── guards/                三条底线：写回门禁 / 风险分级 / 状态诚实
│   └── skills/                18 个 leaf skills + 26 份参考契约
├── .claude/
│   └── settings.json          Claude Code 客户端配置
├── 01-domain/                 类型体系、领域、命名规范
├── 02-sources/                只读来源
├── 03-processing/             摄入覆盖证明与中间产物
├── 04-knowledge/
│   ├── types.yaml             13 类类型注册表（唯一凭据）
│   ├── units/                 十三类知识元
│   ├── structure/             四级结构节点
│   ├── quality/               claim / evidence
│   └── other-pool/            未归类暂存池（不是类型）
├── 05-outputs/                查询、写作、展示输出
├── 06-runtime/                运行状态、治理记录、工作包
├── scripts/                   Step 3 落地
└── tests/                     Step 3 落地
```

## 当前进度

- [x] **Step 1：Agent 层** — 总纲、路由、三个 guards、客户端配置、领域模板
- [x] **Step 2：Skills** — 18 个 leaf skills + 26 份参考契约，全部通用化
- [ ] **Step 3：脚本与测试** — 索引、校验、门禁，并启用 Hook
- [ ] **Step 4：数据模板与首次试运行**

## 调试日志

### 2026-12-01 · Step 1

- 建立目录骨架与 Git 仓库（`main`）。
- 写入 `AGENTS.md` / `.agents/pipeline.md` / 三个 guards / `CLAUDE.md` / 客户端配置。
- 通用化处理：13 类 KU 与 5 级层级保留为**默认起点**，领域注册表留空，待后续定制。
- **未启用 Hook**：`scripts/agent_guard.py` 尚未创建，Step 3 再启用，避免误拦截。
- 按系统原则，未执行 commit / push。

### 2026-12-01 · Step 2

- 落地 18 个 leaf skills：`system-upgrade`、`ingest`、`verify`、`audit-confidence`、`lint`、`reconcile`、`build-hierarchy`、`enrich`、`evolve-hierarchy`、`synthesize`、`compose`、`query`、`retrospect`、`encoding-check`、`inspector`、`read-full`、`system-review`、`knowledge-graph`。
- 落地 26 份 direct reference，覆盖摄入字段契约、验证级联、关系/断言治理、工作包契约与系统升级规则。
- 通用化处理：移除信息图表史、A–E 维度、33 个 Theme、原项目脚本名与品牌；10 类 KU 与五级层级作为默认起点；验证 collector 改为可替换的 `verify_collect_*`。
- 新增 `01-domain/dimension-registry.md`，补齐 build-hierarchy / evolve-hierarchy 的引用。
- 机械自检通过：18 个技能、26 份参考、0 断链、无重名、无重复触发词。
- 分类 README 只做导航，不参与执行。

### 2026-12-01 · 类型调整（Step 2.1）

- 按用户指令调整知识元类型：从 `place` 分出 `polity`（政治实体），新增 `civilization`（文明）。
- 类型集由默认 8 类变为 10 类；新增目录 `04-knowledge/units/polities/`、`04-knowledge/units/civilizations/`。
- 边界：地理区域归 `place`；政权归 `polity`；长期文明体归 `civilization`；同名异指时分别建档并建 relation。
- 同步文件：`taxonomy-registry.md`、`AGENTS.md`、`taxonomy.md`、`knowledge-unit-field-contract.md`、`body-template.md`、`type-verification.md`、`data-schema.md`、`knowledge-graph/SKILL.md`、`apply-gates.md`、`04-knowledge/README.md`。
- 未处理：`work` vs `publication`、`institution` vs `place`、`term` vs `procedure`、`event` vs `topic/theme` 的边界仍待确认。

### 2026-12-01 · 类型调整（Step 2.2）

- 按用户指令新增 `architecture`（建筑），从 `work` 中分出建筑本体。
- 类型集由 10 类变为 11 类；新增目录 `04-knowledge/units/architectures/`。
- 边界：建筑本体归 `architecture`；非建筑类创作对象归 `work`；建筑所在地归 `place`。
- 同步文件：`taxonomy-registry.md`、`AGENTS.md`、`taxonomy.md`、`knowledge-unit-field-contract.md`、`body-template.md`、`type-verification.md`、`data-schema.md`、`knowledge-graph/SKILL.md`、`04-knowledge/README.md`。
- 字段、正文模板、验证流程仍留待第②③步。

### 2026-12-01 · 类型调整（Step 2.3）

- 按用户指令新增 `family`（家族）与 `archive`（文献与档案）。
- 类型集由 11 类变为 13 类；新增目录 `04-knowledge/units/families/`、`04-knowledge/units/archives/`。
- 边界：家族归 `family`；已正式出版的专著 / 论文归 `publication`，未刊手稿 / 书信 / 卷宗 / 记录归 `archive`。
- 同步文件：`taxonomy-registry.md`、`AGENTS.md`、`taxonomy.md`、`knowledge-unit-field-contract.md`、`body-template.md`、`type-verification.md`、`data-schema.md`、`knowledge-graph/SKILL.md`、`04-knowledge/README.md`。
- 字段、正文模板、验证流程仍留待第②③步。

### 2026-12-01 · 类型治理（Step 2.4）

- 建立未归类暂存池 `04-knowledge/other-pool/`：不是第 14 类、不是子类、不建卡、不计入 13 类统计，但保留完整记录。
- 阈值：≥5 个同类项，或 ≥3 个独立来源支持同一同类项。
- 阈值触发类型涌现判断：新增类型 / 新增子类 / 并入现有类型 / 继续留池（写明理由）。
- 契约：`01-domain/other-pool-contract.md`；已接入 `AGENTS.md`、`.agents/pipeline.md`、`ingest`、`synthesize`、`system-upgrade`、图谱数据 schema。
- 计数脚本待第③步落地；当前只定义规则与记录结构。

### 2026-12-01 · 内容与字段（Step 2.5）

- 新增字段规范草稿 `01-domain/ku-field-spec.md`，只整理 PNP / INFO 已有字段，不写实例、不写正文内容。
- 覆盖 13 类：person / family / institution / place / polity / civilization / work / architecture / publication / archive / term / procedure / event。
- `family` / `archive` 的逐字段名为**建议**；`polity` / `architecture` 为**派生**；`civilization` 无源材料，标记**待定，不编造**。
- 草稿尚未写入 `knowledge-unit-field-contract.md` 与 `body-template.md`；等待确认。

### 2026-12-01 · §0 v2 落地（Step 2.6）

- 落地 §0 v2 的 12 项裁决：`01-domain/00-naming-and-envelope.md`、`04-knowledge/types.yaml`、字段契约 v3.0。
- 信封层：`unit_id` / `label` / `label_alt` / `provenance`；追踪层：`evidence_status` / `confidence` / `consensus` / `last_verified` / `review_due` / `version`。
- `title` / `type` / `status` / `sources` 退役；五类名称字段并入 `label` / `label_alt`。
- 引用字段加 `_refs`；`marriages` → `alliances`、`transcriptions_and_citations` → `records`；时间改 `{from, to}`；叙述字段收口；`null` / `[]` / 省略三态；`derived_from` 改 map。
- 目录对账：13 注册 = 13 目录，均仅 `.gitkeep`；无实例。
- 校验：22 项通过，0 失败；`body-template.md` 未改。
- 已知遗留：`body-template.md` 待第 2 批；`verify` 旧枚举待第 3 步工作流批次。

### 2026-12-01 · §0 v2 收尾（Step 2.7）

- A：§0 全文唯一载体改为 `01-domain/00-naming-and-envelope.md`；字段契约第 0 章只做引用（#1–#12）；全库无重复定义源引用。
- B：重跑规则 6（civilization 定稿前只允许信封字段）：PASS；允许字段 `unit_id / label / label_alt / provenance`，无 TODO、无从其他类型反推字段。规则 7（跨源边单向）N/A，需实例。
- C：落盘 `04-knowledge/migrations/enum-evidence-status.md`；`evidence_status` 旧值逐值映射；相关 gate 临时降级为 warn，不得 block，Step 3 按表改写。
- `ku-field-spec.md` 头部已明确「不再构成契约，仅为提议清单」。

### 2026-12-01 · 第 2 批：family / archive 字段（Step 2.8）

- `family`：`members` / `alliances` / `custody` / `records` + `summary` / `derived_from`。
- `archive`：`custodian_ref` / `custody_kind` / `holdings` / `entries` / `related_unit_refs` + `summary` / `derived_from`。
- 容器叙述统一 `note`（≤120）；类型顶层 `summary`（≤300）；`scope` 删除；`entry_title` 取代 `title`；`evidence_ref` 统一。
- `types.yaml` 中 family / archive 改为 `fields: defined`；无实例；`body-template.md` 未改。

### 2026-12-01 · 第 3 批：polity / architecture（Step 2.9）

- `polity`：`authority_bearer_refs` / `legitimation` / `succession_rule` / `jurisdiction_territory_refs` / `jurisdiction_note` / `fiscal_basis` / `seat_ref` / `related_unit_refs` / `summary` / `derived_from`；`procedure[]`。
- `architecture`：`site_ref` / `footprint_area` / `storeys` / `function_primary` / `condition` / `related_unit_refs` / `summary` / `derived_from`；`construction_phases[]` / `function_history[]`。
- 全部平铺，无 `jurisdiction` / `footprint` 嵌套；跨源边单向；无实例；`body-template.md` 未改。

### 2026-12-01 · 第 4 批：8 类字段（Step 2.10）

- `person` / `institution` / `place` / `work` / `publication` / `term` / `procedure` / `event` 字段落定。
- `procedure` 类型 vs `polity.procedure[]` 冲突：内嵌条目迁移到 `procedure_unit_refs`，W2/W3 校验。
- `work` / `publication` FRBR 边界；单向边清单；`civilization` 仍 `undefined`。
- `types.yaml` 除 civilization 外 12 类 `defined`；无实例；`body-template.md` 未改。

### 2026-12-01 · 第 5 批：body-template 同步（Step 2.11）

- 按 5.2–5.6 重写 `body-template.md`：头部声明、通用块、12 类骨架、填写顺序、civilization 未定义说明。
- 模板只写字段名与规格注释，不预填 `null` / `[]` / `""`，无示例数据，无 civilization 骨架。
- 新增 `scripts/validate_body_template.py`（V1–V5）与 `.github/workflows/quality.yml`。
- V1–V5 全部 PASS；无实例。

## 怎么开始用

在 Step 1 阶段，这套系统还只是"规则骨架"，没有可执行的技能和脚本。可以先读：

1. `AGENTS.md` — 了解边界和优先级
2. `.agents/pipeline.md` — 了解什么事件走哪条路由
3. `.agents/guards/` — 了解什么不能自动做

Step 2 结束后才会有真正可调用的技能。
