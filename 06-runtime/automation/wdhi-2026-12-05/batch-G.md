# Batch G — 第2章 term 候选写回（2026-12-05）

- 批次号：G-2026-12-05
- 执行者：WorkBuddy（接替；前序批次由 Claude Code 执行）
- 范围：第2章 `full2` 中 4 项 `knowledge_match=novel` 的 term 候选
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-G-pre-ch2-terms.tar.gz`
- 边界：source_backed_only；未做外部史实核验；未改受保护文件
- 流程：严格执行「先 guard 后写回」

## 候选筛选

19 项 remaining novel term 中，避开考古学文化类（blocked 的 term_kind 缺值区：乌鲁克文化、哈拉帕文化、磁山文化、裴李岗文化、瓮棺文化等）与 label 无源文逐字形式者（「乌鲁克斜口碗」「迈锡尼镶嵌匕首」源文无此连写词，跳过）。选 4 项可逐字 grounding 的器物/概念类。

## 裁决

逐条读 `02-sources/full2/full2.md` 原文验证 Q1（超出名字的实质陈述），4/4 通过：

| candidate | unit_id | label | term_kind | 源行 | 实质陈述 |
|---|---|---|---|---|---|
| `cand-wdhi-0272` | `trm-0058` | 奥贝德碗 | 器物名 | L18 / L15 | 叙利亚Tell Abr出土、公元前4500年；奥贝德彩陶深度各异 |
| `cand-wdhi-0372` | `trm-0059` | 磨光薄壁黑陶 | 器物名 | L176 | 龙山文化陶匠擅长，长柄、磨光、薄壁、黑色 |
| `cand-wdhi-0383` | `trm-0060` | 饕餮 | 概念 | L188 | 与商朝兽面形象联系，称谓年代两说 |
| `cand-wdhi-0387` | `trm-0061` | 古文（古代图形文字） | 概念 | L208 | 商晚期与周早期铭文中的文字 |

保留来源限定：「饕餮」称谓年代两说并存（商朝描述用 / 较晚设计），不写成定论；奥贝德碗图注中的《Tell Abr》照录、不作出版物解。

## label 修订

三项候选 label 改为源文逐字形式（与 batch D/F 一致，未放宽门禁）：

- `龙山薄壁黑陶` → `磨光薄壁黑陶`（L176 逐字）
- `饕餮纹称谓` → `饕餮`（源文无「饕餮纹」连写）
- `古文（书体）` → `古文（古代图形文字）`（L208 逐字）

## 写前门禁（先 guard 后写回）

1. 备份 `backup-G-pre-ch2-terms.tar.gz`。
2. 4 项 `decision.status=approved`，`state` 保持 `pending`，重算 ledger 哈希。
3. guard 逐项 `check --action apply --candidate-id <id> --target <path>`：**4/4 ALLOW**，此后落卡。

## 门禁结果

- `validate_body_template.py`：PASS（91 卡；4 个既有 WARN，0 FAIL）
- `validate_processing_package.py`：PASS（ok=18, warn=0, error=0）
- `build_graph.py`：91 节点、7 边、77 孤立
- 写前 guard：4/4 ALLOW

## 执行瑕疵（如实记录）

初稿 4 张 term 卡误加了 `summary` 字段，被 body template 的 field_boundary 门禁拦下——term 契约规定 `definition` 是唯一叙述出口、不设 summary。已将依据行号并入 definition、删去 summary，未放宽门禁。apply-batch-G.py 模板已同步修正。

## 计数

- total 4834；pending 4702；blocked 32；deferred 3；duplicate_skipped 43；applied 54。
- `manifest.output_hashes` 与 `summary.md` 末尾计数已同步。

## 下一批入口

- 继续先 guard 后写回。
- 第2章 remaining novel units：term 15、person 10、publication 8、architecture 4（避开 blocked 类型与 KM=undetermined、label 无逐字形式者）。
- relation 13 与 blocked 32 仍待用户裁决。
