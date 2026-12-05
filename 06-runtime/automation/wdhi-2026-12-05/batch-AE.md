# Batch AE — person 类型收尾（85 项）

- 日期：2026-12-05
- 目标：清空 `person` 的 novel 待写回队列（此前 AD 批后剩 85 项）。
- 选批：`prepare_batch.py --size 100 --types person --km novel` → 实际取到 85 项（types: {'unit': 85}）。
- 定位：`make_dossier.py` 生成 `dossier-AE.txt`（85 项、26721 字符）。

## 结果

| 指标 | 值 |
| --- | --- |
| decisions | 85（applied 85 / deferred 0 / blocked 0） |
| unit_id 区间 | per-1095 … per-1179 |
| guard | 85/85 ALLOW |
| 落卡 | 85 张（persons/） |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0, error=0) |
| graph | 卡 1428 张，边 7，孤立 1414 |

账本快照（写回后）：total 4834 / applied **1391** / pending **3312** / blocked 36 / deferred 52 / duplicate_skipped 43。

`person` 的 novel 项到此归零；剩余 person 126 项全部为 `knowledge_match.status = undetermined`，属待裁决组，不在本批范围。

## label 改写（共 9 项，均因源文无「候选译名」的逐字形式）

| candidate | 候选 label | 采用 label | 依据 |
| --- | --- | --- | --- |
| cand-wdhi-4572 | 弗拉基米尔·波里克 | 弗拉基米尔 | 源文只写「他的兄弟，艺术家弗拉基米尔（Vladimir,1886—1917年）」，未给姓氏 |
| cand-wdhi-4598 | C. R. W. 内文森 | C. R. W. Nevinson | 源文中文名夹排版空格「C.R.W. 内 文 森」，取同行拉丁逐字 |
| cand-wdhi-4615 | 汉斯·（简）·爱坡 | 汉斯·爱坡 | 行390 用半角括注「汉斯·(简)·爱坡」，行409 有逐字「汉斯·爱坡」 |
| cand-wdhi-4624 | 勒内·笛卡尔 | 笛卡尔 | 源文仅作「法国理性主义哲学家笛卡尔」 |
| cand-wdhi-4701 | 弗迪南大公 | 斐迪南大公 | 源文作「斐迪南大公」，候选「弗迪南」不合逐字 |
| cand-wdhi-4746 | H. B. 普拉特 | H.B.普拉特 | 源文无空格 |
| cand-wdhi-4751 | 查尔斯·F. G. 马斯特曼 | 马斯特曼 | 源文姓名夹空格且拉丁串粘连「Charles F. GMasterman」 |
| cand-wdhi-4764 | E. V. 凯利 | E.V.凯利 | 源文无空格；拼写 Kealy 按原文 |
| cand-wdhi-4562 | 谢尔盖·佳吉列夫 | 谢尔盖·佳吉列夫（跨章） | 第18章作「经理谢尔盖·列夫」，第12章有逐字全名与生卒 → `source` 覆写为第12章 |

## 按 source_backed_only 保留的原文异常（不改动，只在 summary 内说明）

- `18381917`（齐柏林）、`18791954`（比弗布鲁克）、`18901976`（曼·雷）、`1887一1979`（沃利斯）：生卒连写或用「一」作连接符。
- 路易·费彻 `1844—1944`：生年与其活动年代不合；按原文保留，不自行改年，记 UNC。
- 行42 在「荷兰人安东尼·福克在德国成」处断句；行72 在「艺术家约瑟夫·彭内尔（Joseph Pennell，1857—1926年）」后无谓语 —— 均不据通行说法补写其作品。
- 行348「为了克鲁乔内赫1994年用跨国语言写成的诗」：年份讹误，不改、不据此推算。

## 语义归属按源文措辞，不外推

- 伏尔泰酒馆：源文「亨宁在1916年创立」，鲍尔/亨宁两卡均按原文措辞，不做单人归属断言。
- 达达命名者：源文明确「现在还不确定谁发现了它」，本批不设命名者断言。
- 德国海报「国家最高标准」、美国海报「2,500 幅」：均为作者评价/估算，作概括记录，不升格为事实。

## 产出文件

`worksheet-AE.jsonl`、`dossier-AE.txt`、`adj-AE.jsonl`、`decisions-AE.jsonl`、`backup-AE-pre.tar.gz`、`pipeline/adj_ae_data.py`（本批裁决数据固化脚本，后续批次可仿）。
