# Batch AS — institution 第三批（100 项：写明 85、deferred 15）

- 日期：2026-12-05
- 输入：`worksheet-AS.jsonl`（100 项 institution / km=novel）
- 提案：`pipeline/propose_labels.py` → `review-AS.tsv`（AUTO 37 / LATIN 29 / LCS 22 / NA 7 / NONE 5）
- 审阅：Agent 逐条看提案后写 `overrides-AS.json`（85 项）→ `adj-entity_data.py` → `decisions-AS.jsonl`
- 备份：`backup-AS-pre.tar.gz`

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **85 / 100**（deferred 15） |
| 分配 ID | `ins-0066 … ins-0150` |
| guard | 85/85 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0) |
| graph | 卡 2778 张、边 7 条、孤立 2764 |
| 账本 | total 4834 / applied **2741** / pending **1905** / blocked 36 / deferred **109** / dup 43 |

## 「提案 + 审阅」流程（本批确立，用户选定的推进方式）

`propose_labels.py` 为每条候选输出四级提案，写 `review-XX.tsv`：

| 级别 | 含义 | 本批 |
| --- | --- | --- |
| AUTO | 候选核心字在源文逐字存在 | 37 |
| LATIN | 用候选括注的拉丁名反查，取源文紧邻的中文写法 | 29 |
| LCS | 候选核心与该行中文序列的最长公共子串 ≥3 字 | 22 |
| NA/NONE | 无可信提案，需人工或转 deferred | 12 |

Agent 审阅时主要修三类错：

1. **定冠词/定语没剥干净**：`如西沃工作室` → `西沃工作室`；`德国麦森` → `麦森`；`印刷厂有维尔印刷厂` → `维尔印刷厂`；`货商店或大型百货商场如蓬马歇` → `蓬马歇`；`电气公司岗茨公司` → `岗茨公司`。
2. **LCS 命中泛词**：`印刷局`/`制造商`/`自行车`/`第十五`/`设计学校` 这类 2—4 字泛称会误配到别的章；已改为按具体行 + 上下文判定（如 1149 法国皇家印刷局 → `full6.md:421 皇家印刷局`）。
3. **缩写式机构名（LATIN 级）取源文写法**：奇西克印刷所→`奇西威克印刷厂`、埃塞克斯府印刷所→`艾塞克斯府印刷厂`、阿申登印刷所→`艾什德尼印刷厂`、多夫斯印刷所→`丹弗印刷厂`、维尔印刷所→`维尔印刷厂`、埃拉尼印刷所→`厄哈格尼印刷厂`、西尔弗工作室→`西沃工作室`、西门子-哈尔斯克、汉堡-美洲线、北德轮船公司、恩斯托·布雷达公司 等。

## deferred 15 项的共同原因

源文只用**无专名的通称**指称该机构（“开设了一家印刷社”“成立了一所翻译学校”“成立了一个合伙公司”“一个重要的工业博物馆于1879年在那不勒斯成立”），或全库只有外文名而无中文写法（Hukin & Heath 为 `休金和希思公司` 已立，Miller & Richard、Starley & Sutton、Raleigh、雷丁大学、博尔西希机车厂无）。按 source_backed_only 不在无据处构造机构名。

## 队列余量

institution 余 **260**；work 198、person 126、publication 113、place 99、architecture 76、event 61、term 58、polity 47、archive 21、family 9、procedure 5。unit 待写回合计 **1153**。
