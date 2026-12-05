# Batch C — 既有 48 卡重叠候选 + relation 候选（2026-12-05）

- 批次号：C-2026-12-05-overlap
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-C.tar.gz`
- 批量：61 项（48 evidence + 13 relation），≤100。

## 重叠候选

- 48 项指向既有 48 卡的 evidence 候选：
  - 40 项与既有卡同源同位（locator 重叠）→ `duplicate_skipped`。
  - 8 项带新出处 → `applied`，写入目标卡 `provenance`：
    - `trm-0016`（个人附记行 43-50）
    - `trm-0018`（图 2.07 图注）
    - `trm-0005`（full3 行 51-60）
    - `trm-0027`（full5 行 25-30、89-103；full7 行 317-324）
    - `trm-0012`（full5 行 79-88、104-118）

## relation 候选

- 13 项 `candidate_type=relation`，全部 `decision.status=approved`、`state=pending`。
- `relation_type` 均属 `relation-types.yml`；`evidence_ref` 指向源行；端点为既有卡。
- 13/13 `agent_guard check --action apply` ALLOW。
- 未 apply：字段契约与 `body-template.md` 无 `relations` 字段，库内无 relation writer / `relation-index.yml`。

### 清单

| candidate | relation | evidence |
|---|---|---|
| `cand-wdhi-4822` | `per-0002 influenced_by per-0001` | full1 行 65 |
| `cand-wdhi-4823` | `trm-0031 associated_person per-0003` | full2 行 121 |
| `cand-wdhi-4824` | `trm-0028 associated_person per-0004` | full2 行 58 |
| `cand-wdhi-4825` | `trm-0033 associated_person per-0004` | full2 行 58 |
| `cand-wdhi-4826` | `trm-0028 associated_person per-0006` | full2 行 58 |
| `cand-wdhi-4827` | `trm-0001 associated_person per-0009` | full1 行 37 |
| `cand-wdhi-4828` | `trm-0032 contains trm-0004` | full2 行 97 |
| `cand-wdhi-4829` | `trm-0005 successor_of trm-0017` | full2 行 80 |
| `cand-wdhi-4830` | `trm-0003 variant_of trm-0029` | full2 行 54 |
| `cand-wdhi-4831` | `trm-0028 exemplified_by trm-0033` | full2 行 58 |
| `cand-wdhi-4832` | `trm-0022 derived_from trm-0021` | full2 行 146 |
| `cand-wdhi-4833` | `trm-0024 successor_of trm-0023` | full2 行 109 |
| `cand-wdhi-4834` | `trm-0023 derived_from trm-0020` | full2 行 109 |

## 计数

- total 4834；pending 4723；blocked 32；deferred 3；duplicate_skipped 43；applied 33。
- applied 33 = unit 22（new_unit_file 22）+ evidence 11（existing_card_update 11）。

## 门禁

- processing：PASS（ok=18, warn=0, error=0）
- body：PASS（70 卡；4 个既有 WARN，0 FAIL）
- guard apply：21/21 ALLOW（8 evidence + 13 relation）
- guard inspect：ALLOW
- graph：70 节点、7 条边、56 孤立、dangling 0、unresolved 2

## 下一批入口

- relation apply：需先定 `relations` 字段/注册表与受控 writer，或授权改保护契约。
- 普通候选：第 2 章 person / term / publication。
