# Batch RC · evidence 通道全清（2026-12-06）

## 范围与结论

承接 AK-CE（claim/evidence novel 归零）后的「全库重查重写回」通道。本轮把
**剩余 834 项 pending 中的 408 项 evidence 候选全部裁决入库**，占 pending 的 48.9%。

| 指标 | 跑前 | 跑后 |
|---|---:|---:|
| `applied` | 3797 | **4205** |
| `pending` | 834 | **426** |
| `source-lead-log.jsonl` | 20 行 | **428 行** |
| `claim-registry.yml` | 391 | 391（未动） |
| 知识卡 / graph 边 | 3423 / 14 | 3423 / 14（未动） |

`pending 426` 精确等于 **413 unit + 13 relation**——evidence 通道归零。

## 裁决口径（逐条语义裁决，脚本只做机械执行）

408 项全是 `candidate_type: evidence`，语义上是「书目补充 / 跨章复用 / 版本线索 /
图版 OCR 边界 / 年代与身份疑点 / 语境补述」这类**来源线索**，按路线 A 与 B1b
（13 类不新增 evidence 类型）落 `04-knowledge/quality/source-lead-log.jsonl`，
不建 KU、不进 graph、不碰 13 类统计。

- `decision = applied_lead`（408 项全判此），`lead_kind` 按主导言语行为逐条判：
  - `bibliographic_hint` 119 项 —— 书目/刊名/版本/目录/OCR/图版/文献综述/引用边界
  - `source_claim` 309 项 —— 源文对人物/机构/技术/事件/制度的陈述及年代/身份疑点
- **无真重复**：label 互异、旧 `km.notes` 均自证「未见对应正式 KU」、
  `candidate_id` 与 AK-CE 基线 20 行不重叠；命中多为作者卡/术语卡/另一版本，
  属关联非同实体（沿用 AK-CE `cand-wdhi-2881` 判据）。
- **220 项 `undetermined` 逐条 km 复核**：旧值是库仅 48–116 张卡时判的，全库
  3423 卡重查重后改判 `potential_duplicate`；旧 `km.notes` 与 UNC 完整保留，
  notes 追加「RC 复核(2026-12-06)」依据。这是语义复核，不是机械绕过 guard。
- `related_unit_refs` 保守留空（模糊的 strength=2 命中不固化为关联，零回归）。

## 5 批执行明细

| 批 | ids | 构成 | km 复核 | guard | 台账重建 | 门禁 |
|---|---|---|---|---|---|---|
| RC-1 | 100 | potential_duplicate evidence | 0 | ALLOW 100 | 120 行 | PASS |
| RC-2 | 100 | 88 potential_duplicate + 12 undetermined evidence | 12 | ALLOW 100 | 220 行 | PASS |
| RC-3 | 100 | undetermined evidence | 100 | ALLOW 100 | 320 行 | PASS |
| RC-4 | 100 | undetermined evidence | 100 | ALLOW 100 | 420 行 | PASS |
| RC-5 | 8 | evidence-only 子集（混合批 `--ids-file`） | 8 | ALLOW 8 | 428 行 | PASS |

每批前即时备份 `backup-RC{1..5}-pre.tar.gz`（账本/manifest/summary/quality 层）。
写回器 `apply_recheck.py`：数据源取**账本 payload 原文**（proposal 的 statement_zh
被截断到 200 字，不能作数据源）；全量重建 = AK-CE 基线 20 行 + 账本所有
`state=applied & target_ref=台账` 的 RC 候选 ∪ 本批，**顺序无关、倒序重跑幂等**；
`--ids-file` 支持混合批只跑 evidence 子集；guard 仅对 `applied_lead` 子集跑。

## 验收 `verify_RC.py`：20 OK / 0 FAIL

ledger / manifest / summary 三处一致；408 项全 applied+approved+target_ref；
220 项 km 复核留痕；428 行 id 唯一、kind 合法、notice 统一、statement 非空、
AK-CE 基线 20 行逐字保留；claim-registry 391 条未动；三道门禁
（body FAIL=0 / processing PASS / graph 3423 卡）全通过。

## 产物清单

- `pipeline/apply_recheck.py`、`pipeline/verify_RC.py`、
  `pipeline/gen_overrides_RC345.py`、`pipeline/prepare_recheck.py`
- `overrides-RC-1..5.json`（逐条裁决）、`ids-RC-5-evidence.txt`
- `source-lead-log-AKCE-baseline.jsonl`（不可变基线快照）
- `render-RC-preview-leads.jsonl`、`review-RC-1..9.txt`、`ids-RC-1..9.txt`、
  `proposal-recheck.jsonl`、`recheck-stats.txt`
- `backup-RC1..5-pre.tar.gz`

## 剩余 426 项：机制分叉（非本轮范围）

| 类 | 数 | 性质 | 为什么不能套用 RC evidence 写回器 |
|---|---:|---|---|
| unit | 413 | 404 undetermined / 6 potential_duplicate / 3 existing_target | guard 的 unit 分支要求 `--target` 匹配 `04-knowledge/<dir>/<prefix>-*.yaml` 且类型 `fields=defined`；payload 只有 8 个抽取层字段（label/provenance/summary/…），**缺落卡必填字段**（definition/place_kind/work_kind/procedure_kind…）；label 多为编者概括名，逐字校验过不了；旧 `km.notes` 明确「题名/出版身份尚不能完全对齐，禁止直接写回」。全库重查重：325 零命中、82 部分命中、6 精确命中。 |
| relation | 13 | existing_target，decision 已 approved，端点均为既有卡 | `relation-governance.md` 要求正式关系写进 `KU frontmatter.relations`，`relation-index.yml` 只是可重建投影，且明确「一次性 Python writer 不是现行入口」。需单开一轮 apply 入口契约提案。 |

两者都涉及「是否再新建 KU / 是否改变 13 类统计与 graph」这类不可逆动作，
故本轮不静默批量处置，交用户确认口径后单开一轮。
