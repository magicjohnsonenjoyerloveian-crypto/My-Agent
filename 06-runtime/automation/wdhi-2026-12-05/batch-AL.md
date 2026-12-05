# Batch AL — publication → work 首批 120 项

- 日期：2026-12-05
- 输入：`worksheet-AL.jsonl`（120 项 publication / km=novel，第8—17章）
- 定位：`pipeline/locate_citations.py` → `loc-AL.jsonl`（书目行/正文行字段级定位）
- 裁决：`pipeline/adj_al_data.py` → `adj-AL.jsonl` → `decisions-AL.jsonl`
- 备份：`backup-AL-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **120 / 120**（deferred 0、blocked 0） |
| 分配 ID | `wrk-0178 … wrk-0297` |
| guard | 120/120 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0, error=0) |
| graph | 卡 2082 张、边 7 条、孤立 2068 |
| 账本 | total 4834 / applied **2045** / pending **2621** / blocked 36 / deferred 89 / dup 43 |

## 类型裁决口径

publication 原要求 `work_ref` + `medium` 必填；本书这批候选实为**书目/综述里被引用的著作**，不是出版事件。按契约 §6.8 FRBR 边界一律裁决为 `work`（同 Batch I 口径）：

- `label` = 源文逐字书名（work 的 `label ⊆ quote` 是硬约束，故中文书名用源文中文写法，拉丁书名用源文拉丁写法）。
- 候选原译名进 `label_alt`（`kind: 别名`），不丢信息。
- `work_kind` 按源文类型线索判：书名含 **图录 / Illustrated Catalogue** → `图`；含 **Essays / Lectures / Selections / Studies in** → `文集`；含 **History / 史** → `史书`；其余 `其他`。本批分布：其他 109、史书 7、图 1、文集 3。
- `summary` 记该著在本书中的出现方式：纯书目行写「参考文献列 X 的《书名》一条书目，出版项作…」；综述正文行写「文献综述述及《书名》，该处原文作：“…”」。

## 技术要点（本批新增工具）

- `pipeline/locate_citations.py`：**字段级**定位，而不是整行子串搜索。先抽行内结构化字段（纯书目行按 `. ` 切分取作者/书名/出版项；正文行取 `《…》` 与紧跟 `》` 的拉丁括注），再用归一化书名匹配字段。整行子串法会把作者名误当书名（`ThomasRichards`、`PhoebeStanton`、`Gillian Naylor`），也会被 OCR 丢空格坑到（`TheGreat Exhibition`、`RussianDesign`）。
- 命中率：120 项中 108 项自动定位，12 项由 Agent 逐条查源文补（`OVERRIDE` 表）。
- 18 项人工改判集中在三类：① 原定位落到正文顺带提及而非书目行（2180、2173、2182）；② 书名被换行截断（2027 `The Story of Craft: The Craftsman's Role in`、2490 `Utopian Craftsmen: The`）；③ 同段并列多部著作、自动定位抓错（2010、2196、2466、2470）。

## 本批 UNC

- **2027 / 2490**：书目行在书名中间换行，单行 quote 只能覆盖前半，label 取未截断部分，后半（`Role in Society` / `The…`）未入 quote。
- **2203**：Chalmers 论文书目跨 318—322 行（`Fanny McIan and` / `London's Female School of Design, 1842—1857:` / `'My Lords and Gentlemen…'`），label 取第二段。
- **2010**：正文作《俄罗斯设计与美术，1750—1917》，书目行作 `Russian Design and the Fine Arts, 1750—1917`，两种写法并存。
- **2432**：源文「五卷本《丹弗圣经》（Doves …」行末缺文。
- 多处源文译名与候选译名不合（`阿尔罕布拉宫` vs `阿尔汉布拉宫`、`截面` vs `剖面`、`丹弗` vs `多夫斯`、`英国之家` vs `英国的房子`），一律从源文，候选写法进 `label_alt` 或 reason。

## 队列余量

publication novel 余 **553** 项；work novel 原 186 项（本批新写回的是新增 work 卡，不占用该队列）。全库 novel 待写回 **1786** 项。
