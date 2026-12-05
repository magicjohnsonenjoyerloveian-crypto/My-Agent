# Batch AF — term 首批（100 项）

- 日期：2026-12-05
- 选批：`prepare_batch.py --size 100 --types term --km novel`，队列顺序取到 100 项（term）。
- 定位：`make_dossier.py` → `dossier-AF.txt`（100 项、22477 字符）。
- 结果：**applied 86 / deferred 14 / blocked 0**；unit_id `trm-0062 … trm-0147`。
- guard `86/86 ALLOW`；落卡 86 张；body gate `FAIL lines = 0`；processing gate `PASS (ok=18, warn=0, error=0)`；graph 卡 1514。

账本（写回后）：total 4834 / applied **1477** / pending **3212** / blocked 36 / deferred **66** / duplicate_skipped 43。

## 管线改动（本批新增，非契约改动）

`build_decisions.py` 增加 term 分支：term 卡的叙述出口是 `definition`，**不写 `summary`**（body 模板 top_allowed 不含 summary，写了会判越界）。依据断言从 `summary` 移到 `definition`，其余逻辑不变。

## 本批确立的一条裁决规则（需用户追认）

**考古学文化类 term 的 `term_kind` 统一落「其他」。**
`term_kind` 枚举为 官名/地名/制度名/器物名/概念/其他，无「考古学文化」专值；`field-audit-v0.1.md` #30 明确「已有‘其他’，保持；已有开口」。据此本批把乌鲁克文化、哈拉帕（Harappan）文化、磁山文化、裴李岗文化、瓮棺文化、哈尔斯塔特文化、拉坦诺文化、罗马铁器时代、日耳曼铁器时代共 9 项落「其他」，并在每条 reason 中注明。

- 若不接受：需在契约 §6.11 增加枚举值（属受保护文件，走 contract-changeset 流程），这 9 张卡的 `term_kind` 再回改。
- 此前这些项一直挂 blocked，正是卡在这个枚举缺口上。

## label 改写（源文无候选逐字形式）

| candidate | 候选 label | 采用 label | 说明 |
| --- | --- | --- | --- |
| 0337 | 哈拉帕文化 | 哈拉帕（Harappan）文化 | 取含拉丁括注的逐字串，避免与哈拉帕城混同 |
| 0384/0385/0386 | 儒家思想/道家思想/法家思想 | 儒家 / 道家 / 法家 | 源文只写三者之名 |
| 0448 | 希腊双耳瓶 | 双耳瓶 | 源文“双耳瓶是一个带有凸起把手的大体量圆形贮存容器” |
| 0575 | 达戈贝特折叠椅 | 铁质折叠椅 | 源文“达戈贝特（Dagobert）的铁质折叠椅”，人名不作器物 label |
| 0617 | 祈祷时辰书（Books of Hours） | 祈祷书 | 源文“《祈祷书》（Books of Hours）” |
| 0627 | 卡洛林小写体（Carolingian minuscule） | 小草书体 | 源文“卡洛林王朝（Carolingian）的小草书体（miniscule）” |
| 0635/0639/0655 | 库菲体（Kufic）/ 比例书写（al-Khatt al-Mansub）/ 铭文陶器（epigraphic ware） | 库法体 / 比例书写 / 铭文器 | 源文用“库法体”“铭文器” |
| 0641/0642/0644 | muhaqqaq书体 / rayhan书体 / qalam书法笔 | 学者体 / 雷哈尼体 / 盖兰 | 源文译名 + 拉丁括注 |
| 0654 | 光泽釉陶（原译光瓷） | 光瓷 | 源文“称作‘光瓷’” |
| 0657/0658 | albarello药罐 / majolica陶器 | 药罐 / 马略卡陶罐 | 源文“药罐（albarello）…马略卡陶罐（majolica）” |
| 0669 | 失效保护机制 | 故障保险系统 | 源文“现今被称为故障保险系统” |
| 0702 | 青花瓷 | 青花 | 源文“即欧洲人所谓的‘青花’（blue-and-white）” |

## 转 deferred 14 项（源文无逐字形式，按 source_backed_only 不建卡）

0044 小写d的设计、0045 大写D的设计、0274 乌鲁克斜口碗、0323 赫特弗瑞丝家具组、0333 迈锡尼镶嵌匕首、0390 萨巴特克文字、0468 希腊字母、0507 菲隆自动倾酒装置、0553 维京战船、0577 可移动橱柜、0632 阿拉米字母、0633 阿拉伯书写、0670 自动喷泉、0674 城堡钟。

各项理由见 `adj-AF.jsonl` 的 reason 字段（每条都写明检索范围与 0 命中事实，或写明为何改名会造成主体位移）。

## 保留的原文异常

- 波特兰花瓶：正文“公元前1世纪”、图注“5—25年”，不合并为确定年代。
- 古讷斯楚普大锅拼作 `Gundestrip`（通行 Gundestrup）、瓮棺文化拼作 `Umfield`（通行 Urnfield）：按原文保留。
- 长历法、马镫由中国传入：源文用“可能”，definition 保留或然语气。

## 产出文件

`worksheet-AF.jsonl`、`dossier-AF.txt`、`adj-AF.jsonl`、`decisions-AF.jsonl`、`backup-AF-pre.tar.gz`、`pipeline/adj_af_data.py`。
