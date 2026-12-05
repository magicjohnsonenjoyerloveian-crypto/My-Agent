# Batch AK-CE — Claim / Evidence Schema 提案与落地

日期：2026-12-05
用户指令：「先开 claim 和 evidence 的 schema 提案」→ 审阅 `proposal-claim-evidence-schema.md` 后选 **路线 A（推荐）**
状态：**已完成**。全程不 commit / 不 push。

> 命名说明：`batch-AK.md` 是早期「term 收尾批」历史档案（applied 1925 时期），本批另立文件，未覆盖。
> 备份：`backup-AK-contract-pre.tar.gz`（改契约前）、`backup-AK1..AK4-pre.tar.gz`（每批写回前）。

---

## 一、调研结论：推翻此前「无契约」的判断

此前记忆写「claim/evidence 无 writer / index / 字段契约」，只对了一半。**系统层面早有完整设计**：

| 权威文档 | 结论 |
|---|---|
| `knowledge-unit-field-contract.md` §0 / `04-knowledge/README.md` / `distillation-system-contract.md` | claim **不是 KU**，禁止建卡 |
| `01-domain/taxonomy-registry.md` §四 | `claim` → `04-knowledge/quality/claim-registry.yml`（YAML）；`evidence` → `quality/`（JSON） |
| `index-layering-contract.md` §二 | `claim-registry.yml` 属**权威索引层** |
| `claim-evidence-governance.md` | claim 6 类受控词表、Evidence Envelope、`evidence_status` 5 值、`verification_level` L1–L7 |
| `apply-gates.md` §二 / §四 | Claim 入库 5 条、Evidence Apply 4 条 |
| `migrations/2026-12-03-b1b-...` | **「13 类不新增 evidence 类型」**；证据天然不是库里的一张卡 |
| `.agents/pipeline.md` L71 | claim 写回需「已批准 exact change-set」→ 本次先出提案完全合制 |

本项目缺的是三样：`quality/` 只有 `.gitkeep`；`claim-registry.yml` 无字段 schema；`verify_apply_evidence.py` / `evidence_batch_runner.py` 脚本不存在、verify 链路从未跑过。

### 核心语义冲突

账本 410 项 novel 是**源文命题与出处线索的中文转述**（`quote` 全 null、`statement_en` 全 null、带 UNC 疑点），而系统设计里的 claim 是「待外部核验的断言」、evidence 是「verify 产出的外部证据包」。本项目边界 `source_backed_only`、不外部核验 —— 直接写成 verify 证据包会**伪造验证语义**（Evidence Gate 第 2、3 条不满足）。

---

## 二、路线 A：契约改动（changeset C1–C5）

| 编号 | 文件 | 改动 |
|---|---|---|
| C1 | `.agents/guards/apply-gates.md` §二 | **复核后收窄**：原第 1 条已允许「无英文原文时 `statement_en` 留空并说明」，故只加一条操作注记统一写法（写 `null` + `notes` 说明），不改 1–5 条正文 |
| C2 | `claim-evidence-governance.md` | 新增「intake · source_backed_only 摄入」：只写 `evidence_status: source_backed`，省略 `verification_level`/`consensus`/`confidence`，禁 `externally_verified`/`定论` |
| C3 | 同上 + `01-domain/taxonomy-registry.md` §四 | 把 B1b 写成正式条文：evidence 记录仅由 `verify collect` 产生；intake 的「来源线索」写 `source-lead-log.jsonl` 或并入 `provenance`，不写 evidence 记录、不新增类型 |
| C4 | 新增 `.agents/skills/01-intake/ingest/references/claim-registry-schema.md` | 字段表、6 值判定口径、`source-lead-log.jsonl` 行结构、禁用清单、写入与幂等规则 |
| C5 | **明确不改** | `types.yaml` / `knowledge-unit-field-contract.md` / `body-template.md` / 三个校验脚本 / `build_graph.py` |

### 机械设施（零改动）

`agent_guard.py check_apply` **已原生支持** `candidate_type in {claim, evidence}` 分支，只走 `check_target(target, None)`；`quality/` 不在 `PROTECTED_PATHS`；`validate_processing_package.py` 的 `CANDIDATE_TYPES` 已含两者；body/graph 门禁不读 `quality/`。实测 `check_target` 对两个 target 均 ALLOW，完整 guard 唯一阻断是 `decision.status: pending`（写回前置 approved 即可），无 target 相关原因。

---

## 三、执行：4 批「提案+审阅，每批 100」

新建两个脚本：

- `pipeline/prepare_claims.py`：从账本取 391 claim + 20 evidence novel，出 `proposal-AK.jsonl`（含 `suggested_type` **线索**）+ 4 份审阅材料 + 4 份 id 列表。
- `pipeline/apply_claims.py`：置 approved → guard → **全量重建** `claim-registry.yml`（累积已确认全集，幂等）→ 写回账本 → sync_counts → 三道门禁。

脚本的 `suggested_type` 仅作提案线索（治理契约「脚本不得裁决 claim 真伪」）。启发式实测偏差明显：`synthetic` 191 条里大量「将 A 与 B 联系」实为解释性断言（泛词「与/从/到」误命中）；UNC 中「…属于作者评价」「…存疑」这类**元描述**污染了 `evaluative`/`contested`。故按主导言语行为逐条审阅改判，`overrides-AK-1..4.json` 共 **256 处改判**（未列入即审阅通过）。

| 批 | 项数 | 改判 | guard | 累积 claim |
|---|---|---|---|---|
| AK-1 | claim 100 | 62 | 100/100 ALLOW | 100 |
| AK-2 | claim 100 | 58 | 100/100 ALLOW | 200 |
| AK-3 | claim 100 | 66 | 100/100 ALLOW | 300 |
| AK-4 | claim 91 + evidence 20 | 70 | 91 + 20 ALLOW | 391 + 20 leads |

### 裁决口径（6 值受控词表，不增不减）

- `interpretive_claim`：「将 A 与 B 联系 / 认为 A 参与 B / 把 A 理解为 B / 以 A 说明 B」——解释、因果、意图
- `factual_claim`：平铺叙述「作者讨论/描述/叙述 X」，无解释、评价、比较、争议（最低限度兜底）
- `synthetic_claim`：真正的跨段 / 跨地区比较、并列、趋势概括
- `historiographic_claim`：编史方法、学科范围、研究状况、史料评述
- `evaluative_claim`：命句含明确评价词（赞赏/批评/突破/最出众/欠创造力）
- `contested_claim`：源文明示分歧、多说并存、「未有一致意见」、来源内部冲突
- UNC 里仅记「待核/未外核」的**本库核验缺口不判 contested**；UNC 里的「…属于作者评价」等元描述不判 evaluative

### 最终分布

| claim_type | 数 |
|---|---|
| interpretive_claim | 180 |
| factual_claim | 98 |
| synthetic_claim | 42 |
| historiographic_claim | 32 |
| evaluative_claim | 21 |
| contested_claim | 18 |
| **合计** | **391** |

`lead_kind`：`source_claim` 13 / `bibliographic_hint` 7（合计 20）。
`related_unit_refs` 全留 `[]` —— 按「不编造」原则，这 20 项是书目/图版出处线索，不强行关联到具体 unit。

### potential_duplicate 逐条查重

`cand-wdhi-2881`（新艺术的多元风格边界，`km=potential_duplicate`）：其 `km.notes` **自证「正式库无明确同实体命中」**；库内 `trm-0065 新艺术运动` 是术语卡、`per-0563 麦金托什` 是人物卡，账本 `cand-wdhi-0113/0114` 是不同命题的 claim。按「label 相同 + 同一源行 + 同一实体」的真重复判据 → **判非重复，照常 `applied`**，并把查重结论写进该条 `notes`。

---

## 四、验收（`pipeline/verify_AK.py`：28 OK / 0 FAIL）

- registry：`claim_count=391`、`claim_id` 唯一且 `clm-NNNN`、6 值受控、`evidence_status` 全 `source_backed`、`statement_en` 全 `null`、禁用清单（`consensus`/`confidence`/`verification_level`/`match_quality`/`verified_fields`/`platform`/`url`）零命中、`statement_zh` 与账本逐条一致（0 处不符）、每条有 `source.doc_id` 与 `provenance.paraphrase`。
- lead log：20 行、id 唯一、kind 合法、notice 固定、无验证字段。
- 账本：411 项全部 `applied` + `decision.status=approved`；manifest 与 summary.md 计数一致。
- 门禁：body **FAIL 0** / processing `PASS (ok=18, warn=0)` / graph **3423 卡、边 14**（未变）。

---

## 五、计数与里程碑

| | AK 前 | AK 后 |
|---|---|---|
| applied | 3386 | **3797** |
| pending | 1245 | **834** |
| blocked / deferred / dup | 36 / 123 / 44 | 36 / 123 / 44（未动） |
| 13 类知识卡 | 3423 | 3423（claim/evidence 不计入 13 类统计） |
| 新增 | — | `quality/claim-registry.yml`（391）、`quality/source-lead-log.jsonl`（20） |

**里程碑：全库 `novel` 候选归零** —— 十类 unit + claim 390 + evidence 20 全部处理完毕。

剩余 pending 834 = `undetermined` 624（unit 404 / evidence 220）+ `potential_duplicate` 194（unit 6 / evidence 188）+ `existing_target` 16（unit 3 / relation 13）。
其中 `undetermined` 220 项 evidence 在 guard 的 `BLOCKED_KM` 里，必须先 km 复核或走 deferred，不能机械写回。

---

## 六、产物清单

| 文件 | 用途 |
|---|---|
| `proposal-claim-evidence-schema.md` | 待审阅提案（用户据此选路线 A） |
| `contract-changeset-AK.md` | 契约变更记录（含验收） |
| `.agents/skills/01-intake/ingest/references/claim-registry-schema.md` | 权威字段契约（C4） |
| `04-knowledge/quality/claim-registry.yml` | claim 权威索引（391 条） |
| `04-knowledge/quality/source-lead-log.jsonl` | 来源线索台账（20 条） |
| `pipeline/prepare_claims.py` / `apply_claims.py` / `verify_AK.py` | 提案 / 写回 / 验收脚本 |
| `proposal-AK.jsonl`、`review-AK-1..4.txt`、`ids-AK-1..4.txt`、`overrides-AK-1..4.json` | 提案与逐条审阅留痕 |
| `backup-AK-contract-pre.tar.gz`、`backup-AK1..AK4-pre.tar.gz` | 备份 |
| `batch-AK-claim-evidence.md` | 本文件 |

---

## 七、下一步建议

1. **relation 13 项**：词表（`relation-types.yml`）、治理契约、`relation-index.yml` 定位、apply-gates §三 都已完备，`decision.status` 已是 `approved`，端点均为既有卡 —— **不需要新 schema 提案**，缺的只是 relation apply 入口（`build_decisions`/`apply_decisions` 目前只处理 unit）。
2. **undetermined 624 / potential_duplicate 194**：逐条 km 复核（其中 7 项 archive 误标可用 BB 同法重裁决为 work）。
3. blocked 36 / deferred 123：需单独裁决。
4. 全部收口后再由用户统一授权 commit / push。
