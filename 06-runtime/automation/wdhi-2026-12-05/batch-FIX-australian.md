# 图谱共现误关联修复：《澳大利亚人》报（两阶段）

日期：2026-12-07
范围：仅 `scripts/build_force_graph.py` + 力导向图谱三份产物；**不改动任何知识卡**。
来源：第四轮排查见 `batch-FIX-australian-analysis.md`；用户先授权改别名（16:43），再授权「先按书名号收紧，把 6 条歧义边改掉」（16:46）。

## 一、问题

`wrk-0548` label「澳大利亚人」=《澳大利亚人报》(Australian, 1824)，但这个词形有两层歧义：

1. **别名歧义**：异写别名 `Australian` 是裸英文形容词，「Australian Glass Company / Australian Art / Australian Exhibitions」里的 Australian 并非该报。
2. **label 歧义**：「澳大利亚人」本身常作普通名词（指人、澳大利亚人口）或另一书名片段（《澳大利亚人生活中的维勒威…》）。

## 二、两阶段修复

### 阶段 1：ALT_TRAPS 别名黑名单（删 4 条）
新增 `ALT_TRAPS = {"wrk-0548": ("Australian",)}`，建名字索引时按卡跳过该别名（卡 label 保留）。删除 4 条全由别名误命中的边：

| 对端卡 | 误命中文本 |
|---|---|
| `ins-0251` 澳大利亚玻璃制品公司 | Australian **Glass Company** |
| `wrk-0547` 澳大利亚艺术 | Australian **Art** |
| `per-0922` 吕西安·迪尚尼约 | 同段 Australian Art |
| `wrk-0682` The Making of a New "Indian" Art | **Australian** Exhibitions（排查时漏计，实删时补上） |

边数 10031 → 10027。

### 阶段 2：STRICT_BOOKS 书名号收紧（删 6 条）
逐条核对剩余 7 条边的证据边界后，把 `wrk-0548` 加入 `STRICT_BOOKS`——label「澳大利亚人」只有以成对书名号《》/〈〉出现才计共现，复用既有规则（与《世纪》《家具》同机制）。删除 6 条歧义边：

| 对端卡 | 证据文本 | 边界 | 问题 |
|---|---|---|---|
| `per-0893` 埃塞尔·雷德 | 「一位…的澳大利亚人弗兰克」 | 的/弗 | 指人 |
| `per-0894` 佛罗伦萨·伦德伯格 | 同上 | 的/弗 | 指人 |
| `per-0912` 查尔斯·霍斯金斯 | 「澳大利亚人口稀少」 | ，/口 | 切在「人口」中间 |
| `wrk-0579` Symbols of Australia | 「《澳大利亚人生活中的维勒威…》」 | 《/生 | 书名片段 |
| `wrk-0583` The Manufacturers… | 同上 | 《/生 | 书名片段 |
| `wrk-0588` The Way We Were… | 同上 | 《/生 | 书名片段 |

边数 10027 → 10021。

### 最终保留
`wrk-0548` 只剩 1 条真实共现：`wrk-0549 Sydney Herald`（证据「1824年，《澳大利亚人》(Australian）出现在新南威尔士；1831年，《悉尼先驱报》…」，边界确为成对《》）。

## 三、验收

`pipeline/verify_FIX_australian.py`：**25 OK / 0 FAIL**。

- 节点 3423 张、id 与静态属性零变化；
- 两阶段共删 10 条边（阶段1=4 / 阶段2=6），零新增，删除边恰为预期、全为 co 边；
- `wrk-0548` 最终仅保留 `wrk-0549`；
- 共有边权重零变化；总边 10031 → 10021，共现 9993 → 9976；
- 10 项规则单测全过（别名黑名单、书名号四种边界、斯柯达/柯达/法家/世纪既有规则未回退）；
- 三份图谱产物一致；`04-knowledge/` 零改动。

## 四、产物与备份

- 修改：`scripts/build_force_graph.py`（`ALT_TRAPS` 新增 + `wrk-0548` 入 `STRICT_BOOKS` + 建索引时按卡跳过黑名单别名）、`05-outputs/graph/force/{index.html,graph-data.json,graph-data.js}`。
- 新增验收：`pipeline/verify_FIX_australian.py`；分析：`pipeline/analyze_alt_hits.py`。
- 备份：`backup-force-graph-australian/`（阶段1前，10031 边）、`backup-force-graph-australian-strict/`（阶段2前，10027 边）。
- 报告：`batch-FIX-australian-analysis.md`（排查）、本文件（修复）。

## 五、说明

- 本轮证明同一张卡可能同时需要两类机制：别名层 `ALT_TRAPS` + label 层 `STRICT_BOOKS`，二者按 unit_id 精确施加、互不干扰。
- 机制总览：书卡通用名词（`STRICT_BOOKS` 书名号）/ 短名嵌长词（`SUBSTRING_TRAPS`）/ 别名通用词（`ALT_TRAPS`）。
- 知识卡本身不改；dup 卡合并、ref 边均未动。
- commit / push 未执行，等待用户授权。
