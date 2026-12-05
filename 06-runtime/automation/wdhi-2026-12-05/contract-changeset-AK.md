# Contract Changeset AK — Claim / Evidence 摄入契约

日期：2026-12-05
授权：用户 2026-12-05 审阅 `proposal-claim-evidence-schema.md` 后选「路线 A（推荐）」
备份：`backup-AK-contract-pre.tar.gz`（改契约前，含三个契约文件 + processing 包 + types.yaml）
状态：**已批准 · 待落地**（本文件随执行进度更新）

---

## 一、授权范围

按提案 §七，落地 C1–C4；C5 明确不改。

适用边界：**仅 `source_backed_only` 摄入包**（本项目《世界设计史 I》），不推广到跑过 verify 链路的包；不启用外部核验、不新增 KU 类型、不改 `types.yaml`。

---

## 二、改动清单

### C1 · `.agents/guards/apply-gates.md` §二 —— 补操作注记（收窄）

**复核发现**：原第 1 条已写「`statement_zh` 和 `statement_en` 均已填写（**无英文原文时，`statement_en` 可标注为翻译或留空并说明**）」。原条文已允许本项目 391 项 `statement_en: null` 的情形，**不需要新增例外**。

故 C1 由提案的「增例外」收窄为：在 §二 末尾加一条**操作注记**，明确 source_backed_only 摄入的统一写法，并强调不因留空而改变 consensus 约束：

> 操作注记（changeset AK）：`source_backed_only` 摄入包中，源文无英文原文时 `statement_en` 写 `null`，并在该条 `notes` 统一注明「源文无英文原文，本项目不外部核验」。此写法不改变第 5 条（单一来源不得标 consensus `定论`），也不得据此标 `externally_verified` 或 `verification_level: L1–L7`。

**不改**第 1–5 条正文。

### C2 · `claim-evidence-governance.md` —— 新增「intake · source_backed_only 摄入」条款

在文末新增一节，规定未跑 verify 的 claim 只写 `evidence_status: source_backed`，省略 `verification_level` / `consensus` / `confidence`，禁用 `externally_verified` / `定论`；脚本不得裁决 claim 真伪的原有禁令继续有效。

### C3 · `claim-evidence-governance.md`（同节）+ `01-domain/taxonomy-registry.md` §四 —— 把 B1b 写成正式条文

在 §四表格后加注记：evidence 记录**仅由 `verify collect` 产生**；intake 阶段抽取的「来源线索」写入 `04-knowledge/quality/source-lead-log.jsonl` 或并入既有卡 `provenance`，**不写 evidence 记录**，不新增 evidence 类型。理由引 `migrations/2026-12-03-b1b-evidence-ref-decision.md`。

### C4 · 新增 `.agents/skills/01-intake/ingest/references/claim-registry-schema.md`

定义 `claim-registry.yml` 的字段表、`claim_type` 6 值判定口径、`source-lead-log.jsonl` 行结构、禁用清单、写入与幂等规则。这是提案 §五 / §六的权威落地版本。

### C5 · 明确不改（零回归保障）

| 文件 | 理由 |
|---|---|
| `04-knowledge/types.yaml` | B1b：13 类不新增 claim / evidence 类型 |
| `knowledge-unit-field-contract.md` | claim 不是 KU，契约 §0 已写明，无需改 |
| `body-template.md` | 只约束 unit 正文，不涉及 quality/ |
| `scripts/validate_body_template.py` | 只扫类型目录，不扫 quality/ |
| `scripts/validate_processing_package.py` | `CANDIDATE_TYPES` 已含 claim/evidence |
| `scripts/agent_guard.py` | `check_apply` 已原生支持 claim/evidence 分支；`quality/` 非 protected |
| `scripts/build_graph.py` | 不读 claim/evidence |

---

## 三、配套新建文件（非契约改动）

| 文件 | 用途 |
|---|---|
| `04-knowledge/quality/claim-registry.yml` | 权威索引层，claim 登记表（AK-0 建头，AK-1…AK-4 全量重建填充） |
| `04-knowledge/quality/source-lead-log.jsonl` | 来源线索留痕（AK-4 出现第一条记录时创建，不预建空账本） |
| `pipeline/adj_claims.py` | 从账本生成 claim_type **提案**（脚本仅出线索，不作裁决） |
| `pipeline/apply_claims.py` | 按 Agent 逐条确认的 overrides 机械渲染 / 写回 / 跑门禁 |

---

## 四、语义裁决边界（不可机械替代）

- `claim_type` 归 6 值受控词表，**由 Agent 逐条语义裁决**；脚本只按句式给建议，建议值不具裁决效力。
- 遵循 `claim-evidence-governance.md`「脚本不得裁决 claim 真伪」与 `apply-gates.md` §一 第 6 条「Agent 已完成语义阅读与类型裁决；机械覆盖检查不能替代该判断」。
- 沿用已授权的「提案+审阅，每批 100」：脚本出提案 → Agent 逐条确认 / 改判（overrides 只写偏离项）→ 脚本落卡。

---

## 五、验证

- 改契约后跑三道门禁，确认 `body FAIL 0` / `processing PASS (ok=18)` / `graph 3423`，与 AK 前一致 → 零回归。
- 每批写回前先备份，写回后跑 guard + 三道门禁 + manifest/summary 计数同步。
- 全程不 commit / 不 push。

---

## 六、执行进度

| 阶段 | 状态 |
|---|---|
| AK-0 备份 + changeset + 契约改动 + schema + registry 头 + 零回归验证 | 完成 |
| AK-1 claim 100 | 完成（guard 100/100 ALLOW） |
| AK-2 claim 100 | 完成（累积 200） |
| AK-3 claim 100 | 完成（累积 300） |
| AK-4 claim 91（含 1 potential_duplicate 判非重复）+ evidence 20 | 完成（累积 411） |
| 收尾 门禁 / 报告 / MEMORY | 完成 |

## 七、验收结果（2026-12-05）

`pipeline/verify_AK.py`：**28 OK / 0 FAIL**。

- `claim-registry.yml`：`claim_count=391`、`claim_id` 唯一且格式 `clm-NNNN`、6 值受控、`evidence_status` 全 `source_backed`、`statement_en` 全 `null`、禁用清单零命中、`statement_zh` 与账本逐条一致（0 处不符）、每条有 `source.doc_id` 与 `provenance.paraphrase`。
- `source-lead-log.jsonl`：20 行、`lead_id` 唯一、`kind` 合法、notice 固定、无验证字段。
- 账本：411 项全部 `state=applied` / `decision.status=approved`；manifest 与 summary.md 计数一致（pending 834 / dup 44 / deferred 123 / blocked 36 / applied 3797）。
- 三道门禁：body FAIL 0 / processing `PASS (ok=18)` / graph 3423 卡、边 14（未变）。
- 契约 C1–C4 全部落地，C5 未改文件。

**里程碑**：全库 `novel` 候选归零（unit 十类 + claim 390 + evidence 20 全部处理完毕）。
剩余 pending 834 = undetermined 624 / potential_duplicate 194 / existing_target 16；blocked 36 / deferred 123 未动。
