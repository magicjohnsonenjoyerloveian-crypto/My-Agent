# Batch AR — institution 第二批（120 项取 38 项写回）

- 日期：2026-12-05
- 输入：`worksheet-AR.jsonl`（120 项 institution / km=novel）
- 裁决：`adj_entity_data.py` → `adj-AR.jsonl`（38 项）+ `overrides-AR.json`（10 项 Agent 逐条对名）
- 备份：`backup-AR-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **38 / 120** |
| 分配 ID | `ins-0028 … ins-0065` |
| guard | 38/38 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0) |
| 账本 | total 4834 / applied **2656** / pending **2005** / blocked 36 / deferred **94** / dup 43 |

## 关键发现：机构类候选的 label 多数不是源文写法

本批 120 项里，只有 38 项（32%）的 label 在源文里逐字存在；其余 82 项的候选名是**编者/Agent 概括出的机构称谓**，与书中写法不同，例如：

| 候选 label | 源文写法 |
| --- | --- |
| 法国皇家印刷局 | 皇家印刷局（1640 年路易十三设立） |
| 塞佛尔陶瓷工厂 | 塞夫勒（Sèvres） |
| 凯尔姆斯科特印刷所 | 凯尔姆斯哥特印刷厂 |
| 拉斐尔前派兄弟会 | “拉斐尔前派兄弟会”（带引号，同行有 Pre-RaphaeliteBrotherhood） |
| 维也纳工作室 | 维也纳工作室（Wien 章内叙述，非专名括注形式） |

这不是脚本能自动兜的：institution 的 `label ⊆ quote` 是硬约束，而「哪个短语才是书中对该机构的称呼」需要逐条读源文裁决。

## 已做的自动化尝试（结论：不可靠）

- 用候选括注里的拉丁名反查源文的本地写法：120 项里修好 1 项（凯尔姆斯哥特印刷厂），误配 6 项（托普哈内铸造厂→阿里斯多芬、沃伦鞋油公司→沃伦·查普尔、埃拉尔钢琴制造商→杰拉德·梅内尔 等），已默认关闭。
- 用字符共现率找候选行：能为 53/82 项给出「很可能对应的源行」，但其中相当一部分命中是泛词（"印刷所"、"工作室"、"第十五"、"艺术协会"），仍需逐条看原文才能定 label。

## 队列余量

institution 余 **360**（含本批未写的 82）；work 198、person 126、publication 113、place 99、architecture 76、event 61、term 58、polity 47、archive 21、family 9、procedure 5。unit 待写回合计 **1253**。
