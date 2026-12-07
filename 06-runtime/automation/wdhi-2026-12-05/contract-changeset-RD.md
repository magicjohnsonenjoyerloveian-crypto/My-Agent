# contract-changeset-RD（2026-12-06）

## 背景与授权

剩余 `pending 426` 中，13 项 relation 早已 `decision.status=approved`、
`review_status=evidence_backed_relation`、端点卡片全部存在、`inverse_relation_type`
与 `relation-types.yml` 一致，guard 前置条件齐备。但实测发现：

- `relations` **不在** `knowledge-unit-field-contract.md` 的合法顶层字段；
  `validate_body_template.py::card_field_issues` 会报
  `field-boundary … extra top-level field(s) ['relations']` → 进入 `failures` → body gate **FAIL**。
- `04-knowledge/quality/relation-index.yml` 尚不存在；全库卡片 `relations:` 计数 0。
- `relation-governance.md` 要求正式关系写 `KU frontmatter.relations`，
  `relation-index.yml` 只是可重建 R2 投影；且「批次内一次性 Python writer 不是现行入口，
  稳定机械行为应进入受控执行器」。

用户 2026-12-06 12:32 裁决：「**按你推荐的来**」→ 授权按治理契约正规落法：
改受保护契约放行 `relations` + 建**常驻**受控执行器 + 全量重建 R2 投影。
同轮另一裁决：unit 413 只做「关联既有卡 / 判重复 / 疑点暂缓」，不新建 KU、不改 3423 卡与 graph。

## C-RD1 — `scripts/validate_body_template.py` 顶层白名单 + 字段边界

- 新增 `RELATION_TOP = {"relations"}` 与 `RELATION_KEYS`（10 键，按
  `relation-types.md` 二、字段：`relation_type` / `inverse_relation_type` / `target` /
  `target_type` / `note` / `evidence_ref` / `claim_id` / `confidence` /
  `relation_source` / `review_status`）。
- `card_field_issues()` 的 `top_allowed` 加入 `RELATION_TOP`；新增 `relations[]`
  条目字段边界校验（只校验字段名，不选择关系语义/方向/强度/作者责任）。
- 单测：baseline `[]`；带合法 relations `[]`；relations 内非法键被拦；
  其他未知顶层字段仍被拦 → **4/4 通过**。

## C-RD2 — `knowledge-unit-field-contract.md` 新增「一之二」节

明确 `relations` 是**可选通用顶层字段**，不属 13 类的信封/追踪/类型层，
不进入任何 `### 6.x` 类型段，不改变类型必填字段；权威输入是 KU frontmatter.relations，
`relation-index.yml` 只是可重建 R2 投影。字段结构与最低要求引用
`relation-types.md`，语义/方向/inverse 由 Agent 裁决，脚本只校验受控值与端点。

## C-RD3 — `ref_issues()` 的 `relations[].evidence_ref` 语义修正

`ref_issues()` 原本递归校验所有 `*_ref` 必须解析为 `unit_ids`。
但 `relation-types.md` 规定 `evidence_ref` 是 **source-or-claim reference**（源文定位或
claim 登记号），不是 KU id；首次 apply 因此产生 13 条
`evidence_ref -> 02-sources/...:L65 not found` FAIL。

修正：`walk()` 增加 `in_relations` 标志，进入 `relations[]` 后对
`evidence_ref` / `evidence_refs` 只校验非空、不参与 `unit_ids` 解析；
其余字段与其他卡片的 ref 校验**完全不变**。单测确认未知 `bogus_ref` 仍被拦、零回归。

## 显式不改（零回归边界）

- `04-knowledge/types.yaml`、13 类统计与前缀。
- `validate_processing_package.py` / `build_graph.py`（graph 不读 relations，边数不变）。
- `claim-registry.yml`（391 条）、`source-lead-log.jsonl`（428 行）。
- 其余 3412 张卡片（只有 11 张源卡新增托管 relations 块，卡数不变）。

## 执行器与流程

`06-runtime/automation/wdhi-2026-12-05/pipeline/apply_relations.py`（**常驻受控执行器**）：

```text
Agent 审查（账本已 approved）
 -> approved exact apply plan（累积全集：账本已 applied relation ∪ 本批 pending）
 -> --dry-run diff
 -> map-driven apply：幂等托管块写入 11 张源卡 + 全量重建 relation-index.yml
 -> 账本 state=applied / target_ref=relation-index.yml / sync_counts
 -> 三道门禁
```

- 托管块用 `MARKER_BEGIN/END` 界定，重跑先剥离再追加；`cleanup_orphan_cards()`
  清理已不在 plan 里的旧托管块 → **全量重建、幂等**。
- `relation-index.yml`：13 条权威关系 + 7 条 inverse 派生边（标记 `derived: true`，
  不反向改写知识事实）。
- 每批跑 `agent_guard.py check --action apply --candidate-list … --target …`，取 `allowed`。

## 验收

- `pipeline/verify_REL.py`：**100 OK / 0 FAIL**（账本 13 项 applied+approved+target_ref、
  三处计数一致、index 形状与受控词表、11 张源卡与投影一致、端点存在、
  3423 卡/14 边未变、claim 391 / lead 428 未动、三道门禁、dry-run 幂等 0 改动）。
- body gate `FAIL=0`；processing `RESULT: PASS (ok=18)`；graph `卡 3423 张，边 14 条`。
- 账本：`applied 4205 → 4218`，`pending 426 → 413`。

## unit 413 通道（无契约变更）

用户口径限定「只做关联既有卡 / 判重复 / 疑点暂缓，不新建 KU、不改 3423 卡与 graph」，
因此该通道**不需要任何契约改动**，也不触发 `check_apply` 的写卡门禁
（只有 3 项 `applied_attach` 逐项过 guard，target 指向既有卡，均 ALLOW）。

`pipeline/apply_unit_recheck.py` 是常驻受控执行器，只写账本三处，
并在每批写回前后对 13 类卡片目录做 hash 硬断言（3423 张逐字不变）。
详见 `batch-RD-final.md`。

## 备份与产物

- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-RD-pre.tar.gz`（1787 文件，1.6 MB）。
- 新增：`pipeline/apply_relations.py`、`pipeline/verify_REL.py`、
  `04-knowledge/quality/relation-index.yml`、`render-REL-preview-index.yml`、
  `render-REL-preview-plan.jsonl`、`guard-ids-REL-tmp.txt`。
- 报告：`batch-RD-relation.md`。
