# My-Agent — 我的个人知识系统

> 状态：Step 1（Agent 层）与 Step 2（Skills）已完成；Step 3（脚本与门禁）部分落地，`tests/` 仍为空；Step 4《世界设计史 I》摄入包 processing 已 completed，语义验收完成、115 项候选已写回，余下 4636 项 pending 待续；已启用半自动流水线（Agent 裁决 + 脚本机械执行），并完成 work_ref 入口 / publication 类型打通（见 Batch I），连续推进至 Batch K
> 设计来源：`../COPYS/knowledge-distillation-workflow` v5.3.0
> 最后更新：2026-12-05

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
│   ├── terms/ persons/ places/ events/ works/   各类型知识元（按 types.yaml 的 dir 分目录）
│   ├── structure/             四级结构节点
│   ├── quality/               claim / evidence
│   ├── audit/                 边界、断点与回归记录
│   ├── migrations/            决策记录与已知缺口
│   ├── _quarantine/           不合格卡隔离区
│   └── other-pool/            未归类暂存池（不是类型）
├── 05-outputs/                查询、写作、展示输出
├── 06-runtime/                运行状态、治理记录、工作包
├── scripts/                   build_graph.py、validate_body_template.py、validate_processing_package.py、agent_guard.py
└── tests/                     （空，尚未落地）
```

## 当前进度

- [x] **Step 1：Agent 层** — 总纲、路由、三个 guards、客户端配置、领域模板
- [x] **Step 2：Skills** — 18 个 leaf skills + 26 份参考契约，全部通用化
- [ ] **Step 3：脚本与门禁（部分完成）** — 出图、正文模板校验、处理包校验与 agent guard 已落地；Hook 未启用，`tests/` 为空
- [ ] **Step 4：数据模板与首次试运行** — 《世界设计史 I》摄入包 processing 状态 `completed`：24 份来源、8693 行、682 块全阅读，4834 项候选审查闭合；语义验收 `accepted_with_findings`（46 遗漏 / 17 误述 / 1 图注错配 / 6 待修正候选）；115 项已写回（新增 104 卡、更新 3 卡、8 项 evidence 补注）。余下 4636 项 pending 待续；36 项 blocked、4 项 deferred 与 13 项 relation 候选因受保护契约/缺写入入口而挂起，待用户裁决。已启用半自动流水线（见 Batch H），并完成 work_ref 入口 / publication 类型打通（见 Batch I）

## 调试日志

### 2026-12-01 · Step 1

- 建立目录骨架与 Git 仓库（`main`）。
- 写入 `AGENTS.md` / `.agents/pipeline.md` / 三个 guards / `CLAUDE.md` / 客户端配置。
- 通用化处理：13 类 KU 与 5 级层级保留为**默认起点**，领域注册表留空，待后续定制。
- **未启用 Hook**：当时 `scripts/agent_guard.py` 尚未创建；2026-12-05 已补齐脚本，但 Hook 仍未启用，避免误拦截。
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

### 2026-12-05 · 摄入包门禁补齐

- 落地 `scripts/validate_processing_package.py`：机械检查来源指纹、处理范围、行/块覆盖、候选闭合、双向引用、账本计数、输出哈希、摘要计数与图像哈希；不代替语义验收。
- 落地 `scripts/agent_guard.py`：按 `.agents/settings.json` 分类命令，并对 apply/edit 请求检查语义验收、候选 `approved` 决策、类型契约、目标路径与证据绑定。
- 安装 `PyYAML` 后，`validate_body_template.py` 与 `build_graph.py` 的依赖已满足；Hook 仍未启用，`tests/` 仍为空。
- 《世界设计史 I》摄入包机械门禁 PASS（当时含 WARN：`semantic_acceptance` 为 null、包状态仍 `running`）；这两项随后已补齐。

### 2026-12-05 · 语义验收与首批写回

- 六组只读代理逐文件复读，语义验收状态 `accepted_with_findings`：46 项遗漏、17 项误述、1 项图注错配、6 个需修正候选；验收边界为「未重开彩图、未做外文 OCR 与外部史实核验」。报告见 `03-processing/2026-margolin-world-design-history-i/semantic-acceptance-findings.md`。
- 批次 A/B/C 与重叠批写回：新增 22 张卡（17 term + 5 person），更新 3 张既有卡，13 项 relation 候选已 approved 但待写入口；40 项重复已解析、8 项 provenance 补充。
- manifest 状态由 `running` 转 `completed`；`semantic_acceptance` 已记录（reviewer: `claude-code-my-agent-fc-6-readers`）。
- 候选账本 4834 项：applied 33、pending 4723、blocked 32、deferred 3、duplicate_skipped 43。

### 2026-12-05 · Batch D（第2章 term 写回，WorkBuddy 接替）

- 逐条读 `02-sources/full2/full2.md` 验证 Q1，6 项 novel term 候选写回：`trm-0052`（叙利亚紫）、`trm-0053`（北闪米特字母）、`trm-0054`（婆罗米字母）、`trm-0055`（木制头靠）、`trm-0056`（印度河流域印模）、`trm-0057`（印章上的标记）。保持 source_backed_only，未作外部核验、未改受保护文件。
- label 门禁发现 5 张卡标签非引文逐字子串，按来源逐字形式修正（未放宽门禁）；`trm-0056` 增补图注为第二条 provenance。
- 门禁：body PASS（76 卡，4 既有 WARN）、processing PASS（ok=18）、guard 在正确门禁态 6/6 ALLOW、graph 76 节点。
- 流程偏差：写回脚本先落卡后跑 guard（guard 是写前门禁）。已用内存重建正确门禁态调用 guard 自身 `check_apply`，6/6 ALLOW；后续批次须先 guard 后写回。详见 `06-runtime/automation/wdhi-2026-12-05/batch-D.md`。
- 计数更新为：applied 39、pending 4717、blocked 32、deferred 3、duplicate_skipped 43。
- 残留在途：blocked 32（civilization 字段未定义、term_kind 缺值、polity/architecture/procedure 必填不可满足）与 relation 13（库内无 relation writer / `relation-index.yml` / `relations` 字段），均需用户裁决后方可推进。
- 已完成批次备份于 `06-runtime/automation/wdhi-2026-12-05/backup-{A,B,C}.tar.gz`。

### 2026-12-05 · Batch E（第2章 person 写回，WorkBuddy 接替）

- 严格执行「先 guard 后写回」：先备份、置 5 项 decision=approved（state 仍 pending）并重算 ledger 哈希，guard 逐项检查 5/5 ALLOW 后才落卡。
- 逐条读 `02-sources/full2/full2.md` 验证 Q1，5 项 novel person 候选写回：`per-0012`（阿希雷姆）、`per-0013`（赫特弗瑞丝）、`per-0014`（胡夫）、`per-0015`（莎拉·艾兰）、`per-0016`（秦始皇）。保留来源限定（石棺两说并存、生卒不推定、书目署名线索等），source_backed_only，未作外部核验。
- body template 门禁发现 3 张卡 summary 末尾「依据：行 N」格式不合规，按规则修正（正文含其他行号、末尾只留主行号），未放宽门禁。
- 门禁：body PASS（81 卡，4 既有 WARN）、processing PASS（ok=18）、graph 81 节点；写前 guard 5/5 ALLOW。详见 `06-runtime/automation/wdhi-2026-12-05/batch-E.md`。
- 计数更新为：applied 44、pending 4712、blocked 32、deferred 3、duplicate_skipped 43。
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-E-pre-ch2-persons.tar.gz`。

### 2026-12-05 · Batch F（第2章 place 写回，WorkBuddy 接替）

- 严格执行「先 guard 后写回」：备份 → 6 项 decision=approved（state 仍 pending）→ 重算 ledger 哈希 → guard 逐项 6/6 ALLOW → 落卡。
- 逐条读 `02-sources/full2/full2.md` 验证 Q1，6 项 novel place 候选写回：`plc-0005`（美索不达米亚）、`plc-0006`（新月沃地）、`plc-0007`（比布鲁斯）、`plc-0008`（哈拉帕）、`plc-0009`（半坡）、`plc-0010`（二里头文化遗址）。保留来源限定（区域≠政体、城市≠考古文化、早期汉字说受质疑等），source_backed_only，未作外部核验。
- `plc-0010` label 采用源文逐字形式「二里头文化遗址」（候选原名「二里头遗址」在源文无逐字形式），未放宽 label grounding 门禁。
- 门禁：body PASS（87 卡，4 既有 WARN）、processing PASS（ok=18）、graph 87 节点；写前 guard 6/6 ALLOW。详见 `06-runtime/automation/wdhi-2026-12-05/batch-F.md`。
- 执行瑕疵：写回脚本首次运行第 6 张卡缺 `place_kind` 中断，补齐字段并改为幂等后重跑成功，最终经门禁验证无误。
- 计数更新为：applied 50、pending 4706、blocked 32、deferred 3、duplicate_skipped 43。
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-F-pre-ch2-places.tar.gz`。

### 2026-12-05 · Batch G（第2章 term 写回，WorkBuddy 接替）

- 严格执行「先 guard 后写回」：备份 → 4 项 decision=approved（state 仍 pending）→ 重算 ledger 哈希 → guard 逐项 4/4 ALLOW → 落卡。
- 18 项 remaining novel term 中避开考古学文化类（blocked 的 term_kind 缺值区）与无源文逐字形式的描述性标签，选 4 项：trm-0058（奥贝德碗）、trm-0059（磨光薄壁黑陶）、trm-0060（饕餮）、trm-0061（古文（古代图形文字））。保留来源限定（饕餮称谓年代两说、Tell Abr 不作出版物解），source_backed_only。
- 三项 label 改为源文逐字形式（磨光薄壁黑陶 / 饕餮 / 古文（古代图形文字）），未放宽 label grounding 门禁。
- 门禁：body PASS（91 卡，4 既有 WARN）、processing PASS（ok=18）、graph 91 节点；写前 guard 4/4 ALLOW。详见 `06-runtime/automation/wdhi-2026-12-05/batch-G.md`。
- 执行瑕疵：初稿 4 张 term 卡误加 `summary` 字段（term 契约规定 definition 是唯一叙述出口），被 field_boundary 门禁拦下；已将依据行号并入 definition、删去 summary，模板已修正。
- 计数更新为：applied 54、pending 4702、blocked 32、deferred 3、duplicate_skipped 43。
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-G-pre-ch2-terms.tar.gz`。

### 2026-12-05 · Batch H（半自动流水线试点，WorkBuddy）

- 用户决策「换成能跑完的机制」后启用新流水线：`pipeline/prepare_batch.py`（只读定位源文逐字引文）→ Agent 逐条语义裁决写 `decisions-H.jsonl` → `pipeline/apply_decisions.py`（校验引文 → 置 approved+pending → 重算哈希 → guard 逐项 ALLOW → 幂等落卡 → 同步账本/门禁/报告）。遵守系统红线：脚本不替代 Agent 语义裁决、不自动创建 KU。
- 队列首批 12 项：7 项 applied（4 person：per-0017—0020；3 institution：ins-0001—0003），5 项因契约障碍未落卡。
- **新暴露的契约堵点**：4 项 publication 必填 `work_ref`（→ wrk-）但库内无 work 卡，且 label 无源文逐字形式 → blocked；1 项 undetermined → deferred。队列后续约 965 publication / 76 architecture / 47 polity 存在同类必填障碍，规模化前须先处理。
- 门禁：guard 7/7 ALLOW、body PASS（98 卡，0 FAIL）、processing PASS（ok=18）、graph 98 节点。
- 脚本调试中多次失败（ROOT 层级、目录不存在、缺 import re、summary 正则、guard 前状态不一致、幂等断言），已从 backup-H 恢复后重构（抽出 `sync_counts()` 统一同步），最终一次跑通。详见 `06-runtime/automation/wdhi-2026-12-05/batch-H.md`。
- 计数更新为：applied 61、pending 4690、blocked 36、deferred 4、duplicate_skipped 43。
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-H-pre-pilot.tar.gz`。

### 2026-12-05 · Batch I（work_ref 入口 / publication 类型打通，WorkBuddy）

- 用户授权「处理 work_ref 入口和 publication 类型」。诊断结论：960 项 `unit_type=publication` 候选实为**书目条目**（书名/篇名/刊名），按契约 §6.8 FRBR 边界应属 `work`（著作本身）而非 `publication`（具体版本）；系统已有 `wrk-0001`《死亡之书》等先例。堵点是**类型错配**，K1/G1 的 `work_ref` 硬约束不放宽。
- 契约改动（exact change-set 见 `contract-changeset-I.md`）：§6.10 `medium` 枚举加 `其他`（依据 `field-audit-v0.1.md` #29 的 P1 建议，本次授权即其要求的单独裁决）、K2 补 `其他` 使用边界、新增「work_ref 入口与书目条目的类型裁决」说明段；`body-template.md` 同步注释。K1/G1/单向边清单/叙述字段白名单不动。改前改后门禁一致（body 全 PASS、processing `RESULT: PASS`），零回归。
- 流水线改造：`apply_decisions.py` guard 调用追加 `--unit-type`（守卫 `effective_type = unit_type or payload_type` 设计支持的 Agent 类型裁决通道）；新增 `pipeline/build_decisions.py` 机械生成 decisions，语义裁决仍由 Agent 逐条给，不违反 `automation-risk-policy.md`。
- 试点 14 项 publication→work 重裁决（label 一律改源文逐字形式，`work_kind: 其他`）：`wrk-0007`—`wrk-0020`。guard **14/14 ALLOW**，body 0 FAIL（112 卡）、processing PASS、graph 112 节点；计数 applied 61→**75**、pending 4690→**4676**。
- 通道打通后 publication 仍余 946 项（含 111 undetermined、259 项 label 无逐字形式待逐条改）；architecture 76 / polity 47 等必填字段无目标的类型仍属待裁决堵点。详见 `06-runtime/automation/wdhi-2026-12-05/batch-I.md`。
- 备份：`backup-I-pre-contract-change.tar.gz`、`backup-I-pre-pilot.tar.gz`。全程未 commit。

### 2026-12-05 · Batch J / K（打通后连续推进，WorkBuddy）

- 按「连续自动跑、分批报告」机制连续跑两批，各 20 项 `publication`+`novel`，全部按 §6.8 重裁决为 `work`：`wrk-0021`—`wrk-0040`（J）、`wrk-0041`—`wrk-0060`（K）。
- J 处理个人附记期刊、总论词典/专著/教材、第 2 章文献综述与参考文献；K 处理第 3/4 章文献综述与著作/论文书目。两批共 8 项去括号改标、2 项无逐字 label 改英文源文形式、1 项跨行书目、1 项跨文件行号串写经脚本断言拦下后修正。
- 关键质量点：worksheet 的 stripped/exact 命中含长段落与普通词噪声，一律逐条人工核验真实书名行；原文错排（外文题名连写、两种著作中文题名连写）依原文并存不自行纠正；summary 保留来源限定、不写定论。
- 两批均 guard 20/20 ALLOW、body 0 FAIL、processing `RESULT: PASS`、graph 132 → 152 节点。计数 applied 75 → 95 → **115**，pending 4676 → 4656 → **4636**。详见 `batch-J.md`、`batch-K.md`；备份 `backup-J-pre.tar.gz`、`backup-K-pre.tar.gz`。全程未 commit。
- 剩余：publication 约 906 项（含 111 undetermined 需先复核 km_status、其余无逐字 label 须逐条改）；architecture 76 / polity 47 等必填字段无目标类型，以及 blocked 36 / relation 13，仍待裁决。

## 怎么开始用

先读：

1. `AGENTS.md` — 了解边界和优先级
2. `.agents/pipeline.md` — 了解什么事件走哪条路由
3. `.agents/guards/` — 了解什么不能自动做
4. `README.md` 当前进度 — 区分已落地的机械门禁与尚未完成的语义裁决

常用机械检查：

```bash
python scripts/validate_body_template.py
python scripts/validate_processing_package.py 03-processing/<doc-id>
python scripts/agent_guard.py classify --command "git status --porcelain"
python scripts/agent_guard.py check --package 03-processing/<doc-id> --action inspect
```

机械门禁通过不等于语义验收通过；写回前仍需 Agent 在 `manifest.semantic_acceptance` 留下真实记录。
