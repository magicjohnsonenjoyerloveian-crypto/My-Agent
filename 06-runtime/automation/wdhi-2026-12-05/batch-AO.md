# Batch AO — publication → work（第四批 150 项）

- 日期：2026-12-05
- 输入：`worksheet-AO.jsonl`（150 项 publication / km=novel，第14—17章加拿大澳新·其他地区·亚非·欧美现代）
- 定位：`pipeline/locate_citations.py` → `loc-AO.jsonl`（133 自动 / 17 Agent 逐条查源文）
- 裁决：`pipeline/adj_al_data.py` → `adj-AO.jsonl` → `decisions-AO.jsonl`
- 备份：`backup-AO-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **149 / 150**（deferred 1、blocked 0） |
| 分配 ID | `wrk-0598 … wrk-0746` |
| guard | 149/149 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0, error=0) |
| graph | 卡 2531 张、边 7 条、孤立 2517 |
| 账本 | total 4834 / applied **2494** / pending **2171** / blocked 36 / deferred **90** / dup 43 |

`work_kind`：其他 128、史书 16、文集 3、图 2。

## 定位器再加固（本批新增）

- **中文短名可匹配**：`keys_for()` 与 `find()` 原先按「归一化长度 ≥6」过滤，把所有 2—5 字的中文书名/刊名（《申报》《太阳》《点石斋画报》）一律丢弃，导致整类中文条目必然 NO_HIT。现允许中文 key 长度 ≥2，但只认**整名相等**（`score == 3.0`），避免短名乱配；拉丁短名仍放弃。
- 定位率随之从 121/150 回到 133/150。

## 本批 UNC / deferred

- **cand-wdhi-4083（博斯 1886 年工业教育小册子）转 deferred**：源文（`full16.md:102`）只作“帕拉马森纳·博斯…在1886年出版了一本小册子，其内容包括呼吁孟加拉提供更好的技术教育……”，未给标题；source_backed_only 下不构造书名。
- **3822**：文集条目的出版项在源文被截断为“London and New”。
- **3980**：`Abou Naddara: Organe de la Jeunesse d'Egypte` 副题跨行截断，label 只取刊名主体 `Abou Naddara`。
- **4271 / 4273**：源文中文名（《关于家具》《德国的装饰艺术运动》）与候选拉丁名（`À propos du mobilier`、`Étude sur le mouvement d'art décoratif en Allemagne`）并存，从源文中文名，拉丁写法入 `label_alt`；4273 源文 OCR 作 `leMouvement`。
- **3878 / 4094**：源文图注/正文只有中文名（《面孔和面具》《梵语语法》），拉丁名未见于该行。

## 队列余量

publication novel 余 **216**；institution 423、work 198、person 126、place 99、architecture 76、event 61、term 58、polity 47、archive 21、family 9、procedure 5。unit 待写回合计 **1344**，另 claim 391、evidence 428、relation 13。
