# Batch BB · 14 项 archive 候选：语义重裁决 + 全库查重

- 日期：2026-12-05 23:02
- 指令：「14 项按语义重裁决，看会不会重复」
- 输入：`worksheet-BB-archive.jsonl`（14 项，账本均 `candidate_type=unit / unit_type=archive / km=novel / state=pending`）
- 结论：**14 项语义上全部不是 archive，重裁决为 work；全库查重 0 项真重复**，已按裁决落卡 `wrk-1031 … wrk-1044`。

---

## 一、为什么不是 archive（重裁决依据）

契约 §6.2 定义：`archive` 是**实体档案单位**——必填 `custodian_ref`（保管方）+ `custody_kind`
（自管/代管/寄管/失管），并靠 `holdings[]`（保管条目）、`entries[]`（刊录条目）描述一批材料。
这 14 项全是**单件文献**：手抄本、福音书、绘画集、书信、条约、法规。它们既没有保管方，
也没有藏品清单，而是「被保管的那一件」本身。

按 **changeset I 的 FRBR 约定**（书目条目：书名/篇名/刊名建 `work`，只需 `work_kind`，
不建 publication），单件文献应归 `work`。抽取器把「文献内容」误标成「文献档案单位」，
属于类型误判，不是字段缺口——因此不需要改契约、不需要补枚举，只是把候选归位。

机制上零障碍：`agent_guard.check_apply` 用 `effective_type = unit_type or payload_type`，
落卡传 `--unit-type work` 即覆盖账本里的 archive；`build_decisions` 按 `DIRS['work']` 生成
`works/wrk-NNNN.yaml`。AL–AP（publication→work）已有同类先例，零回归。

---

## 二、14 条语义裁决

| # | candidate | 原 label | 裁决 | work_kind | label 处置 | 依据行 |
|---|---|---|---|---|---|---|
| 1 | 0090 | 凯尔经 | work | 其他 | 逐字 | 个人附记 full.md:51 |
| 2 | 0492 | 维吉尔梵蒂冈抄本 | work | 其他 | 逐字（图3.07 图注） | full3:111 |
| 3 | 0596 | 维拉尔绘画集 | work | 其他 | **编者概括**（源文只作「…的绘画集」） | full4:94 + 96 |
| 4 | 0615 | 杜罗之书（Book of Durrow） | work | 其他 | **回源改译名 → 杜若经** | full4:106 |
| 5 | 0616 | 林迪斯法恩福音书（…） | work | 其他 | 逐字（同 106 行各建一卡） | full4:106 |
| 6 | 0621 | 贝里公爵的豪华祈祷书 | work | 其他 | **回源改译名 → 豪华时祷书** | full4:113 + 115 |
| 7 | 0944 | 达·芬奇致米兰公爵申请信 | work | 其他 | **编者概括**（源文只作「申请信」） | full6:67 |
| 8 | 1111 | 韵文圣诗（Psalter-Hymnal） | work | 其他 | 逐字 | full6:295 |
| 9 | 1359 | 新历史与好政府（图7.03所引手稿） | work | **史书** | 逐字，去编者括注 | full7:56 + 85 |
| 10 | 1374 | 新西班牙风物通志 | work | **方志** | 逐字 | full7:67 + 77 |
| 11 | 1452 | 艾穆孜纳玛（Hamzanama）插图手抄本 | work | 其他 | 逐字，去括注 | full7:278 |
| 12 | 1556 | 神奈川条约（Convention of Kanagawa） | work | 其他 | 逐字，去括注 | full7:393 |
| 13 | 1910 | 美英巴黎条约（1783…） | work | 其他 | 逐字，去括注 | full8:531 |
| 14 | 1911 | 美国1790年专利法（来源所指） | work | 其他 | **编者概括**，去编者括注 | full8:533 |

- label 逐字 11 / 编者概括 3（0596、0944、1911，均按 changeset AJ 打 `label_basis: 编者概括`，
  summary 含「源文未给专名」）；改写 7 条，原候选写法自动进 `label_alt`。
- 两处译名订正按项目惯例「先回源核译名」：源文 L106 作《**杜若经**》(Bookof Durrow)、
  L113/L115 作《贝里公爵的**豪华时祷书**》(Les Très Riches Heuresdu Duc de Berry)，
  候选的「杜罗之书」「豪华祈祷书」均非源文写法。
- 条约、法规按「文书文献」归 work（work_kind=其他）；若要另建「条约签署 / 专利法颁布」
  事件卡，属独立 event 候选，与本次不冲突（本次 label 指文书本身，非事件）。
- 图 4.05 图注年份 1485—1489 与正文 1412—1416 不一致，属源文自身差异，按
  source_backed_only 照录、不外部核验、不调和。

---

## 三、查重结论：**0 项真重复**

方法（新脚本 `pipeline/dedup_check.py`，避开内联 heredoc 反斜杠改写）：
全库 3398 张卡的 `label` + `label_alt[].value` 逐个关键词匹配（中文主干 + 拉丁/英文原名），
再查账本 3360 项 applied 候选的同名项，并列同源文件已有卡供人工复核。
**A/B 命中的 12 处全是「相关但不同对象」**，逐条判定如下：

| # | 命中 | 判定 |
|---|---|---|
| 1 凯尔经 | A 0 / B 0 | 无重复 |
| 2 维吉尔梵蒂冈抄本 | `per-0394` 维吉尔（人）、`wrk-0147` 维吉尔田园诗集；`cand-1706`(person)、`cand-1707`(1757 巴斯克维尔版合刊) | 作者 / 另一部作品 / 另一版本，非这份约 400 年抄本 |
| 3 维拉尔绘画集 | `per-0128` 维拉尔·德·奥内库尔（人）、`wrk-0851` 维拉尔永动机图 | 作者 / **该集中的一幅图**（整体 vs 部分），非重复 |
| 4 杜若经 | A 0 / B 0 | 无重复 |
| 5 林迪斯法恩福音书 | A 0 / B 0 | 无重复 |
| 6 豪华时祷书 | `per-0134` 贝里公爵（赞助人） | 人 ≠ 书，非重复 |
| 7 申请信 | A 0 / B 0 | 无重复 |
| 8 韵文圣诗 | `wrk-0266`「Psalter / 圣诗集（Psalter，Essex House，1902）」、`cand-2434` | **同名不同物**：1902 年 Essex House 版 vs 1480 年前后梅蒂奇家族手稿；刻意不以 Psalter 作 label 以免混淆 |
| 9 新历史与好政府 | `per-0320` 古阿曼·波马·德·阿亚拉（作者/绘者） | 人 ≠ 书，非重复 |
| 10 新西班牙风物通志 | `per-0321` 贝尔纳迪奥·德·萨哈贡（作者） | 人 ≠ 书，非重复 |
| 11 艾穆孜纳玛 | A 0 / B 0 | 无重复 |
| 12 神奈川条约 | A 0 / B 0 | 无重复 |
| 13 美英巴黎条约 | A 0 / B 0 | 无重复 |
| 14 专利法 | `cand-3266` 帕尔默假腿（1846专利图语境，term） | 仅「专利」二字巧合，无关 |

结论：14 项均可安全新建，**无一需要 `duplicate_skipped`**。

---

## 四、落卡结果

- 备份：`backup-BB-pre.tar.gz`（2.2M，含 03-processing + 04-knowledge）
- `overrides-BB.json` → `adj-BB.jsonl` → `decisions-BB.jsonl` → `apply_decisions.py --batch BB`
- guard **14/14 ALLOW**｜body gate **FAIL 0**｜processing `RESULT: PASS (ok=18, warn=0, error=0)`｜graph **3411** 卡
- 账本：total 4834 / applied **3374** / pending **1258** / blocked 36 / deferred 123 / dup 43
- 卡片：works **1039**（+14）／polities 41／architectures 71／events 59／institutions 324／places 102／terms 596／persons 1179

---

## 五、队列余量

- **archive 通道 novel 清零**。剩余 novel unit **13**：family 9 / procedure 4。
- 另有 `undetermined` 里 **7 项 archive**（非 novel），同样是单件文献误标，可用本批同法
  （语义重裁决为 work + 全库查重）处理。
- claim 390 / evidence 20(novel) + 220(undetermined) / relation 13 未动，按既定次序
  「先清 unit，再单开一轮 schema 提案」。
- 三道门禁全 PASS，未 commit / 未 push。
