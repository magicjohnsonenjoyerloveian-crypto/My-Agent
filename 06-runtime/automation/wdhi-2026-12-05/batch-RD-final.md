# batch-RD-final.md — 队列清空总报告（2026-12-06）

## 用户裁决

1. **unit 413**：只做「关联既有卡 / 判重复 / 疑点暂缓」，**不新建 KU、不改 3423 卡与 graph**。
2. **relation 13**：「按你推荐的来」→ 授权按 `relation-governance.md` 正规落法
   （改受保护契约放行 `relations` + 建常驻受控执行器 + 重建 R2 投影）。

## 最终账本（pending 归零）

| 状态 | 数量 | 变化 |
|---|---|---|
| total | **4834** | — |
| applied | **4221** | 4205 → +13 relation → +3 unit attach |
| pending | **0** | 426 → **0** |
| blocked | 36 | 未动 |
| deferred | **533** | 123 → +410（RD 暂缓） |
| duplicate_skipped | 44 | 未动 |

`candidate-ledger.jsonl` / `manifest.json` / `summary.md` 三处计数与 hash 一致。

## 通道 A：relation 13 项（C-RD 契约变更 + 受控执行器）

**障碍实证**：`relations` 不在 `knowledge-unit-field-contract.md` 合法顶层字段，
`validate_body_template.py::card_field_issues` 会报
`field-boundary … extra top-level field(s) ['relations']` → body gate FAIL；
`relation-index.yml` 不存在，全库卡片 `relations:` 计数 0。

**C-RD 契约变更**（详见 `contract-changeset-RD.md`）：

- **C-RD1** `validate_body_template.py`：新增 `RELATION_TOP` / `RELATION_KEYS`（10 键），
  `top_allowed` 放行 `relations` 并校验条目字段边界。单测 4/4。
- **C-RD2** `knowledge-unit-field-contract.md` 新增「一之二」节：明确 `relations`
  是可选通用顶层字段，权威输入是 KU frontmatter，`relation-index.yml` 只是 R2 投影。
- **C-RD3** `ref_issues()` 修正：`relations[].evidence_ref` 是 source-or-claim reference
  而非 KU id，只校验非空、不参与 `unit_ids` 解析；其余 ref 校验零回归
  （首次 apply 曾因此产生 13 条 FAIL，修正后归零）。

**执行器** `pipeline/apply_relations.py`（常驻，非一次性 writer）：
approved exact apply plan → `--dry-run` diff → 幂等托管块写入 **11 张源卡** →
全量重建 `04-knowledge/quality/relation-index.yml`（13 条权威关系 + 7 条
inverse 派生边，标记 `derived: true`）→ 账本 state=applied / target_ref →
三道门禁。guard ALLOW 13 ids。

`pipeline/verify_REL.py`：**100 OK / 0 FAIL**。

## 通道 B：unit 413 项（逐条语义裁决）

**审阅材料**（`pipeline/prepare_unit_recheck.py`，只读）：
`proposal-unit-recheck.jsonl` + `review-RD-U1..U5.txt`（4549 行）
+ `review-RD-compact-U1..U5.txt`（413 行单行式逐条裁决表）。
新增关键维度「已 applied 候选 locator 回查」：**401/413 项有同/近源行命中**，
但逐条核实 `LOC[3]` 多为**同一源行的不同对象**（如「设计问题」同行还有其他书目），
不能机械关联。

**逐条甄别**：

- **3 项 `applied_attach`**（`km=existing_target`，target_refs 明确指向已落卡候选）：
  | 候选 | 关联既有卡 |
  |---|---|
  | cand-wdhi-4707 维克斯父子公司 | `04-knowledge/institutions/ins-0133.yaml` 维克斯公司（Vickers） |
  | cand-wdhi-4708 马克沁机枪 | `04-knowledge/terms/trm-0524.yaml` 马克沁机枪（历史设计） |
  | cand-wdhi-4711 克虏伯公司 | `04-knowledge/institutions/ins-0132.yaml` 克虏伯公司（Krupp） |
  三者均逐条核对 label 主干与源行，确认为同一实体的不同写法；guard 逐项 ALLOW。
- **0 项 `duplicate_skipped`**：6 项 `potential_duplicate` 逐条核对均不满足
  「label 相同 + 同一源行 + 同一实体」真重复判据（译本关系未核 / 同一器类的
  地域例证 / 不同阶段经营体 / 类型候选不覆盖旧证据 / 源句缺文 / 题名与作者
  责任不同的疑同书误引）→ 全部转 `deferred`。
- **410 项 `deferred`**：14 项 card 命中逐条甄别全是同名不同物或不同类型，且旧
  `km.notes` 明确禁止合并（康斯坦丁大帝、18 世纪卡斯隆、1453 征服者穆罕默德
  二世、设计文化 term vs publication、皮尔斯肥皂广告 work vs institution 等）；
  其余 390 项均为编者概括名 / 书目读法候选，UNC 明确「正式名称待核、译名待核、
  版本未定、身份待消歧、禁止直接写回」，label 规范化对 3386 项已 applied 候选
  回查 372 项零命中。按用户口径不新建 KU → 疑点暂缓。旧 `km.notes` / UNC 全部
  保留，并追加「RD 复核(2026-12-06)」依据与同/近源行已覆盖线索。

**执行器** `pipeline/apply_unit_recheck.py`（常驻）：
5 批 U1–U5（100/100/100/100/13），每批前置校验 → attach 项逐个 guard →
只写账本三处 → **硬断言 13 类卡片目录写回前后 hash 完全一致** →
`sync_counts` → 三道门禁。5 批全部 `card fingerprint UNCHANGED (3423 card files)`。

## 验收汇总

| 验收 | 结果 |
|---|---|
| `pipeline/verify_REL.py`（relation 通道） | **100 OK / 0 FAIL** |
| `pipeline/verify_RD.py`（全量） | **41 OK / 0 FAIL** |
| body gate | FAIL=0（仅 AJ 编者概括名 warning） |
| processing gate | `RESULT: PASS (ok=18, warn=0, error=0)` |
| graph | **3423 卡 / 14 边**（全程未变） |
| 卡片字节 | 除 11 张按 C-RD 授权新增 `relations` 块外，与备份逐字一致 |
| claim / lead | `claim-registry.yml` 391、`source-lead-log.jsonl` 428（未动） |
| 幂等 | 5 批重跑 `ALREADY OK`，账本行逐字节不变 |

## 未改动 / 后续可选项

- `blocked 36`、`deferred 533`（含原有 123 + 本轮 410）、`duplicate_skipped 44` 未消化；
  deferred 项均留痕复核依据与同/近源行覆盖线索，后续可回源核译名再判。
- architecture 缺 plc 卡的 64 项 `site_ref unresolved` 可选后续补 place 卡。
- **commit / push 未执行**：本轮全部本地变更（含 RC 通道遗留）按逐次授权边界
  等待用户明确授权。

## 产物

- 契约：`contract-changeset-RD.md`；改动 `scripts/validate_body_template.py`、
  `.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md`。
- 执行器：`pipeline/apply_relations.py`、`pipeline/apply_unit_recheck.py`、
  `pipeline/prepare_unit_recheck.py`、`pipeline/gen_overrides_RD_unit.py`。
- 验收：`pipeline/verify_REL.py`、`pipeline/verify_RD.py`。
- 数据：`04-knowledge/quality/relation-index.yml`（新建）、11 张源卡的 `relations` 块、
  `overrides-RD-U1..U5.json`、`review-RD-*.txt`、`ids-RD-U1..U5.txt`、
  `render-REL-preview-*.yml/jsonl`。
- 备份：`backup-RD-pre.tar.gz`（1787 文件）、`backup-RDU-pre.tar.gz`。
- 报告：`batch-RD-final.md`（本文件）。
