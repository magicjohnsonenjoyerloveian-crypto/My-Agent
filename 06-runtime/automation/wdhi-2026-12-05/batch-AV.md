# Batch AV / AW — work 队列（书名型定位器首跑 + 收尾）

日期：2026-12-05 夜
范围：`unit_type=work`、`knowledge_match=novel`，共 **186** 项（AV 100 + AW 86）
结果：**184 写回**（`wrk-0847 … wrk-1030`），2 转 deferred；**work 的 novel 部分清零**

---

## 1. 为什么 work 要单独做定位器

work 队列与 institution 的根本差别：候选 label 多数不是「实体名」，而是**对作品的描述**
（「携鞋丘比特店铺标识」「麦价与周工资时间序列图」「沃伦鞋油猫照靴影广告」）。

用 `prepare_batch` 的三级命中（exact / 去括注 / 全库兜底）实测只能命中 **约 3%**：
源文里根本没有这个说法，只有图注和正文描述。继续用整名匹配必然大面积 deferred。

本批新建 `pipeline/locate_works.py`，改为「找源文对该作品的最规范称法」，锚点五级：

| 锚 | 做法 | 权重 |
| --- | --- | --- |
| 图号 | label 里「图8.13」→ 同号图注行（全库 269 条 `图X.YY：` 规范图注） | 100（图注行）/ 60（正文引用） |
| 题名 | label 里《…》→ 整名命中（含书名号 / 去书名号） | 80 |
| 拉丁名 | 括注或裸串中的拉丁标题 → 整名命中，忽略大小写与多余空格 | 70 |
| 中文主干 | 去括注、去书名号后的核心名 | 65 |
| 关键词 + bigram | 核心名切出的 2—4 字片段，以及 label+paraphrase+summary 的字符 2-gram 重合 | 8/片、min(2n, 50) |

两个关键设计（第一版没有、命中率只有 47/100）：

1. **锚点取自 `paraphrase` / `summary`，不只取 label。** 这两项是候选抽取时对该段原文的转写，
   天然带源文实词和图号——「赫格索石碑浮雕」的 paraphrase 里就有「图3.02」「Hegeso」「克里斯莫斯椅」。
   只用 label 时 53 项无命中，补上后 **0 项无命中**。
2. **块内优先**：候选来自 `locator` 声明的源块（如 `full3.md:L35-L46`），块内行必然与对象相关，
   加 12 分底分并按 bigram 排序。这是「描述性概括」型 label 的唯一可靠兜底。

首版 → 定版命中分布：CAP 6→25、LATIN 25→36、CORE 16→39、NONE 53→0。

---

## 2. 两批结果

| 批次 | 输入 | 写回 | deferred | 编号 |
| --- | --- | --- | --- | --- |
| AV | 100 | 98 | 2 | wrk-0847 … wrk-0944 |
| AW | 86 | 86 | 0 | wrk-0945 … wrk-1030 |

label 来源：**逐字 102 / 编者概括 84**。
`work_kind`：图 101 / 其他 75 / 文集 8。

「编者概括」全部按 changeset AJ 标注 `label_basis: 编者概括`，且 summary 正文写明
「源文未给专名，本卡 label 取编者概括名…」——这是这批最主要的写法，
因为海报、标识、纹样、室内这类对象源文只描述、不给名。

---

## 3. 本批修正最多的四类

**（1）候选译名与源文译名不符**（必须改，否则 label 与引文脱节）

| 候选 | 源文 |
| --- | --- |
| 白衣女人海报 | 《白衣女郎》 |
| 新裙子（The New Frock） | 《新连衣裙》 |
| 如此洁净（So Clean）肥皂广告 | 「阳光香皂」广告，标语「真干净」 |
| 博物馆咖啡馆（Café Museum） | 咖啡博物馆 |
| 蜗牛房间（Snail Room） | 蜗牛屋 |
| 苏格兰房间 | 苏格兰屋 |
| 工匠的房间（Chambre d'Artisan） | 工匠之家 |
| 斯托克莱宫 | 斯托克雷特宫 |
| 二十人社 | 二十人集团 |
| 希尔父子 | 希尔及其后代公司 |
| 罗孚安全自行车 | 「安全漫游者」自行车 |
| 玫瑰与银：瓷国公主 | 玫瑰色和银白色的组合：瓷国公主 |
| 堂吉诃德 | 堂·吉诃德（带间隔号） |
| 格拉斯哥美术协会 | 格拉斯哥美术学院 |
| 奥斯本庄园接待厅 | 奥斯本庄园官方接待处 |
| 山姆大叔征兵海报 | 「我需要你加入美军」 |
| 杂种狗（R.Mutt） | 源文即作「杂种狗」，照录并注明原为误译 |

**（2）源文图注才是规范题名**：work 的 quote 优先取 `图X.YY：` 图注行，
而不是正文叙述行——图注有作者、题名、材质、年代，是最干净的出处。
典型：图6.06 纽伦堡市盾形纹章、图8.06 舞蹈时刻、图9.09 白衣女郎、图18.04 单簧管。

**（3）OCR 形态照录，不代改**：
`AsAventuras de Zè Caipora`（缺空格 + Zè）、`语法的破坏—无线想象力一言论自由`（破折号作「一」）、
`‘桥’派宣言`（内层单引号）——label 必须与引文逐字一致，不能顺手「修好」OCR。

**（4）同一源行多个对象**：AW 里 `full19.md:72` 一行并列三张一战海报
（野人或家庭 / 远离美国 / 毁灭这只怪兽），各建一卡、同 quote 不同 label，
label 均在该行逐字命中——同一行不是同一对象，不按去重处理。

---

## 4. deferred（2 项）

| 候选 | 理由 |
| --- | --- |
| 三个新娘（The Three Brides，1893） | 全库无此名，full12 托罗普段落只述代尔夫特色拉油海报与象征主义兴趣 |
| Hearts Are Trumps小说广告 | 全库无「Hearts Are Trumps」及 Tom Hall 小说，full13 布拉德利段只述《小伙子》招贴与「双姝」 |

两项均在 `adj-AV.jsonl` 留了可复核的检索说明，不是静默丢弃。

---

## 5. 门禁

| 批次 | guard | body gate | processing | graph |
| --- | --- | --- | --- | --- |
| AV | 98/98 ALLOW | FAIL 0 | PASS (ok=18, warn=0) | 3050 卡 |
| AW | 86/86 ALLOW | FAIL 0 | PASS (ok=18, warn=0) | 3136 卡 |

产物：`worksheet-AV/AW.jsonl`、`review-AV/AW.tsv|jsonl`、`overrides-AV/AW.json`、
`adj-AV/AW.jsonl`、`decisions-AV/AW.jsonl`、`backup-AV/AW-pre.tar.gz`、`pipeline/locate_works.py`。

---

## 6. 账本与队列余量

- total 4834 / **applied 3099** / pending **1536** / blocked 36 / deferred **120** / dup 43
- 知识卡 **3136**：persons 1179 / terms 596 / **works 1025** / institutions 324 / places 9 / events 3
- 剩余 novel unit **291**：place 93 / architecture 71 / event 59 / polity 41 / archive 14 / family 9 / procedure 4
- undetermined 404：person 126 / publication 111 / institution 74 / term 55 / work 12 / place 6 / polity 6 / architecture 5 / archive 7 / event 2
- 另 potential_duplicate 6 / existing_target 3；claim 391、evidence 428、relation 13 未动

**work novel 清零**。按队列下一步是 **place 93**（同类描述性概括多，可复用 locate_works 的块内优先逻辑）。
全程未 commit。
