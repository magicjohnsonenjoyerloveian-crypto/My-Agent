# Contract Change-Set I — publication / work_ref 入口

日期：2026-12-05
授权：用户「走第 1 条，先授权处理 work_ref 入口和 publication 类型」+「请继续完成未完成的任务」
依据：契约 §十二.5「正式修订先形成 exact change-set，再跑最近邻门禁」；`01-domain/field-audit-v0.1.md` #29（P1 建议，性质「所有改动均需单独裁决后才可落」——本次用户授权即该裁决）
备份：`06-runtime/automation/wdhi-2026-12-05/backup-I-pre-contract-change.tar.gz`
基线门禁：body-template 全 PASS（98 卡 / 0 FAIL）、processing RESULT PASS (ok=18, warn=0, error=0)

## 诊断（为什么这样改，而不是放宽 work_ref）

`03-processing/.../candidate-ledger.jsonl` 中 960 项 `state=pending`、`unit_type=publication` 的候选，
实为**书目 / 文献条目**（书名、篇名、期刊名），例如「现代设计史（大卫·瑞兹曼）」「设计问题（期刊）」
「Technics and Civilization」「A Global History of Architecture」。

契约 §6.8 的 FRBR 边界：

- `work` = 著作本身（抽象文本实体）
- `publication` = 具体版本 / 刊本（某年某坊刻本、某影印本）
- 判断标准：「会不会有两个内容相同但版本不同的东西？会 → 上层 work，下层 publication」

因此这批候选的**正确类型是 `work`**，不是 `publication`。系统已有先例：
`04-knowledge/works/wrk-0001.yaml`（《死亡之书》）、`wrk-0006.yaml`（《考工记》）均为书目条目按 work 建卡，
`work_kind: 其他`、叙述出口 `summary`。

结论：堵点是**类型错配**，不是 `work_ref` 该放宽。
契约 §6.10 K1（`work_ref` 必须解析至 `wrk-`，不得用 `unresolved:` 绕过）、
G1（`work_ref` 解析失败一律 FAIL）与「建卡前提：缺对应 `wrk-` 时不建卡，候选保持 pending」是
维护 FRBR 边界与状态诚实的硬约束，**本次不放宽、不删除、不改写其结论**。

## 逐处改动（exact）

### 1. `.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md`

**1a. §6.10 字段表 `medium` 行** — 枚举加 `其他`

- 旧：`| `medium` | enum | 是 | `刻本` / `抄本` / `活字` / `石印` / `影印` / `数字` |`
- 新：`| `medium` | enum | 是 | `刻本` / `抄本` / `活字` / `石印` / `影印` / `数字` / `其他` |`
- 依据：field-audit-v0.1.md #29「版本形态开放（铅印、油印、稿本等）」→ 加「其他」（P1，本次裁决落地）。

**1b. §6.10 类型级校验 K2 行** — 补 `其他` 的使用边界（防止变成兜底占位）

- 旧：`| K2 | `medium` 必填；不得以「未知」占位，未载则整条不成立 |`
- 新：`| K2 | `medium` 必填；不得以「未知」占位，未载则整条不成立。`其他` 仅用于源文未载具体刊印形态、但确有版本实体者，须在 `abstract` 中写明依据，不得作为缺省值 |`

**1c. §6.10「建卡前提」段落之后** — 新增 `work_ref` 入口与类型裁决说明（纯说明文字，不含字段表格行）

新增段落（加粗小标题，不使用 `####` 标题以免干扰 `section()` 解析）：

```
**work_ref 入口与书目条目的类型裁决**

- 候选若只给出书名 / 篇名 / 刊名（著作本身），按 §6.8 裁决为 `work`（`wrk-`），不建 `publication`；此类卡不含 `work_ref` / `medium`。
- 候选若明确为某著作的具体版本 / 刊本（如某年某出版社印本），须先确保对应 `wrk-` 卡存在，再建 `pub-` 卡，`work_ref` 指向该 `wrk-`；不得用 `unresolved:` 或空引用绕过。
- `publication.work_ref` 的解析目标只能是本库内真实存在的 `wrk-` unit；缺目标时该候选保持 `pending`，`reason` 写明缺哪张 `wrk-`。
- 本条不放松 K1 / G1：G1 的「`work_ref` 解析失败一律 FAIL」与 K1 的「不得用 `unresolved:` 绕过」继续有效。
- 类型裁决由 Agent 依 `apply-gates.md` §一.6 完成；机械覆盖检查不替代该判断。守卫 `check_apply` 的 `effective_type = unit_type or payload_type` 允许 Agent 以 `--unit-type` 显式声明重裁决后的类型。
```

K1 行、G1 行（§6.2 类型级校验表）、§6.14 单向边清单、§九叙述字段白名单**均不改**。

### 2. `.agents/skills/01-intake/ingest/references/body-template.md`

**2a. `### publication` 段 `medium` 注释** — 同步枚举（纯注释，无字段集合变化）

- 旧：`medium:             # 必填 · enum 刻本|抄本|活字|石印|影印|数字`
- 新：`medium:             # 必填 · enum 刻本|抄本|活字|石印|影印|数字|其他`

`### work` 段不改（已含 `work_kind ... |其他`、`summary`）。

### 3. 不改的文件（显式列出）

- `04-knowledge/types.yaml`（work / publication 均已 `defined`，目录与前缀已登记）
- `scripts/validate_body_template.py`（`TYPE_REQUIRED` 不变：`work=[work_kind]`、`publication=[work_ref, medium]`）
- `04-knowledge/migrations/required-field-priority.md`（required-mirror 不受影响）
- `01-domain/step3-field-usage-list.md`（字段集合不变，2.3 不受影响）
- `01-domain/field-audit-v0.1.md`（历史快照，仅作依据引用，不回写）
- 任何已有知识卡

## 预期门禁影响

- V1（契约 ↔ 模板字段集合双向相等）：改动仅为枚举值文本与说明文字，不新增/删除「`字段名`」表格行 → 字段集合不变 → 仍 PASS。
- 2.3（模板 ↔ 字段使用清单）：字段集合不变 → 仍 PASS。
- requiredness self-check：`TYPE_REQUIRED` / `CONTAINERS` 未改 → 仍 PASS。
- ref / label / summary / field-boundary 卡级校验：本次不新增卡片前不变。

## 落地顺序

1. 备份（已完成）
2. 写本 change-set（本文件）
3. 按 1a/1b/1c/2a 改动受保护文件
4. 立即重跑 body-template + processing 门禁，确认与基线一致（零回归）
5. 改造流水线 guard 调用（仅在重裁决时传 `--unit-type`）
6. 试点批次：把一批 publication 候选按 §6.8 重裁决为 work 落卡，验证全链路
7. batch 报告 + README + 记忆同步
