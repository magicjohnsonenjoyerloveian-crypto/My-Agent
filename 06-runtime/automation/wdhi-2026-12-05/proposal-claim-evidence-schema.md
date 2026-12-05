# Claim / Evidence Schema 提案（待审阅 · 未生效）

日期：2026-12-05
状态：**提案**。不修改任何权威契约文件、不写回账本、不建卡、不 commit / push。
范围：pending 中 `claim` 391 项、`evidence` 428 项（其中 novel 410 项）。`relation` 13 项另见附录，不需新提案。

---

## 一、结论摘要（先看这一段）

调研推翻了此前「claim / evidence 完全没有契约」的判断，实际情况分两层：

1. **系统层面早有设计**：`claim` 与 `evidence` 明确**不是 Knowledge Unit**，正确载体是 `04-knowledge/quality/` 下的权威索引与 verify 证据包；claim 有 6 类受控词表、evidence 有完整 Envelope、写入有 Claim Gate 与 Evidence Gate。
2. **本项目层面确实缺三样**：`04-knowledge/quality/` 只有 `.gitkeep`；`claim-registry.yml` 没有具体字段 schema；`verify_apply_evidence.py` / `evidence_batch_runner.py` 脚本不存在，verify 链路从未跑过。

由此产生一个必须让用户裁决的核心冲突：

> 账本里 410 项 novel 的 `claim` / `evidence`，语义上是**源文命题与出处线索的中文转述**（`quote` 全为 null、`statement_en` 全为 null、带 UNC 疑点说明），
> 而系统设计里的 claim 是**待外部核验的断言**、evidence 是**verify 流程产出的外部证据包**。
> 本项目边界是 `source_backed_only`、不外部核验 —— 两者不能直接等同。

**推荐路线 A**：把 claim 落到系统指定的 `quality/claim-registry.yml`，但以「源文命题留痕、未核验」的状态写入；evidence 不伪造 verify 语义，改记轻量来源线索台账。配套出一份 changeset（3 条例外 + 1 份字段 schema + claim_type 判定口径），沿用已授权的「提案+审阅，每批 100」机制跑 4 批。

---

## 二、系统既有定位（权威文档链，彼此一致，无冲突）

| 文档 | 条文 | 结论 |
|---|---|---|
| `knowledge-unit-field-contract.md` §0 | 「structure node、claim 和 Cluster **不使用 unit 类型**」 | claim 不是 KU |
| `04-knowledge/README.md` | 「`quality/` — 断言与证据（claim / evidence）」「`claim` 不是 knowledge unit；不要把它放进 `units/`」 | 载体是 quality/ |
| `01-domain/taxonomy-registry.md` §四 | `claim` → `04-knowledge/quality/claim-registry.yml`（YAML）；`evidence` → `04-knowledge/quality/`（JSON）；`source` 嵌入 | 载体名与格式已定 |
| `index-layering-contract.md` §二 | `quality/claim-registry.yml` / `relation-index.yml` 属**权威索引层** | 落点属知识权威层 |
| `claim-evidence-governance.md` | claim 6 类词表；Evidence Envelope；`evidence_status` 5 值；`verification_level` L1–L7；写回链 `collect -> evidence JSONL -> risk route -> dry-run -> atomic apply`；**脚本不得裁决 claim 真伪** | 字段与流程已有 |
| `apply-gates.md` §二 / §四 | Claim 入库 5 条、Evidence Apply 4 条 | 写入门禁已有 |
| `distillation-system-contract.md` | 「把 structure node 或 claim 建成 KU」列为禁止项 | 不得建卡 |
| `migrations/2026-12-03-b1b-evidence-ref-decision.md` | 「**13 类不新增 evidence 类型**」；「证据是『某文献某行的断言』，天然不是库里的一张卡；用 ref 去指本身就是设计错位」 | 已明确否决「加类型」解法 |
| `.agents/pipeline.md` L71 | claim 写回需「claim/evidence 治理规则下的**已批准 exact change-set**」 | 本次先出提案完全合制 |

**B1b 裁决是本提案的硬约束**：不能靠「在 types.yaml 加一个 evidence/claim 类型」来清空队列。

---

## 三、机械设施盘点（比预想完备）

| 设施 | 现状 | 是否需改 |
|---|---|---|
| `agent_guard.py check_apply` | **已原生支持** `candidate_type in {"claim","evidence"}` 分支，只走 `check_target(target, None)` | 无需改 |
| `check_target(target, None)` | 只要求：显式 `--target`、路径在 `04-knowledge/` 下、不碰 `PROTECTED_PATHS`；**不要求 `.yaml` 后缀、不要求前缀**（`type_info=None`） | 无需改 |
| `PROTECTED_PATHS` | `02-sources/`、`_quarantine/`、`body-template.md`、`knowledge-unit-field-contract.md`、`00-naming-and-envelope.md`、`types.yaml` —— **`quality/` 不在其中** | 放行 |
| `validate_processing_package.py` | `CANDIDATE_TYPES = {unit, claim, evidence, relation, structure}` 已允许；`CLOSED_STATES` 5 值；`KM_STATUSES` 5 值 | 无需改 |
| `validate_body_template.py` | 只扫各类型目录下的 unit 卡，不扫 `quality/` | 不受影响 |
| `build_graph.py` | 只读 unit 卡的 ref 字段建边（`SKIP_KEYS` 含 evidence_ref / provenance），不读 claim / evidence | 不受影响 |
| `04-knowledge/quality/` | 仅 `.gitkeep`，`claim-registry.yml` 不存在 | **需新建** |
| `verify_apply_evidence.py` / `evidence_batch_runner.py` | **脚本不存在** | verify 链路不可用 |
| `claim-registry.yml` 字段 schema | 治理契约只给了 `claim_type` 枚举与 evidence Envelope，**没有 claim 条目本身的字段表** | **需定义**（本提案 §五） |

guard 还有三条前置条件需要注意：`decision.status == 'approved'`、`state == 'pending'`、`km_status not in BLOCKED_KM`（`{undetermined, potential_conflict}`）。这直接决定哪些项能机械写回，见 §八。

---

## 四、语义冲突诊断：账本 410 项 ≠ 系统 claim / evidence

### 4.1 claim 391 项（novel 390 / potential_duplicate 1）

- `payload` 键完全一致：`label` / `source_block_refs` / `semantic_unit_refs` / `provenance` / `knowledge_match` / `uncertainty` / `statement_zh` / `statement_en`
- **`provenance[0].quote` 391 项全为 null**，只有 `paraphrase`；**`statement_en` 391 项全为 null**
- `statement_zh` 是中文命题句，如「李砚祖认为 20 世纪 80 年代中国设计教育的思想争论中，工艺美术与现代设计既被对立，也被理解为生产方式变化中的延续。」
- `uncertainty` 是逐条的 UNC 疑点说明（371 项 1 条 / 19 项 2 条 / 1 项 3 条），如「不据『普遍性/少数』生成数量」
- `source_block_refs` 主要 1 个（360 项）

即：这是**原文观点的中文转述 + 疑点留痕**，不是带 `claim_scope` / `match_quality` / `verified_fields` 的待验证断言。抽样观察以解释性、综合性、史学性命题为主（`factual_claim` 亦有），但**具体分类须逐条语义裁决，脚本只出提案**。

### 4.2 evidence 428 项（novel 20 / potential_duplicate 188 / undetermined 220）

20 项 novel 全列后可见，它们是「XX 的来源证据 / 来源线索 / 书目综述」：

- 「希腊字体学会网站引文」「《费加罗报》宣言图版与《诗歌号》封面的来源证据」
- 「第 18 章综合与达达书目的来源线索」「第 19 章书目与网络资料来源线索」
- 「高更木刻与『桥』派手刻字体用于书籍、广告和期刊封面的来源证据」

全部**没有** `platform` / `url`（仅个别提及访问日期）/ `source_authority` / `match_quality` / `match_score` / `verified_fields` —— 不是治理契约定义的 Evidence Envelope。写成 verify 证据包会**伪造验证语义**（`apply-gates.md` §四第 2、3 条直接不满足）。

### 4.3 与 semantic-acceptance-findings 的呼应

`semantic-acceptance-findings.md` 多处记录「无 unit/claim/evidence 候选」「claim 正文无此内容」「仅见 claim 0251 的 UNC」，说明验收层确实把 claim 当作「原文论断的承载体」检查过。所以这 390 条**不是垃圾数据**，有入库价值；但也说明它们承担的是「命题留痕」，不是「待核验断言」。

---

## 五、Claim Schema 设计（路线 A）

### 5.1 载体

`04-knowledge/quality/claim-registry.yml`（单文件，YAML），严格沿用 `taxonomy-registry.md` 指定的路径与格式。文件头写明：

```yaml
version: 1
authority: source-backed claim log (intake stage)
notice: "本登记表为源文命题留痕，未经外部核验，不构成已验证断言。verify 链路未启用。"
claim_count: 390
```

**待裁决子项**：390 条写单文件 vs 拆 `quality/claims/clm-*.yaml` + 索引。建议**保持单文件**，用「逐批 append 审阅、全量重建生成」的方式机械维护 —— 既符合登记名，又兼容分批审阅与幂等。

### 5.2 字段表

| 层 | 字段 | 必填 | 取值 / 来源 |
|---|---|---|---|
| 标识 | `claim_id` | 是 | `clm-{seq:04d}`，稳定不复用（**不用 `ku-`，也不占 13 类前缀**） |
| 反查 | `candidate_id` | 是 | 账本原 id |
| 分类 | `claim_type` | 是 | 6 值受控词表（§5.3） |
| 分类 | `scope` | 否 | `claim_scope` 枚举（治理契约），由 claim_type 映射 |
| 命题 | `statement_zh` | 是 | 账本原文照录 |
| 命题 | `statement_en` | 否 | 本项目 391 项全无 → 留 `null` + `notes` 说明（changeset C1） |
| 来源 | `source.doc_id` | 是 | 由 `locator` 路径派生（`2026-margolin-world-design-history-i` 或 `fullN`） |
| 来源 | `source.locator` | 是 | 账本 `provenance[0].locator` |
| 来源 | `source.source_block_refs` / `semantic_unit_refs` | 否 | 账本原值 |
| 出处 | `provenance[]` | 是（≥1） | 五键照录；`quote: null` 合法，`paraphrase` 非 null |
| 疑点 | `uncertainty[]` | 否 | 账本原值，**不删、不改写** |
| 状态 | `evidence_status` | 是 | 固定 `source_backed`（治理契约 5 值之一） |
| 状态 | `notes` | 否 | UNC 摘要 + 「源文无英文原文，本项目不外部核验」 |
| 关联 | `supports` / `supported_by` | 否 | 按治理契约绑定规则，本项目留 `[]` |

**本项目禁用**（写即视为伪造）：
`consensus: 定论`、`confidence: 高`、`verification_level: L1–L7`、`evidence_status: externally_verified`、`match_score` / `verified_fields`，以及把 claim 写进 `04-knowledge/units/` 或任何类型目录。

### 5.3 `claim_type` 6 值判定口径（提案新增说明，不改枚举）

| 值 | 判据 | 典型标记词 |
|---|---|---|
| `factual_claim` | 材料直书、可核对的具体事实（年代、数量、归属、事件） | 「于 X 年」「共 N 件」「由 X 制作」 |
| `interpretive_claim` | 作者对现象的解释 / 因果 / 意图 | 「因为…所以」「把…理解为」「意味着」 |
| `synthetic_claim` | 跨段 / 跨章的概括、趋势、比较 | 「总体上」「从…到…」「与…不同」 |
| `evaluative_claim` | 含价值判断 | 「最重要」「杰出的」「失败的」 |
| `contested_claim` | 材料明示学界分歧 / 存疑 | 「有争议」「尚待考」「一说」 |
| `historiographic_claim` | 关于学科史、编史方法、史料 / 研究状况 | 「设计史的边界」「研究者认为」 |

UNC 疑点不参与分类，只进 `uncertainty[]`；单一来源不因「表述肯定」升为 `factual_claim` 的确定状态。

### 5.4 实例（cand-wdhi-0056）

```yaml
claims:
  - claim_id: clm-0001
    candidate_id: cand-wdhi-0056
    claim_type: historiographic_claim
    scope: historiographic_claim
    statement_zh: "李砚祖认为20世纪80年代中国设计教育的思想争论中，工艺美术与现代设计既被对立，也被理解为生产方式变化中的延续。"
    statement_en: null
    source:
      doc_id: "2026-margolin-world-design-history-i"
      locator: "02-sources/2026-margolin-world-design-history-i/主编序作者序/full.md:L1-L4"
      source_block_refs: [b0015]
      semantic_unit_refs: [su0015]
    provenance:
      - citation: "2026-margolin-world-design-history-i"
        locator: "02-sources/2026-margolin-world-design-history-i/主编序作者序/full.md:L1-L4"
        quote: null
        paraphrase: "李砚祖认为20世纪80年代中国设计教育的思想争论中，工艺美术与现代设计既被对立，也被理解为生产方式变化中的延续。"
        evidence_ref: null
    uncertainty:
      - "主编序作者的历史概括；不据“普遍性/少数”生成数量。"
    evidence_status: source_backed
    notes: "源文无英文原文，本项目不外部核验；观点归属为李砚祖。"
```

---

## 六、Evidence 处置设计（路线 A）

### 6.1 不写 verify evidence 的三条理由

1. `apply-gates.md` §四要求 collect 完成、Agent 审核或 L1 风险分级、`match_quality != none` —— 20 项全不满足。
2. `verify_apply_evidence.py` / `evidence_batch_runner.py` 脚本不存在，链路不可执行。
3. B1b 已裁「不新增 evidence 类型；证据天然不是库里的一张卡」。

### 6.2 20 项 novel：轻量来源线索台账

新建 `04-knowledge/quality/source-lead-log.jsonl`（JSONL，与 `taxonomy-registry.md`「evidence → quality/ JSON」同层，但**显式不叫 evidence**，避免污染验证语义）。每行：

```json
{"lead_id":"sll-0001","candidate_id":"cand-wdhi-2209","kind":"bibliographic_hint","statement_zh":"综述对维多利亚设计研究的评价以及原著质量、批评方向的描述仅为马戈林的文献介绍。","locator":"02-sources/.../full9.md:L...","related_unit_refs":[],"uncertainty":["..."],"notice":"源文出处线索留痕，非 verify 证据包；未跑外部核验。","state":"applied"}
```

`kind` 复用 `claim_scope` 中的 `bibliographic_hint` / `source_claim` / `basic_fact` 三值；`related_unit_refs` 能定位到已建卡时填 id，不能则留 `[]`（**不编造**）。账本 `target_ref` 指向该 log 文件。

### 6.3 408 项非 novel 的边界（本提案不处理）

- `potential_duplicate` 188 项：不在 `BLOCKED_KM`，可走 guard，但须逐条查重后才能裁决。
- `undetermined` 220 项：**在 `BLOCKED_KM` 里，guard 会直接 DENY**，必须先做 km 复核改状态或走 `deferred`（不写卡）。
- 这 408 项归入后续「undetermined / potential_duplicate 复核轮」，与本提案的 410 项 novel 分开。

---

## 七、Changeset 草案（批准后才落地，做法同 AJ / AJ-2）

| 编号 | 目标文件 | 改动 |
|---|---|---|
| C1 | `.agents/guards/apply-gates.md` §二 第 1 条 | 增例外：源文无英文原文时 `statement_en` 可留 `null`，须在 `notes` 注明「源文无英文原文，本项目不外部核验」；不改变「不得标 consensus 定论」 |
| C2 | `claim-evidence-governance.md` | 增「intake · source_backed_only 摄入」条款：未跑 verify 的 claim 只写 `evidence_status: source_backed`，省略 `verification_level` / `consensus` / `confidence`，不得标 `externally_verified` 或「定论」 |
| C3 | `claim-evidence-governance.md` + `taxonomy-registry.md` §四 | 把 B1b 写成正式条文：evidence 记录仅由 `verify collect` 产生；intake 阶段抽取的「来源线索」写入 `source-lead-log.jsonl` 或并入既有卡 `provenance`，不写 evidence 记录 |
| C4 | 新增 `claim-registry-schema.md` | §五字段表 + `claim_type` 判定口径（先落 `06-runtime/.../`，批准后拷入 references） |
| C5 | 不改 | `types.yaml` / `knowledge-unit-field-contract.md` / `validate_*.py` / `build_graph.py` —— 均无需改动（§三已验证） |

配套：`contract-changeset-AK.md`（变更记录）+ `backup-AK-contract-pre.tar.gz`（改契约前备份），沿用既有流程。

---

## 八、门禁影响评估（逐条）

| 门禁 | 影响 | 说明 |
|---|---|---|
| `agent_guard --action apply` | **无需改** | claim/evidence 分支已存在；`--target 04-knowledge/quality/claim-registry.yml` 与 `.../source-lead-log.jsonl` 均通过 `check_target(target, None)`；`quality/` 非 protected |
| guard 前置 `decision.status` | **需置 approved** | 与既有批次一致，写回前由 decisions 文件带出 |
| guard 前置 `km_status` | **408 项受阻** | 220 `undetermined` 在 `BLOCKED_KM` → DENY；188 `potential_duplicate` + 390 `novel` + 1 `potential_duplicate` 可过 |
| `validate_processing_package.py` | 无需改 | 18 项检查中 `candidate_type values` / `knowledge_match.status values` / `candidate_counts` 三项会随写回更新计数，格式已兼容 |
| `validate_body_template.py` | 不受影响 | 不扫 `quality/` |
| `build_graph.py` | 不受影响 | 不读 claim/evidence，graph 边数保持 14 |
| `manifest.json` / `summary.md` 计数 | 需同步 | 沿用 `sync_counts()`，写回前后各一次 |

---

## 九、三条路线与推荐

| | **A（推荐）** | B | C |
|---|---|---|---|
| claim 载体 | `quality/claim-registry.yml`（系统指定权威层） | 新建 `quality/source-claim-log.jsonl`（纯命题留痕） | 不落文件 |
| evidence 载体 | `quality/source-lead-log.jsonl`（显式非 verify） | 同 A | 不落文件 |
| 契约改动 | changeset C1–C4（3 条例外 + 1 份 schema） | 零改动 | 零改动 |
| claim_type 逐条裁决 | 需要，390 条分 4 批（提案+审阅 100） | 不需要 | 不需要 |
| 账本 410 项 | 全部闭合为 applied / duplicate_skipped | 全部闭合 | 全部标 `deferred` |
| 符合「全部文献入库」 | ✅ | ✅ | ❌（挂起，不是入库） |
| 未来 lint / verify 兼容 | ✅ 落在登记的权威索引 | ⚠️ 另造载体，需二次迁移 | ✅（无内容） |
| 主要风险 | 中：改契约 + 390 条语义分类 | 低：偏离 taxonomy 指定载体名 | 最低：违背项目目标 |

**推荐 A 的理由**：只有 A 既真正「入库」（满足用户清空队列、全部文献入库的目标），又落在系统已登记的权威索引位置，不违背 B1b 与「claim 不是 KU」的既有裁决；成本集中在「390 条 claim_type 语义分类 + 一份 changeset」，正好可用已授权的提案+审阅机制分批消化。B 快但留下二次迁移债；C 与项目目标相悖。

---

## 十、分批执行计划（若批准 A）

| 批 | 内容 | 产出 |
|---|---|---|
| AK-0 | 出 `contract-changeset-AK.md` + 备份 + 改 C1–C4；新建 `claim-registry.yml` 头与 `source-lead-log.jsonl` | 契约就绪，零卡片改动 |
| AK-1 | claim 100 条：`claim_type` 提案 → 逐条审阅 → overrides → 写回 | `adj-AK1` / `decisions-AK1` |
| AK-2 | claim 100 条 | 同上 |
| AK-3 | claim 100 条 | 同上 |
| AK-4 | claim 90 条 + claim 1 项 potential_duplicate 裁决 + evidence 20 项 | 同上 |
| 收尾 | 三道门禁 + manifest/summary 同步 + `batch-AK.md` + MEMORY / 日期日志 | 报告 |

每批沿用：先备份 → `apply_decisions.py` → guard → body → processing → graph。全程不 commit / push。

---

## 十一、待用户裁决清单

1. **选哪条路线**（A / B / C）—— 推荐 A。
2. 若选 A：是否批准 changeset C1–C4（尤其 C1 `statement_en` 例外、C3 把 B1b 写成正式条文）。
3. `claim-registry.yml` 用**单文件全量重建**，还是拆 `claims/` 分目录 + 索引（推荐单文件）。
4. evidence 20 项是记入 `source-lead-log.jsonl`（推荐），还是逐条并入已建卡 `provenance`（部分项可能无对应卡）。
5. 408 项非 novel evidence 是否并入后续 undetermined 复核轮（推荐），还是本轮一并处理。

---

## 附录：relation 13 项不需要新 schema 提案

`relation` 已有完整契约链：`relation-types.yml`（受控词表 + inverse 映射）、`relation-governance.md`（状态边界与类型化写回）、`index-layering-contract.md`（`relation-index.yml` 权威索引）、`apply-gates.md` §三。
13 项 `relation` 候选的 `decision.status` **已是 `approved`**，`payload` 已带 `relation_type` / `source_ref` / `target_ref` / `evidence_ref` / `inverse_relation_type`，端点均为既有卡。
缺的只是 **relation apply 入口**（`build_decisions` / `apply_decisions` 目前只处理 unit），不是 schema。建议在 unit 通道彻底收口后单开一轮「relation apply 入口」实现，无需 changeset。
