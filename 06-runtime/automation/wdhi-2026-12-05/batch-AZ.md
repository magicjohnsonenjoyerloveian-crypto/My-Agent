# Batch AZ · architecture（71 项，novel 全部清零）

- 日期：2026-12-05 22:35
- 输入：`worksheet-AZ.jsonl`（`prepare_batch --types architecture --km novel`，71 项）
- 写回：**71**，`ach-0001 … ach-0071`（本库首批建筑卡）；deferred 0
- guard：71/71 ALLOW｜body gate FAIL 0｜processing `RESULT: PASS (ok=18, warn=0, error=0)`｜graph **3356** 卡
- 账本：total 4834 / applied **3319** / pending **1313** / blocked 36 / deferred **123** / dup 43

## 契约缺口：changeset AJ-2

原 `function_primary` 枚举（居住/祭祀/行政/仓储/防御/生产/交通/未载）覆盖不了本批：

| 类型 | 本批实例 |
|---|---|
| 博览/展览场馆 | 水晶宫、工业圣殿、1878 机器画廊、1889 机械馆、1888 哥本哈根主展馆、达尼丁展览建筑、分离派展览馆、陶特玻璃展台、立体派宅院、婚礼塔、布雷拉宫 |
| 商业建筑 | 蓬马歇百货、阿姆斯特丹证券交易所、柳茶茶馆、艾薇拉照相馆 |
| 教育 / 医疗 / 公园 | 格拉斯哥艺术学院 / 普科斯多夫疗养院 / 戈埃尔公园 |

按 AJ-1，「未载」仅当源文确无线索才可用；填「未载」属谎报，填「行政」「生产」又属错归。故按 AJ-2 扩为
**居住 / 祭祀 / 行政 / 仓储 / 防御 / 生产 / 交通 / 展示 / 商业 / 教育 / 医疗 / 其他 / 未载**，
并补 `site_ref` 缺卡写法（源文载地点而库内无 plc 卡时写 `unresolved: 源文载「X」，库内无 plc 卡`，不得改称「源文未载」）。
文档：`contract-changeset-AJ2.md`；备份 `backup-AJ2-contract-pre.tar.gz`。校验器不校验枚举，零回归。

## 新增工具：`pipeline/adj_arch_data.py`

architecture 的必填字段是复合的（`site_ref` + `function_primary` + `condition` + `construction_phases[]`），
`adj_entity_data.py` 的单 kind 模型装不下。新脚本按「Agent 给字段、脚本只组装与校验」分工：

- 校验 `function_primary` / `condition` / `change_kind` 三个枚举、`site_ref` 的 `plc-`/`unresolved:` 形式、
  `construction_phases` 非空；
- label 逐字校验（`basis=编者概括` 时放宽，summary 自动以「源文未给专名」起头）；
- 自动补 `footprint_area` / `storey_count: null`、`sponsor_ref: null`、`evidence_ref: unresolved: 源文未载`。

同时改 `apply_decisions.py`：`yaml_block()` 递归渲染，支持 `construction_phases[].period` 这类 dict-in-list（原先会打印 Python repr）。

## 字段分布

| 字段 | 分布 |
|---|---|
| `function_primary` | 居住 29 / 祭祀 14 / 展示 14 / 商业 5 / 交通 2 / 行政 2 / 生产 2 / 教育 1 / 医疗 1 / 其他 1 |
| `condition` | 未载 70 / 存 1（圣家族大教堂，源文称至今仍未完工） |
| `site_ref` | plc- 7 / unresolved 64 |
| `construction_phases[0].period.from` | 有年份 39 / null 32 |
| `change_kind` | 始建 50 / 未载 20 / 扩建 1（圣家族大教堂，高迪 1883 接手续建至 1926） |
| `label_alt` | 55 |
| 多条 provenance | 8（正文 + 图注） |
| label_basis=编者概括 | 5 |

`site_ref` 只 7 项能落到卡：克诺索斯宫殿→plc-0004、托普卡皮/苏丹艾哈迈德/苏雷曼尼亚→plc-0038（君士坦丁堡）、
奥地利议会大厅→plc-0099（环城大道）、分离派展览馆→plc-0088（维也纳）、凯鲁万大清真寺→plc-0056。
其余 64 项地点（巴黎、伦敦、布鲁塞尔、巴塞罗那、格拉斯哥、芝加哥、慕尼黑、达姆施塔特、赫尔辛基、纽约、魁北克、达尼丁、爪哇、吉萨、雅典…）库内无 plc 卡，按 AJ-2 写 `unresolved: 源文载「X」，库内无 plc 卡`，不外部补卡。

## label：逐字 66 条、编者概括 5 条

改写 47 条，主要是三类：

1. **候选用编者概括名，源文另有写法**：`秦始皇帝陵`→**西安帝陵**、`桂尔公园`→**戈埃尔公园**、`维森斯之家`→**卡萨·文森**、`卡尔维特之家`→**卡萨·卡尔文特**、`巴特罗之家`→**卡萨·巴特罗**、`圣家堂`→**圣家族大教堂**、`山屋`→**希尔住宅**、`柳树茶室`→**柳茶茶馆**、`埃尔维拉照相馆`→**艾薇拉工作室**、`斯托克莱宫`→**斯托克雷特宫**、`弗龙特纳克酒店`→**弗兰特纳克饭店**、`塔塞尔住宅`→**塔塞尔公馆**、`布鲁门韦夫住宅`→**居住的房子**、`贝朗热公寓`→**贝郎榭公寓**、`汤恩比馆`→**汤恩比大厦**、`奥地利议会大厦`→**奥地利议会大厅**、`佩里克罗夫特住宅`→**佩里克罗夫特屋**、`AEG涡轮机厂`→**涡轮机工厂**、`巴黎博览会开罗街道复制景观`→**开罗街道**、`立体派之家`→**立体派宅院**。
2. **同一对象两种源文写法，取正文、另一写作 label_alt**：蓬马歇（正文）/蓬巴歇（图11.01）、机器画廊（1878）/机械馆（1889）、凯鲁万大清真寺/奥卡巴清真寺。
3. **源文专名被括注切开时照录**：`斐斯托斯（Phaistos）宫殿群`、`苏丹艾哈迈德（Ahmed）清真寺`、`苏雷曼尼亚（Suleymaniye）清真寺`、`罗马-瑟其（Rome-Cerchi）发电厂`、`古德曼与萨拉齐(Goldman & Salatsch)男士用品店`（库内已有 59 张 label 带拉丁括注的先例）。

**编者概括 5 条**（源文确无专名，按 changeset AJ 标注）：克诺索斯宫殿（源文「其宫殿位于克诺索斯」）、
1888 年哥本哈根博览会主展馆（源文「这次博览会的主场馆是由马丁·厄若普设计」）、伯恩斯住宅（源文「他在这里设计了自己的家」）、
维也纳分离派展览馆（源文「奥布里兹设计了一座专门用于『分离派』展览的建筑」）、达尼丁展览建筑（图注仅称「展览建筑」）。

## 几处判定说明

- **凡尔赛宫镜厅**：源文只在与 1688 年玻璃板材工艺的关联中提到，无营建年代、无独立功能描述，`function_primary` 取「居住」（宫殿内厅）、`change_kind` 取「未载」，summary 已注明。
- **1878 机器画廊 / 1889 机械馆**：同名 Galerie des Machines 的两届不同建筑，源文分别写作「机器画廊」「机械馆」，各建一卡、不合并。
- **泰姬陵**：源文只说「是可以与之对比的另一建筑工程，它由印度沙贾汗建成」，未载功能与年代；`function_primary` 取「祭祀」（源文与 label 均作「陵」），`period` 置 null 并在 note 说明。
- **圣家族大教堂**：`condition` 取「存」、`change_kind` 取「扩建」，依据是源文「高迪从 1883 年一直工作到 1926 年他去世」「至今仍未完工」。
- 图注优先：水晶宫（图9.03）、红屋（图10.01）、塔塞尔公馆（图12.01）、格拉斯哥艺术学院（图12.14）、罗比住宅（图13.11）、达尼丁展览建筑（图14.16）、蓬马歇（图11.01）、埃菲尔铁塔（图11.02）均以图注为主引文或附加引文。

## 队列余量

architecture 的 novel 部分清零。剩余 novel unit **68**：polity 41 / archive 14 / family 9 / procedure 4。
非 novel：undetermined 399、potential_duplicate 3、existing_target 3；claim 391 / evidence 428 / relation 13 未动。
三道门禁全 PASS，未 commit。
