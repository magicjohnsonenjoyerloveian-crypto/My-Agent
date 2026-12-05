# Batch AN — publication → work（第三批 150 项）

- 日期：2026-12-05
- 输入：`worksheet-AN.jsonl`（150 项 publication / km=novel，第13—14章美国·加拿大澳新）
- 定位：`pipeline/locate_citations.py` → `loc-AN.jsonl`
- 裁决：`pipeline/adj_al_data.py` → `adj-AN.jsonl` → `decisions-AN.jsonl`
- 修正：`pipeline/fix_cards_AN.py`（写回后逐条核源文，修正 23 张卡 + 1 项类型改判）
- 备份：`backup-AN-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **150 / 150**（deferred 0、blocked 0） |
| 分配 ID | `wrk-0448 … wrk-0597`（其中 `wrk-0516` 已改判为 `trm-0596`） |
| guard | 150/150 ALLOW |
| body gate | FAIL lines = 0（term label 非逐字为 warning，changeset AI） |
| processing gate | RESULT: PASS (ok=18, warn=0, error=0) |
| graph | 卡 2382 张、边 7 条、孤立 2368（work 592、term 596、person 1179） |
| 账本 | total 4834 / applied **2345** / pending **2321** / blocked 36 / deferred 89 / dup 43 |

## 类型裁决口径

沿用 Batch AL/AM：书目/综述里被引用的著作按契约 §6.8 FRBR 边界建 `work`，不建 publication（`work_ref`/`medium` 无据可填）。

`work_kind` 分布（修正后）：**其他 120、史书 24、图 4、文集 1**，另 1 项改判为 term。`图` 四项为《消费者指南》（Sears 邮购目录，图13.17 图注）、《Catalogues and Counters》、《In Pursuit of Beauty》（大都会展册）、《Chandeliers and Billy Tea: A Catalogue of Australian Life》——含“图录/图册/Catalogue”线索者；`文集` 为《The Craftsman: An Anthology》。

## 写回后的核校（本批新增动作）

AN 批先用自动定位完成 144 项，写回后逐条比对「候选名 ↔ 引文」，发现自动定位在本批的两类系统性缺陷，已修正：

1. **书目行切分把作者缩写当成书名段**：`Chalmers, F. Graeme.` → label 变 `Graeme`；`Singer, Charles, E. J. Holmyard, A. R. Hall…` → `J. Holmyard, A`；`Hart, E. J.` → 书名前多出 `Hart, E. J.`；`Neufeld, E. P.` → `P. A Global Corporation…`；`Phillips, W. G.` → `G. The Agricultural…`。共 5 项。
2. **出版项被当书名**：`Sanders, Barry, ed The Craftsman: An Anthology. Santa Barbara and Salt Lake City: Peregrine Smith, 1978.` → label 变出版项；另 `…, Vol. 2` 被句点切开导致书名截断为 `…, Vol`。
3. **不同著作被并到同一条书目行**（按 token 命中的兜底匹配所致）：`消费者指南（Sears Roebuck，1898）` 与 `Catalogues and Counters` 都落到 Emmet/Jeuck 那条；`In Pursuit of Beauty` 落到 Aslin《The Aesthetic Movement》；`Ten Years: Women in Design, Chicago` 落到《Italian Design》。三项均已改到各自的真实书目行（`full13.md` 451 / 921 / 979）。

修正共 23 张卡：其中 9 项把拉丁写法改取源文中文书名（美国妇女的家、哈珀周刊、世纪、世纪词典与百科全书、道格拉斯月刊、风景如画的加拿大、加拿大新闻画报、澳大利亚人、墨尔本潘趣），2 项去掉源文引号内的尾逗号。

## 类型改判

**cand-wdhi-3553**：源文「这种使用通用零部件制造的方法后来被称为“美国制造系统”(American system of manufacture)，而创造该名词的政治家亨利·克莱希望词条包含更为广泛的意义」——是制造体系术语，不是著作。删 `wrk-0516`，改建 `trm-0596`（`term_kind: 概念`），账本 `target_ref` 与 `decision.reason` 同步。

## 定位器加固（供后续批次）

`pipeline/locate_citations.py` 三处改动：

- 新增 `is_imprint()` / `is_nameish()`，书目行不再按“最长段”盲选，改为**取第一个非作者段、非出版项段**为书名（书目序 Author → Title → [Series] → Imprint）；卷次被句点切开时（`Vol. 2, 1860—1893`）自动并回；尾部含年份的括注（副题/版次）剥除；无句点的 `ed`/`eds` 先补句点再切段。
- 删除 `find_cite_fallback()` 的调用（函数保留）。按 token 命中率扫书目行的兜底是本批 3 项错配的根源：公司名/人名/年份命中不等于书名命中。改为判 `NO_HIT` 交 Agent 逐条查源文。代价是自动定位率从 96%（144/150）降到 87%（130/150），但没有静默错配。
- 包含式匹配的长度比阈值 0.5 → 0.3（长书名被 OCR 截断时仍能命中），并要求归一化长度 ≥14。

## 本批 UNC

- **3424**：《哈珀新月刊》书名跨行（行 478 `(Harper's New Monthly` / 行 484 `Magazine)`），单行 quote 只覆盖前段。
- **3606**：仅为图14.04 图注「获奖名册封面，1885年」，源文无名册正式书名，label 取图注称谓。
- **3758**：1898 年赖利报告源文无正式标题（「一篇由赖利筹划的报告，主题是未来的设计教育」），label 取主题语，年份记入 label_alt 与 reason。
- **3557**：《技术史》卷5 副题「十九世纪后期，18501900」在源文为括注且 OCR 缺破折号。
- 多处源文与候选译名不合（如「哈珀彩色精装新图版圣经」vs 候选「哈珀插图版圣经」），一律从源文，候选写法进 `label_alt`。

## 队列余量

publication novel 余 **366** 项（已由 403 → 366）；institution 423、work 198、person 126、place 99、architecture 76、event 61、term 58、polity 47、archive 21、family 9、procedure 5。unit 待写回合计 **1489**，另 claim 391、evidence 428、relation 13 未动。
