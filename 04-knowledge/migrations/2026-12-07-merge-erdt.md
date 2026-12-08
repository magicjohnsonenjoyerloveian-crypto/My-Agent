# 2026-12-07 合并 Hans Rudi Erdt 三张同名卡

范围：`04-knowledge/persons/per-1006.yaml`、`per-1171.yaml`、`per-1249.yaml`。

用户在图谱里看到「汉斯·鲁迪·尔特」与「汉斯·鲁迪·埃尔特」两节点并存，指出实为同一人，要求合并。核对三卡出处与外文名后确认：

| 卡 | label | 出处 | 外文名 / 生卒 |
|---|---|---|---|
| `per-1006` | 汉斯·鲁迪·尔特 | 第17章 行 204 | Hans Rudi Erdt, 1881—1918 |
| `per-1171` | 汉斯·鲁迪·尔特 | 第19章 行 77、79 | 同 行 77 列举、行 79 U 艇海报 |
| `per-1249` | 汉斯·鲁迪·埃尔特 | 第21章 行 186 | Hans Rudi Erdt（`label_alt`，外文） |

判定：同一人。`per-1006` / `per-1171` 的 label 缺「埃」，是第17章源行 OCR 把「埃尔特」压成「尔特」后按逐字照录的结果（该行同时把 Julius Gipkens 的姓名与生卒误接到 Erdt 之后，属源文自身错并，已在旧卡 uncertainty 记录）。

处置：

- 保留 `per-1249`（label 逐字对应第21章源文，且已带外文名）；`provenance` 并入另两卡的全部 3 条来源（第17章 行 204、第19章 行 77 / 行 79），共 4 条，按章序排列。
- `per-1249` 的 `label_alt` 追加「汉斯·鲁迪·尔特」，`script: zh`、`kind: 异写`，保证旧写法仍能检索命中；`version` 1 → 2。
- `per-1006`、`per-1171` 两张卡撤回（备份 `06-runtime/automation/wdhi-2026-12-05/backup-merge-erdt-2026-12-07/`）。
- 第1部账本 `cand-wdhi-4233`、`cand-wdhi-4791` 的 `target_ref` 改指 `per-1249.yaml`，`decision.reason` 追加合并说明，`updated_at` 置 2026-12-07。候选状态保持 `applied`：其内容确实写进了 `per-1249`，不是 `duplicate_skipped`；候选计数不变（total 4834 / applied 4221 / duplicate_skipped 44）。

核验：

- `scripts/validate_body_template.py`：0 FAIL。
- `scripts/validate_processing_package.py 03-processing/2026-margolin-world-design-history-i --skip-images`：PASS（ok=17、warn=1 仅跳过图片哈希）。`manifest.output_hashes.candidate-ledger.jsonl` 已同步。
- `scripts/build_graph.py` + `scripts/build_force_graph.py` 重建：卡 5766 → **5764**，边 15458 → **15444**，同名边 151 → **150**；`per-1006` / `per-1171` 节点与边零残留，`per-1249` 保留为「汉斯·鲁迪·埃尔特」。
- 未新增、未改动其他任何卡片。

未处理（待用户决定）：图谱另见 `per-0126`「丢勒」与 `per-1060`「阿尔布雷特·丢勒」两节点并存，同为 Albrecht Dürer，属同类重复，未在本轮合并。
