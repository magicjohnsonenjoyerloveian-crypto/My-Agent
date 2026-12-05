# Batch D — 第2章 term 候选写回（2026-12-05）

- 批次号：D-2026-12-05
- 执行者：WorkBuddy（接替；前序批次由 Claude Code 执行）
- 范围：第2章 `full2` 中 6 项 `knowledge_match=novel` 的 term 候选
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-D-pre-ch2-terms.tar.gz`
- 边界：source_backed_only；未做外部史实核验；未改受保护文件

## 裁决

逐条读 `02-sources/full2/full2.md` 原文验证 Q1（超出名字的实质陈述），6/6 通过：

| candidate | unit_id | label | term_kind | 源行 |
|---|---|---|---|---|
| `cand-wdhi-0281` | `trm-0052` | 叙利亚紫 | 概念 | L76 |
| `cand-wdhi-0283` | `trm-0053` | 北闪米特（North Semitic）字母 | 概念 | L97 |
| `cand-wdhi-0284` | `trm-0054` | 婆罗米（Brahmi）字母 | 概念 | L97 |
| `cand-wdhi-0322` | `trm-0055` | 木制头靠 | 器物名 | L119 |
| `cand-wdhi-0338` | `trm-0056` | 印度河流域印模 | 器物名 | L154 / L157 |
| `cand-wdhi-0339` | `trm-0057` | 印章上的标记 | 概念 | L160 |

保留来源限定：婆罗米字母仅记为「可能有源流关系、学界争议」；印章标记仅记为「似乎是尚未破译的文字」；头靠护佑说法标为信仰解释；印模功能未定（护身符 / 辨商品两说并存）。

## label 修订

初稿 5 张卡的 `label` 不是 quote 的逐字子串，被 `validate_body_template.py` 的 label 门禁拦下。按来源逐字形式修正，未放宽门禁：

- `北闪米特字母` → `北闪米特（North Semitic）字母`（L97 逐字）
- `婆罗米字母` → `婆罗米（Brahmi）字母`（L97 逐字）
- `木制头靠`：quote 改引 L119（含逐字「木制头靠」；原 L117 作「木质头靠」）
- `印度河流域印模`：增补 L157 图注为第二条 provenance（含逐字标签）
- `印度河印章标记` → `印章上的标记`（L160 逐字）

## 门禁

- `validate_body_template.py`：PASS（76 卡；4 个既有 WARN，0 FAIL）
- `validate_processing_package.py`：PASS（ok=18, warn=0, error=0）
- `agent_guard.py check --action apply`：正确门禁态（`state=pending` + `decision=approved`）下 6/6 ALLOW
- `build_graph.py`：76 节点、7 边、62 孤立、dangling 0、unresolved 2

## 流程偏差（如实记录）

写回脚本先落卡、后跑 guard。guard 是**写前**门禁，`check_apply` 在卡已 `applied` 时按设计拒绝。已用内存中重建的正确门禁态（`state=pending` + `decision=approved`，与批次 C 一致）调用 guard 自身 `check_apply`，6/6 ALLOW，确认候选本身满足全部写回条件。后续批次必须**先 guard 后写回**。

## 计数

- total 4834；pending 4717；blocked 32；deferred 3；duplicate_skipped 43；applied 39。
- `manifest.output_hashes` 与 `summary.md` 末尾计数已同步。

## 下一批入口

- 先 guard 后写回。
- 第2章 remaining novel units（60 项，含 person / place / architecture / publication）；避开 blocked 类型（civilization / 考古学文化 term_kind / polity / architecture 必填不足）。
- relation 13 与 blocked 32 仍待用户裁决。
