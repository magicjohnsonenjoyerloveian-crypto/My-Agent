# Batch BC（novel unit 收官）· family 9 + procedure 4 —— novel unit 通道清零

> 注：`batch-BC.md` 是早期 B/C 阶段的遗留档案（total 4821 时期），本批报告另立此文件，勿混。

- 日期：2026-12-05 23:30
- 指令：「继续跑，剩下 13 项 novel 一起跑完」
- 输入：`worksheet-BC.jsonl`（`worksheet-BB-family.jsonl` 9 项 + `worksheet-BB-procedure.jsonl` 4 项）
- 结果：**12 张落卡（fam-0001…0008、prc-0001…0004）+ 1 项 `duplicate_skipped`**。
  **剩余 novel unit = 0**，十类 unit 的 novel 通道全部清零。

---

## 一、查重结论：13 项中 1 项真重复

沿用 BB 的 `pipeline/dedup_check.py`（本批新增 `--full` 开关控制同源文件明细）。
全库 3412 张卡 `label`+`label_alt`、账本 3374 项 applied、同源文件三层检索。

| candidate | 命中 | 判定 |
|---|---|---|
| **1174 艾尔塞维尔家族** | `ins-0070` **label 完全相同**「艾尔塞维尔家族」（别名「艾尔塞维尔家族出版企业」），**同一源行 full6.md:446**；`per-0269` 路易斯·艾尔塞维尔 | **真重复 → `duplicate_skipped`**。ins-0070 已把「家族 / 其出版企业」合并承载，同 label、同行、同实体，不另建 family 卡 |
| 1201 松奇诺印刷家族 | `ins-0071`「松奇诺」（别名「松奇诺家族印刷厂」），同行 454 | **非重复**：ins-0071 指印刷厂机构，本卡指「一位父亲和两个儿子」的家族，同一源行两个不同对象（AW/BB 同行多对象先例） |
| 0662 巴努·穆萨兄弟 | `per-0142/0144/0145` 三兄弟各一张 person 卡 | 家族成员，非家族本身 |
| 0925 梅蒂奇家族 | `ins-0033` 梅蒂奇出版社 | 出版社 ≠ 家族 |
| 1529 德川家族 | `per-0346` 德川家康、`pol-0037` 德川幕府、`trm-0280` 锁国政策 | 人 / 政体 / 政策 |
| 1683 威治伍德家族 | `per-0387` 约书亚·威治伍德 | 人 |
| 1846 迪多家族 | `ins-0040` 迪多铸字厂、`per-0429` 弗朗西斯·迪多、`trm-0336` 迪多字体 | 厂 / 人 / 字体 |
| 3852 / 4293 / 4312 | 波萨达、蒙台梭利、吉尔布雷斯的 person 卡与相关传记 work | 人 / 著作 |
| 0620 / 2676 / 4068 | A 0 / B 0 | 无重复 |

---

## 二、family 8 张

契约 §6.1：family **顶层无必填字段**，`members[]` / `alliances[]` / `custody[]` 容器均可选
（校验器 `CONTAINERS` 第三项为 `False`）。源文对这批家族多为「提及」而非成员/联姻/保管记载，
按 source_backed_only **不写 members**，只落 label + provenance + summary，不编造世代与亲属关系。

| cid | 落卡 label | 处置 | 源行 |
|---|---|---|---|
| 0620 | 林堡三兄弟 | 编者概括（源文作「林堡家（Limbourgs）的三兄弟」，无专名） | full4:115 |
| 0662 | 巴努·穆萨兄弟 | 回源去「三」→ 源文逐字；+ 行 173（《精巧装置之书》） | full4:171,173 |
| 0925 | 梅蒂奇家族 | 逐字 | full6:33 |
| 1201 | 松奇诺印刷家族 | 编者概括（源文仅「松奇诺（Soncinos）」地名/厂名） | full6:454 |
| 1529 | 德川家族 | 逐字 | full7:360 |
| 1683 | 威治伍德家族 | 逐字 | full8:85 |
| 1846 | 迪多家族 | 逐字；+ 行 462（铸字厂与两子） | full8:460,462 |
| 2676 | 哈布斯堡(Hapsburg）家族 | 照录带括注写法（OCR 半角 `(` + 全角 `）`） | full11:130 |

逐字 6 / 编者概括 2；`label_alt` 自动保留候选原名 5 条。
`fam-0002` 的 summary 引文曾被 `frag_around` 硬切在拉丁名中间（`(Ahma`），已重写收口为
「…伊本·穆萨伊本·夏奇拉……」并复跑三道门禁确认。

---

## 三、procedure 4 张

契约 §6.12：`procedure_kind` 必填（取「其他」），`steps[].seq` 从 1 连续（C1），
每步 `action` 取源文逐字片段、`evidence_ref` 用 `unresolved: 源文行 N …`
（库内 evidence unit 为 0，按 AJ 的 ref 口径；C3 不记单次日期与参与者）。

| cid | 落卡 label | steps | 源行 |
|---|---|---|---|
| 3852 | 波萨达的锌版蚀刻方法（编者概括） | 2：耐酸蜡笔在锌版上画画 → 酸腐蚀掉画面其他部分 | full15:38 |
| 4068 | 柯夫塔加莉（koft gari） | 1：在钢铁上镶金 | full16:79 |
| 4293 | 蒙台梭利教育环境的配置（编者概括） | 3：小桌椅替代办公桌 → 多彩棒/立方体/片状物教具 → 橱柜与自洁水池 | full17:378,380,382 |
| 4312 | 动作研究 | 2：延时拍摄拍下工人动作 → 分解动作找无用动作 | 图注 full17:462 + 正文 466 |

4293 的源文是「抛弃办公桌 → 随时间推移创造体系 → 为日后教育环境还设计了…」的推进叙述，
故按源文顺序记 3 个配置环节；未伪装成带日期/参与者的单次事件（C3）。
4312 主引文取干净的图注行（含逐字 label「动作研究」），步骤依据放在正文 466 行。

---

## 四、落卡结果

- 备份 `backup-BC-pre.tar.gz`（2.2M）｜`overrides-BC-{family,procedure}.json` → `adj-BC.jsonl`
  → `decisions-BC.jsonl` → `apply_decisions.py --batch BC`
- guard **12/12 ALLOW**｜body gate **FAIL 0**｜processing `RESULT: PASS (ok=18, warn=0, error=0)`｜graph **3423** 卡
- 账本：total 4834 / applied **3386** / pending **1245** / blocked 36 / deferred 123 / dup **44**
- 卡片：families **8**、procedures **4**（本库首批）、works 1039 / polities 41 / architectures 71 /
  events 59 / institutions 324 / places 102 / terms 596 / persons 1179

---

## 五、队列余量（里程碑）

- **novel unit = 0**。十类 unit（person / term / work / institution / place / event / architecture /
  polity / family / procedure，含 archive 归位）的 novel 通道全部清零。
- 剩余 pending **1245**：novel **410**（claim 390 / evidence 20，**非 unit**）、
  undetermined **624**（unit 404 / evidence 220）、potential_duplicate 195、existing_target 16。
- `undetermined` 的 unit 404 里含 **archive 7**（单件文献误标，可用 BB 同法处理）、
  publication 111、person 126 等，均需 km 复核而非直接落卡。
- claim / evidence / relation 按既定次序「先清 unit，再单开一轮 schema 提案」；
  relation 13 仍无 writer / index / 字段契约。
- blocked 36（含 4 项 publication 可重裁决为 work、civilization 字段未定义等）、deferred 123 未动。
- 三道门禁全 PASS，未 commit / 未 push。
