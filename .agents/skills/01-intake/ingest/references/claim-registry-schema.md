# Claim Registry 字段与存储契约（changeset AK）

日期：2026-12-05
依据：`claim-evidence-governance.md`、`apply-gates.md` §二、`01-domain/taxonomy-registry.md` §四、`index-layering-contract.md` §二、`migrations/2026-12-03-b1b-evidence-ref-decision.md`。
适用范围：`source_backed_only` 摄入包（未启用 verify 链路）。

> `claim` 不是 Knowledge Unit，不进入 `04-knowledge/units/` 或任何类型目录；不占 13 类前缀。
> `evidence` 记录仅由 `verify collect` 产生；intake 阶段的「来源线索」另记 `source-lead-log.jsonl`。

---

## 一、载体

| 元素 | 路径 | 格式 |
|---|---|---|
| claim 登记表 | `04-knowledge/quality/claim-registry.yml` | 单文件 YAML（权威索引层） |
| 来源线索台账 | `04-knowledge/quality/source-lead-log.jsonl` | JSONL，一行一条 |

`claim-registry.yml` 采用**单文件全量重建**：每批审阅后由脚本按「已确认条目全集」重写整个文件，保证幂等；不采用逐行 append，避免分批写回产生重复或半行。`source-lead-log.jsonl` 只在出现第一条记录时创建，不预建空账本。

文件头固定（`claim_count` 必须始终等于 `claims[]` 实际长度，AK-0 为 0，随每批全量重建更新）：

```yaml
version: 1
authority: source-backed claim log (intake stage)
notice: "本登记表为源文命题留痕，未经外部核验，不构成已验证断言。verify 链路未启用。"
claim_count: 0
claims: []
```

---

## 二、claim 条目字段表

| 层 | 字段 | 必填 | 取值 / 来源 |
|---|---|---|---|
| 标识 | `claim_id` | 是 | `clm-{seq:04d}`，稳定不复用，不与其他类型前缀冲突 |
| 反查 | `candidate_id` | 是 | 账本原 id，保证可反查 candidate / decision / apply |
| 分类 | `claim_type` | 是 | 6 值受控词表（§三），**Agent 逐条语义裁决** |
| 分类 | `scope` | 否 | `claim_scope` 枚举，由 `claim_type` 映射 |
| 命题 | `statement_zh` | 是 | 账本 `payload.statement_zh` 照录，不改写 |
| 命题 | `statement_en` | 否 | 源文无英文原文时写 `null` + `notes` 说明（C1） |
| 来源 | `source.doc_id` | 是 | 由 `locator` 路径派生真实目录 id |
| 来源 | `source.locator` | 是 | 账本 `provenance[0].locator` |
| 来源 | `source.source_block_refs` / `semantic_unit_refs` | 否 | 账本原值 |
| 出处 | `provenance[]` | 是（≥1） | 五键 `citation / locator / quote / paraphrase / evidence_ref`；`quote: null` 合法，`paraphrase` 非 null |
| 疑点 | `uncertainty[]` | 否 | 账本原值，**不删、不改写、不合并** |
| 状态 | `evidence_status` | 是 | 固定 `source_backed`（治理契约 5 值之一） |
| 状态 | `notes` | 否 | UNC 摘要；无英文原文时加「源文无英文原文，本项目不外部核验」 |
| 关联 | `supports` / `supported_by` | 否 | 按治理契约绑定规则；本包留 `[]` |

### 禁用清单（写即视为伪造验证状态）

- `consensus: 定论`、`confidence: 高`（自动晋级）
- `verification_level: L1`–`L7`（verify 链路未跑）
- `evidence_status: externally_verified` / `partially_verified`
- `match_quality` / `match_score` / `verified_fields` / `platform` / `url` 等 Evidence Envelope 字段
- 把 claim 写进任何 unit 类型目录，或写成 `.md` 卡片
- `claim_id` 使用 `ku-` / `arc-` / `bld-` 或 13 类已有前缀

### 三态

沿用契约 §十：字段省略 = 未处理；`null` = 已核材料未载；`[]` = 已核明示无。`statement_en: null` 属「已核，源文未载英文原文」，须配 `notes`。

---

## 三、`claim_type` 6 值受控词表与判定口径

词表来自 `claim-evidence-governance.md`，**本契约不增不减**。判定口径如下，供 Agent 逐条裁决：

| 值 | 判据 | 典型标记 |
|---|---|---|
| `factual_claim` | 材料直书、可核对的具体事实（年代、数量、归属、事件、制度） | 「于 X 年」「共 N 件」「由 X 制作」「首次出版」 |
| `interpretive_claim` | 作者对现象的解释 / 因果 / 意图 / 理解方式 | 「因为…所以」「把…理解为」「意味着」「源于」 |
| `synthetic_claim` | 跨段 / 跨章的概括、趋势、比较、并列 | 「总体上」「从…到…」「与…不同」「既…也…」 |
| `evaluative_claim` | 含价值判断或优劣评定 | 「最重要」「杰出的」「失败的」「质量」 |
| `contested_claim` | 材料明示学界分歧 / 存疑 / 待考 | 「有争议」「尚待考」「一说」「可能」 |
| `historiographic_claim` | 关于学科史、编史方法、史料状况、研究史 | 「设计史的边界」「研究者认为」「文献介绍」 |

细则：

1. UNC 疑点不参与分类，只进 `uncertainty[]`；但 UNC 明示「归属为某人的历史概括」时，优先 `historiographic_claim`。
2. 单一来源、表述肯定，不自动升为 `factual_claim` 的「确定」状态；`factual_claim` 只描述命题形态，不是验证结论。
3. 一条同时具备多类特征时，取**主导言语行为**：作者在下判断 → `interpretive`；在综述研究状况 → `historiographic`；在跨章归纳 → `synthetic`。
4. 不得把术语、书名、人名等词条写成 claim（`apply-gates.md` §二 第 4 条）。
5. 脚本按句式产出的建议值**仅作提案线索**，最终值以 Agent 逐条裁决为准。

`scope` 映射：`factual→basic_fact`、`interpretive→interpretive_claim`、`synthetic→synthetic_claim`、`evaluative→evaluative_claim`、`contested→contested_claim`、`historiographic→historiographic_claim`。

---

## 四、实例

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

## 五、`source-lead-log.jsonl` 行结构

每行一条，**显式不是 verify 证据包**：

| 键 | 必填 | 说明 |
|---|---|---|
| `lead_id` | 是 | `sll-{seq:04d}` |
| `candidate_id` | 是 | 账本原 id |
| `kind` | 是 | `bibliographic_hint` / `source_claim` / `basic_fact`（复用 `claim_scope` 三值） |
| `statement_zh` | 是 | 账本 `statement_zh` 照录 |
| `locator` | 是 | 账本 `provenance[0].locator` |
| `related_unit_refs` | 否 | 能定位到已建卡时填 id，不能则 `[]`，**不编造** |
| `uncertainty[]` | 否 | 账本原值 |
| `notice` | 是 | 固定「源文出处线索留痕，非 verify 证据包；未跑外部核验。」 |
| `state` | 是 | `applied` |

禁用：`match_quality` / `match_score` / `verified_fields` / `platform` / `source_authority` / `verification_level`。

---

## 六、写入流程与门禁

```text
prepare（账本取数）
-> adj_claims.py 出 claim_type 提案（脚本仅线索）
-> Agent 逐条审阅 / 改判，写 overrides（只记偏离项）
-> build：合成「已确认条目全集」
-> 备份（每批写回前）
-> agent_guard --action apply --candidate-id ... --target 04-knowledge/quality/claim-registry.yml
-> apply_claims.py 全量重建 registry / 追加 lead log
-> 账本状态写回（applied / duplicate_skipped / deferred）+ decision.status=approved
-> 三道门禁 + manifest / summary 计数同步
```

- guard 的 `check_apply` 已支持 `candidate_type in {claim, evidence}`；`--target` 必须在 `04-knowledge/` 下且非 protected，`quality/` 满足条件。
- guard 前置：`state == pending`、`decision.status == approved`、`km_status not in {undetermined, potential_conflict}`。
  → `undetermined` 的 220 项 evidence **不得机械写回**，须先 km 复核或走 `deferred`。
- `validate_body_template.py` / `build_graph.py` 不读 `quality/`；`validate_processing_package.py` 的 `candidate_type values` / `candidate_counts` / `summary.md final candidate counts` 三项随写回更新。
- 每批结束跑门禁；全部结束后跑完整 closure。

---

## 七、验收

- `claim-registry.yml` 可解析为 YAML，`claim_count` 与 `claims[]` 长度一致。
- 每条 `claim_id` 唯一、`candidate_id` 可在账本反查、`claim_type` 在 6 值内、`statement_zh` 与账本一致。
- 禁用清单零命中；`evidence_status` 全为 `source_backed`。
- `source-lead-log.jsonl` 每行可解析为 JSON，`lead_id` 唯一。
- 账本中对应候选状态闭合，`manifest` / `summary` 三处计数一致。
- 三道门禁 PASS，graph 边数不因本轮变化。
