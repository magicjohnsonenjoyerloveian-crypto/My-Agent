# Batch AQ — institution 首批（试点 25 项）

- 日期：2026-12-05
- 输入：`worksheet-AQ-pilot.jsonl`（25 项 institution / km=novel）
- 裁决：`pipeline/adj_entity_data.py`（本批新增，实体类通用裁决器）→ `adj-AQ-pilot.jsonl` → `decisions-AQ-pilot.jsonl`
- 备份：`backup-AQ-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **24 / 25**（deferred 1） |
| 分配 ID | `ins-0004 … ins-0027` |
| guard | 24/24 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0) |
| graph | 卡 2655 张 |

## 新工具：`adj_entity_data.py`

实体类（institution / place / event…）此前没有裁决器，只能手写 `adj_XX_data.py` 大表。本脚本把机械活收进代码：

- 选行：优先用 worksheet 的 exact → stripped → wide 命中里**真正含 label 逐字**的那一行；
- 摘要：`源文述及{label}，该处原文作：“{同行句子片段}”。 依据：行 N`（片段按句读截取，≤300 字）；
- `label_alt`：候选写法与源文不一致时收作别名；
- 硬约束不变：label 必须逐字在所选行内，否则报错交 Agent 逐条处理。
- 默认关闭「括注拉丁名反查中文写法」这一自动修复（`--use-latin` 可开）：实测它会把「托普哈内铸造厂」配成「阿里斯多芬」、「沃伦鞋油公司」配成「沃伦·查普尔」，误配率高。

## 本批 UNC

- **cand-wdhi-0221 丹麦国家博物馆 → deferred**：全库无该名逐字写法，只有“丹麦/丹麦产品”等一般提及。
- **cand-wdhi-0623 凯尔姆斯科特印刷所**：源文写法是「凯尔姆斯哥特印刷厂」（哥/科 + 印刷厂/所 两处都不同），label 从源文，候选作别名。
- **cand-wdhi-0141 设计史学会（英国）**：源文作“设计史学会”，括注“（英国）”源文未载，不入 label。
