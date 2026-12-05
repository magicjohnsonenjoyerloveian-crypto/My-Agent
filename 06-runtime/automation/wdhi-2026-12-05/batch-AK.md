# Batch AK — term 收尾批（term novel 队列清零）

- 日期：2026-12-05
- 输入：`worksheet-AK.jsonl`（71 项 term / km=novel，覆盖第16—19章）
- 裁决：`pipeline/adj_ak_data.py` → `adj-AK.jsonl` → `decisions-AK.jsonl`
- 备份：`backup-AK-pre.tar.gz`（账本/清单/汇总/terms）

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **70 / 71**（deferred 1、blocked 0） |
| 分配 ID | `trm-0526 … trm-0595` |
| guard | 70/70 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0, error=0) |
| graph | 卡 1962 张、边 7 条、孤立 1948 |
| 账本 | total 4834 / applied **1925** / pending **2741** / blocked 36 / deferred **89** / dup 43 |

**term novel 队列到此清零**（原 3456 项，跨 A—K、Y—AK 共 30 余批）。非逐字 term label 全部走 changeset AI 的 warning 通道，body gate 仍 0 FAIL。

## 本批技术要点

prepare_batch 阶段 25 项 **NO_HIT**（label 无法在源文逐字命中，第17章 20 项、第18章 4 项、另 1 项图注型），全部由 Agent 按 anchor 词重新定位源文行号后写回，未降低 quote 逐字要求。

典型修法（候选名 → 源文实际用词）：

| 候选 | 源文 | 行 |
| --- | --- | --- |
| 本茨三轮机动车 | 三轮燃油汽车 | 17-30 |
| 布加蒂 Type 13 | 布加蒂13型赛车（图17.03） | 17-54 |
| 劳斯莱斯 Silver Ghost | 劳斯莱斯“银魂”(Silver Ghost) | 17-58 |
| Curved Dash Oldsmobile | 奥斯莫比的曲面仪表盘 | 17-74 |
| Behrens-Antiqua | 西文粗体字（Antiqua） | 17-170 |
| Weiss-Fraktur | 维斯哥特字体（Weiss-Fraktur） | 17-255 |
| Dryad Abundance 椅 | 德律阿得斯“Abundance”款座椅（图17.18） | 17-324 |
| Johnston Railway | 铁路体（Railway） | 17-362 |
| Imprint | 印记字体（Imprint） | 17-366 |
| Inkunabula | 威尼斯字体(Inkunabula) | 17-419 |
| Edison 口述记录机 | 听写机（图17.26） | 17-475 |
| Franklin Gothic | 富兰克林哥特风字体 | 17-568 |
| Hobo | 奥沃字体（Hobo） | 17-570 |
| 综合立体主义 | 综合立体画派 | 18-65 |
| 柏林达达 | 从1918年开始在柏林开展明显的政治行动 | 18-390 |
| 机械化肖像 | “机械化”的肖像画 | 18-427 |

## 本批去重与 UNC

- **去重 1 项**：`cand-wdhi-4230 物体海报` 与同批 `cand-wdhi-4448 “适当海报派”（Sachplakat）` 指向第18章行47同一句，属同一对象；保留“适当海报派”为准，4230 转 deferred。
- **cand-wdhi-4736 射击电动协调装置**：interrupter gear 无电气含义，源文“电动”属误译，label 去掉“电动”，源文整行仍保留在 quote 中。
- **cand-wdhi-4718 焦施耐德**：Char 音译残留未改名，直译应作“施耐德战车”。
- **cand-wdhi-4296 奥利维蒂 MI**：源文两处作 `MI`，疑 M1 之 OCR；label 从源文。
- **cand-wdhi-4249 维斯哥特字体**：源文用“维斯”而非通译“魏斯”，两译并存。
- **cand-wdhi-4305 罗德橡木餐具**：图注作“橡木”，实为 Acorn 样式名误作材质，既有图审为金属器物；不改 label，记 UNC。
- **cand-wdhi-4551 March Don't Rot**：源文译“三月，不腐烂”，命令式“前进”仅为待核假设。
- **cand-wdhi-4741 容克斯J1**：句子跨行 48—50，J1 与 J.I 记法待核。

## 队列余量（pending 2741）

| 类别 | novel | undetermined | potential_duplicate | existing_target |
| --- | --- | --- | --- | --- |
| publication | 673 | 111 | 2 | — |
| null（类型缺失） | 410 | 220 | 189 | 13 |
| institution | 346 | 74 | 1 | 2 |
| work | 186 | 12 | — | — |
| place | 93 | 6 | — | — |
| architecture | 71 | 5 | — | — |
| event | 59 | 2 | — | — |
| polity | 41 | 6 | — | — |
| archive | 14 | 7 | — | — |
| family | 9 | — | — | — |
| procedure | 4 | — | 1 | — |
| term | 0 | 55 | 2 | 1 |
| person | — | 126 | — | — |

novel 待写回合计 **1906** 项。下一步：publication 673 按契约 §6.8 FRBR 边界重裁决为 `work`（同 Batch I 口径），随后 institution / work / place / event / archive / family。
