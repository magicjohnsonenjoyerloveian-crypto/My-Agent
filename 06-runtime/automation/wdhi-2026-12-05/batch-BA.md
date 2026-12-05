# Batch BA · polity（41 项，novel 全部清零）

- 日期：2026-12-05 22:41
- 输入：`worksheet-BA.jsonl`（`prepare_batch --types polity --km novel`，41 项）
- 写回：**41**，`pol-0001 … pol-0041`（本库首批政体卡）；deferred 0、blocked 0
- guard：41/41 ALLOW｜body gate FAIL 0｜processing `RESULT: PASS (ok=18, warn=0, error=0)`｜graph **3397** 卡
- 账本：total 4834 / applied **3360** / pending **1272** / blocked 36 / deferred **123** / dup 43

## 新增工具：`pipeline/adj_pol_data.py`

polity 必填 `authority_bearer_refs` + `legitimation`，且 refs 须解析至 `per-`/`ins-`/`fam-`/`pol-` 或以
`unresolved:` 起头（§6.3 P1）、`seat_ref` 须 `ach-` 或 `unresolved:`（P3），单 kind 模型同样装不下，故按
`adj_arch_data.py` 的分工另写：

- overrides 为 dict 型：`label / line / bearer / legit / note / seat / succession / fiscal / extra / basis / alt / summary`；
- 校验 `legitimation`、`succession_rule`、`fiscal_basis` 三个枚举，`bearer` 与 `seat` 的 ref 形式，`jurisdiction_note ≤120` 字；
- 可选字段按「源文载了才写」处理：`succession_rule` 1、`jurisdiction_note` 6、`seat_ref` 8、`fiscal_basis` 0
  （不写空列表——`[]` 在 §6.3 P2 里是「明示无辖域」，不能当占位）；
- label 逐字校验（`basis=编者概括` 放宽），summary 由 `frag_around(…, 110)` + extra 组装，末尾单个「依据：行 N」。

同时新增 `pipeline/dump_review.py`：按 worksheet 打印 locator 块全文 + 命中行，供逐条审阅（本轮 41 条分两段读）。

## 字段分布

| 字段 | 分布 |
|---|---|
| `legitimation` | 未载 **39** / 世袭 1（贝宁）/ 征服 1（镰仓幕府） |
| `authority_bearer_refs` | 全部 `unresolved:`（0 个 per-/ins-/fam-/pol- 可解析） |
| `seat_ref` | unresolved 8（君士坦丁堡、汴梁/临安、昆比撒勒、克久拉霍、库马西、特诺奇提特兰、库斯科、伊斯坦布尔） |
| `jurisdiction_note` | 6（罗马帝国、塞尔柱、阿尔图格、奥斯曼、阿兹特克、印加） |
| `succession_rule` | 父死子继 1（贝宁） |
| `label_alt` | 12 |
| 多条 provenance | 9（正文 + 同一段另一行） |

`legitimation` 39 项取「未载」不是偷懒：本书是设计史，除贝宁（王位两传其子）与镰仓（战事胜利后立军事政府）
外，其余政体源文全篇不言权力正当性来源。按 changeset AJ，「未载」只能在源文确无线索时用，且须在 summary 交代——
本轮 summary 均由源文原句 + 一句事实构成，没有推定任何正当性类型。

## label：逐字 41、编者概括 0

改写 21 条，两类：

1. **候选用「本名（拉丁）」形式，源文括注位置不同 → 照源文断法**：`昌德拉王朝（Chandela）`→**昌德拉（Chandela）王朝**、
   `托勒密王朝（Ptolemaic）`→**托勒密（Ptolemaic）王朝**、`法蒂玛王朝（Fatimid）`→**法蒂玛（Fatimid）王朝**、
   `穆拉比特王朝（Almoravid）`→**穆拉比特（Almoravid）王朝**、`马里帝国（Mali）`→**马里（Mali）帝国**、
   `阿兹特克政权`→**阿兹特克（Aztecs）**。
2. **候选用编者概括/夹注，源文另有写法**：`贝宁王国（埃多语地区）`→**贝宁**、`印加帝国`→**印加**、
   `室町幕府`→**室町(Muromachi)时代**（源文无「室町幕府」一词，只有「新的幕府时代室町(Muromachi)时代」）、
   `马木路克苏丹国（Mamluk Sultanate）`→**马木路克苏丹(MamlukSultanate)**（OCR 无空格，照录）、
   `奥地利帝国（本章1804起语境）`→**奥地利帝国**。其余 10 条只删去括注（拉丁名移入 `label_alt`）。

## 几处判定说明

- **同盟国 / 协约国**：非国家而是国家集团，但源文将其作为交战一方的主体叙述（成员、加入、击败），
  按 polity 建卡；`authority_bearer_refs` 逐一点名成员国并写 `unresolved: …库内尚无对应 pol 卡`，不合并、不虚指。
- **贝宁**：`legitimation` 取「世袭」、`succession_rule` 取「父死子继」，依据是源文「王位从伊瓦尔开始传给他的儿子—征服者奥佐拉，后又传给了奥佐拉的儿子埃希基」，两代相接，非推定。
- **镰仓幕府**：`legitimation` 取「征服」，依据是源文「在长期的部落战争中胜利后，在镰仓建立了一个军事政府」＋「长期军事力量割据」。
- **室町 / 德川幕府**：源文只述将军开启幕府与权力转移，未言正当性，故仍取「未载」，仅 `authority_bearer_refs` 记足利尊氏 / 德川家康。
- **印度诸王朝同段并列**（罗湿陀罗拘陀、瞿折罗－普腊蒂哈腊、波罗）：同一行 126 三人并称，各建一卡、同 quote 不同 label；
  罗湿陀罗拘陀改以行 130（棉花经济）为主引文，并列句作附加行。
- **阿拔斯 / 塞尔柱同段**：行 163 的 `(10401157 年)`、`(the Abassid dynasty）` 为 OCR 原样，照录不改。
- 图注未用于本批：polity 的图注极少且不提供政体字段，故主引文一律取正文。

## 队列余量

polity 的 novel 部分清零。剩余 novel unit **27**：archive 14 / family 9 / procedure 4。
非 novel：undetermined **404**、potential_duplicate 3、existing_target 3；claim 390 / evidence 438 / relation 13 未动。
三道门禁全 PASS，未 commit。
