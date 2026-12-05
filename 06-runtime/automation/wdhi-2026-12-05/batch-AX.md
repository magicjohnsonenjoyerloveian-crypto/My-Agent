# Batch AX — place 93 项（place novel 队列清零）

时间：2026-12-05 22:1x
输入：`worksheet-AX.jsonl`（prepare_batch --types place --km novel，93 项，即队列全部 novel place）
裁决：`overrides-AX.json`（93 条）→ `adj-AX.jsonl` → `decisions-AX.jsonl`
产物卡：`plc-0011 … plc-0103`（93 张）

## 结果

| 项 | 结果 |
| --- | --- |
| 写回 | **93 / 93**（deferred 0） |
| guard | 93/93 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0, error=0) |
| graph | 3229 卡 / 7 边 / 孤立 3215 |
| 账本 | total 4834 / applied **3192** / pending **1443** / blocked 36 / deferred 120 / dup 43 |

## label 与图注处理（本批重点）

用户要求「label 和图注都补上」，本批两项都做到了：

1. **label 一律取源文写法**（93/93 逐字命中，0 条编者概括）。候选 label 与源文不符的 **58 条**改写，典型三类：
   - **候选带汉语括注、源文无**：库法（Kufa）→ `库法城`、哈尔斯塔特遗址 → `哈尔斯塔特`、赫拉特（Herat）→ `赫拉特`、法恩扎（Faenza）→ `法恩扎`、巴勒莫（Palermo）→ `巴勒莫`。
   - **候选用「／」并列今古名、源文只取一**：汴梁／开封 → `汴梁`、临安／杭州 → `临安`、平安京／京都 → `平安京`、拜占庭城／君士坦丁堡 → `君士坦丁堡`。
   - **候选译名/写法不符**：勒克勒佐 → `乐魁索`（源文作乐魁索 Le Creusot）、夸祖鲁－纳塔尔（全角）→ `夸祖鲁-纳塔尔`（源文半角）、瓦哈卡山谷（Oaxaca）→ `瓦哈卡`、奇平坎普登 → `奇平·坎普登`（源文带间隔号）、科罗曼德海岸 → `科罗曼德`（「海岸」在下一行 292 接续）、卡马瑞斯洞穴 → `卡马瑞斯神圣洞穴`。
2. **图注行补入 provenance**：18 条给两条 provenance（正文行 + 图注行），5 条主引文直接取图注行。
   - 主引文为图注：玛卡龚杜雷（图1.01）、瓦拉纳西（图5.07）、阿格拉（图7.14）、图拉（图8.19）。
   - 图注作第二引文：拉斯科/阿尔塔米拉（与正文 99 行比较段）、庞贝（100 行海报段）、赫库兰尼姆（116 行）、汴梁/临安（49 行）、伊博乌科渥（图5.08）、瓦哈卡（图5.09）、伊兹尼克（图6.14）、古吉拉特（296 行）、慕拉诺（79 行）、煤溪谷（图8.02）、伯明翰（69 行）、斯塔福德郡（83 行）、莫斯科（515 行）、科茨沃尔德（203 行）、大急流城（171 行）、科罗曼德（292 行）。
   - summary 内以「另见行 N。」标出附加引文行，末尾仍是单个「依据：行 N」。

## place_kind 分布

城 42 / 区域 20 / 其他 14 / 镇 9 / 山川 4 / 村 3 / 道路 1。

判定口径：现代/历史城市与都城 → 城；邦、省、岛、高原、公园、城区 → 区域；城镇、聚落、郊区、港口小城 → 镇；村落与聚落遗址 → 村；峡谷、海峡、海湾、山 → 山川；街道 → 道路；洞穴、岩画点、考古遗址、教堂、画廊 → 其他。

## 工程改动

`adj_entity_data.py` 的 overrides 新增第 7 元素：附加引文行列表（`[fname, line, label, note, label_basis, kind, [extra_lines]]`）。生成记录 `lines` 为 `[主行] + 附加行`，summary 增「另见行 N」；`build_decisions.py` 据此为每行生成一条 provenance（quote 逐字整行）。这样 place 卡可同时保留图注与正文两条出处，与既有 `plc-0002` 范式一致。

## 队列余量

place 的 novel 部分清零。剩余 novel unit **198**：architecture 71 / event 59 / polity 41 / archive 14 / family 9 / procedure 4。
非 novel 待复核：undetermined 394（person 126 / publication 111 / institution 74 / term 55 / work 12 / architecture 5 / archive 7 / place 6 / polity 6 / event 2 / 其他 6）、potential_duplicate 6、existing_target 3；另 claim 391 / evidence 428 / relation 13 未动。

三道门禁全 PASS，未 commit、未 push。
