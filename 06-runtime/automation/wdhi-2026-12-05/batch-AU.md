# Batch AU — institution 第五批（83 项：写明 75、deferred 8）

- 日期：2026-12-05
- 输入：`worksheet-AU.jsonl`（institution 队列剩余全部 **83** 项 novel；`prepare_batch --km novel` 只取到 83，说明 institution 的 novel 部分在本批清零）
- 提案：`propose_labels.py` → `review-AU.tsv`（AUTO 47 / LATIN 5 / LCS 9 / NA 11 / NONE 11）
- 审阅：Agent 逐条核源文后写 `overrides-AU.json`（75 项，其中 4 项标 `label_basis: 编者概括`）→ `adj_entity_data.py` → `decisions-AU.jsonl`
- 备份：`backup-AU-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **75 / 83**（deferred 8） |
| 分配 ID | `ins-0250 … ins-0324` |
| guard | 75/75 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0) |
| graph | 卡 2952 张、边 7 条、孤立 2938 |
| 账本 | total 4834 / applied **2915** / pending **1722** / blocked 36 / deferred **118** / dup 43 |

## 本批首次启用 changeset AJ

用户 21:11 裁决「允许用编者概括名 + 注明源文无专名建卡」，本批先行落地 4 张：

| 候选 | 来源行 | 落卡 label | 源文实际写法 |
| --- | --- | --- | --- |
| 3848 Antonio Vanegas Arroyo 印刷出版企业 | full15:40 | 安东尼奥·贝内加斯·阿罗约印刷企业 | 只写「安东尼奥·贝内加斯·阿罗约的印刷企业」 |
| 4047 马德拉斯艺术学校 | full16:60 | 马德拉斯艺术学校 | 「在马德拉斯…创办了一所艺术学校」 |
| 4048 马德拉斯工业学校 | full16:60 | 马德拉斯工业学校 | 「次年，他新创立了一所工业学校」 |
| 4097 东印度公司出版社 | full16:114 | 东印度公司出版社 | 「东印度公司成立了自己的出版社」 |
| 4071 斋浦尔展品博物馆 | full16:83 | 斋浦尔展品博物馆 | 「合办了一个向公众开放的博物馆」 |

> 上表 5 项中 4071 在第二轮补入。每张卡：`provenance[].label_basis: 编者概括` + `summary` 首句「源文未给专名，本卡 label 取编者概括名「X」」+ 逐字引原句。body gate 对这 5 张只出 warning，不出 failure（机制单测见 `pipeline/test_label_basis.py`，4/4 符合预期）。

## 本批审阅要点

1. **译名与源文不一致**：`赖耶米拉`→`瑞米瑞`、`哈加福斯`→`哈格夫斯`、`罗斯特兰`→`罗斯兰`、`阿拉比亚`→`阿拉比`、`古斯塔夫斯贝里`→`古斯塔夫斯贝尔`、`菲斯卡斯`→`菲斯卡厂`、`宾-格伦达尔`→`宾 - 格兰达公司`、`Ott and Brewer`→`奥特和布鲁尔公司`、`Nebiolo`→`内比奥罗铸造厂`、`Die Sechs` 保留拉丁写法、`Janus Presse`→`杰纳斯出版社`。
2. **候选是编者概括、源文另有写法**：`本迪戈陶瓷厂`（逐字）、`澳大利亚玻璃公司`→`澳大利亚玻璃制品公司`、`Daniel White & Co.`→`丹尼尔·怀特有限公司`、`Duncan & Fraser`→`邓肯和弗雷泽公司`、`Cobb & Co.`→`柯布有限公司`、`Tonson Garlick`→`汤森·加利克公司`、`Scoullar and Chisholm`→`斯库拉和奇瑟姆公司`、`Sir J. J. School`→`吉吉先生艺术与工业学校`、`NCR`→`国家收银机公司`、`AIGA`→`美国平面设计协会`、`DIA`→`设计与产业协会`、`Piggly Wiggly`→`猪仔超市`、`AEG`→`德国通用电力公司`。
3. **标点照抄**：`孟买、巴罗达、印度中央铁路公司`（源文用顿号，候选写「和」）、`“桥”派`、`“青骑士社”`、`Ravi Varma 出版社`（带空格）、`法国航空公司（AirFrance)`。
4. **同批内去重**：`4277 奥米茄工坊` 与 `4605 欧米茄工坊` 同指 Omega Workshops，按 4605 落卡、4277 转 deferred；`4560 艺术世界` 与 `3059 米尔·伊斯库斯瓦` 同指 Mir Iskusstva，同法处理。

## deferred 8 项

| 候选 | 原因 |
| --- | --- |
| 3680 澳大利亚玻璃制造有限公司（1915） | 源文只记 1878 年澳大利亚玻璃制品公司，无 1915 年联合后名称 |
| 3771 Whitcombe and Tombs | 全库无该社名 |
| 4205 代尔科（Delco） | 全库无该名 |
| 4245 威廉工坊（Wilhelmwerk） | 仅见于文献条目的出版者位置，无正文描述 |
| 4257 装饰艺术家协会（SAD） | 全库无该协会名 |
| 4341 美国铸字公司（ATF） | 全库无该名 |
| 4277 奥米茄工坊 | 与 4605 重复 |
| 4560 艺术世界 | 与 3059 重复 |

## 队列余量（写回后实测）

institution 的 **novel 部分已清零**；剩余 institution 77 项为 undetermined 74 / potential_duplicate 1 / existing_target 2，需先复核 knowledge_match。

pending 合计 **1722**，其中 unit **890**：

| 分组 | 项数 | 构成 |
| --- | --- | --- |
| novel（可直接跑） | **477** | work 186 / place 93 / event 59 / polity 41 / architecture 71 / archive 14 / family 9 / procedure 4 |
| undetermined（需先裁决 km） | **404** | person 126 / publication 111 / institution 74 / term 55 / work 12 / architecture 5 / archive 7 / place 6 / polity 6 / event 2 |
| potential_duplicate | **6** | publication 2 / term 2 / institution 1 / procedure 1 |
| existing_target | **3** | institution 2 / term 1 |

另 claim 391、evidence 428、relation 13 未动。三道门禁全 PASS，未 commit。
