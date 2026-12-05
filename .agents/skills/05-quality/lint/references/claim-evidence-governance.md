# Claim / Evidence 治理契约

claim 属于断言与证据层，不是 Knowledge Unit。claim 必须绑定来源跨度或保持
`needs_evidence`；脚本不得裁决 claim 真伪。

## Claim 类型

```text
factual_claim
interpretive_claim
synthetic_claim
evaluative_claim
contested_claim
historiographic_claim
```

> 若领域需要额外的 claim 类型，应在 `01-domain/taxonomy-registry.md` 登记的同一变更中新增，并同步 lint 校验。

## 当前 Evidence Envelope

```yaml
evidence_id: optional-on-collect        # apply 时如缺失则由输入与目标稳定派生
ku_path: 04-knowledge/units/<type>/<slug>.md
claim_id: optional
relation_id: optional
platform: string
source_type: string
source_authority: string
source_independence_group: string       # 共享生态使用同一组，例如同一平台的百科与结构化库
url: optional
source_span: optional
claim_scope: entity_identity_only | term_existence | event_identity_only | bibliographic_hint | basic_fact | bibliographic_fact | source_claim | domain_relevance | historiographic_claim | interpretive_claim | synthetic_claim | evaluative_claim | contested_claim
claim_target: string
match_quality: strong | medium | weak | none
match_score: number
verified_fields: []
conflicting_fields: []
blocking_reason: optional
recommended_changes: {}
reviewer: optional
notes: optional
```

`verification_level` 只使用 `L1`–`L7` 表示验证渠道级联；
`evidence_status` 使用 `unverified / source_backed / partially_verified /
externally_verified / model_supported`。两者不得再使用同名的两套枚举。

## 写回与日志

```text
collect -> evidence JSONL -> risk route -> dry-run -> atomic apply
```

- `verification-log.md` 只记录成功提交的 `evidence_id`、target、claim scope、verification level、outcome、reviewer 和 evidence file。
- blocked / failed 不进入成功日志，也不得把批次标记为 completed。
- 同一平台的百科与结构化接口通常共享知识生态，不能互相充当独立第二来源；具体分组由 `source_independence_group` 记录。
- `confidence: high`、`consensus: confirmed` 和复杂 claim 的外部确认都需要 Agent 语义裁决；数量、标识符或脚本分数不授权晋升。
- `supports` 只绑定 evidence / claim；`supported_by` 只绑定 existing-KU 路径，不得混写。

confidence、consensus 与 claim scope 的执行裁决统一路由 `verify`，本文件不复制第二套阈值。

## intake · source_backed_only 摄入（changeset AK，2026-12-05）

未启用 verify 链路的摄入包，其 claim 登记遵循以下条款；字段表见 `01-intake/ingest/references/claim-registry-schema.md`。

1. 只写 `evidence_status: source_backed`；省略 `verification_level`、`consensus`、`confidence`，不得标 `externally_verified` / `partially_verified` 或 consensus `定论`。
2. 不得写入 `match_quality` / `match_score` / `verified_fields` / `platform` / `url` 等 Evidence Envelope 字段；这些字段属 verify 产物。
3. `claim_type` 由 Agent 逐条语义裁决；脚本按句式产出的建议值仅作提案线索，不具裁决效力。「脚本不得裁决 claim 真伪」的禁令继续有效。
4. 单一来源、表述肯定，不自动晋级；`confidence: high` / `consensus: confirmed` 仍需 Agent 语义裁决且本包不启用。
5. `statement_zh` 照录源文转述，`uncertainty[]` 不删不改写；`statement_en` 缺英文原文时写 `null` 并在 `notes` 说明。

## intake 来源线索与 evidence 记录的边界（B1b 正式条文）

依据 `04-knowledge/migrations/2026-12-03-b1b-evidence-ref-decision.md`：evidence 记录**仅由 `verify collect` 产生**；13 类不新增 evidence 类型，证据是「某文献某行的断言」，天然不是库里的一张卡。

- intake 阶段抽取的「来源线索 / 书目线索 / 图版出处」写入 `04-knowledge/quality/source-lead-log.jsonl`，或并入既有卡的 `provenance`，**不写 evidence 记录**。
- `source-lead-log.jsonl` 显式声明「非 verify 证据包」，不得承载 `verification_level` / `match_quality` 等验证字段。
- 库内无 evidence 类型时，unit 卡内需要证据处用 `unresolved:` 或卡级 `provenance`，不得倒推出一个 evidence 端点。
