# 修复：书《世纪》与"年份世纪"的共现误关联

日期：2026-12-07
触发：用户指出知识图谱中 `阿希雷姆石棺`（含"公元前10世纪"）被关联到书《世纪》`wrk-0458`，属误关联。

## 问题根因

`scripts/build_force_graph.py` 的共现边（`co`）算法把每张卡的 `label`/`label_alt` 建成名字索引，
在证据文本（provenance.quote/paraphrase + summary/definition）里做"最长名字匹配"。
书《世纪》的卡 `wrk-0458` 的 label 是「世纪」（仅 2 字），于是任何卡证据里的
"公元前10世纪 / 中世纪 / 20世纪 / 世纪之交"等**时间单位用法**，只要出现"世纪"二字，
就被当成人名匹配，连出一条共现边。

- 修复前：`wrk-0458` 有 **1075** 条共现边，全图共现边 12284。
- 上下文统计（全部 3424 卡证据文本）："世纪"出现中，年份/时间单位用法 2234 处、
  其他 222 处，真正的书名《世纪》仅 33 处。

## 用户口径

书籍《世纪》（The Century，1881 创刊的杂志）是专名；"公元前10世纪"等是时间单位，
二者不能因词面相同就关联。

## 修复（C-GRAPH 最小改动，仅一处）

在 `scripts/build_force_graph.py` 增加歧义短名边界规则：

1. `AMBIGUOUS_NAMES = {"世纪"}`；
2. 新增 `name_allowed(nm, text, i0)`：歧义名只有在文本里以**完整书名** `《世纪》`/`〈世纪〉`
   （前后书名号成对）出现时才计入共现；"10世纪""中世纪"以及
   《世纪末的维也纳》《世纪之交：1885—1914》这类以"世纪"开头的书名都不算；
3. 共现匹配循环调用 `name_allowed` 过滤。

非"世纪"名字一律放行，零回归。

## 验收

| 指标 | 修复前 | 修复后 |
|---|---|---|
| 全图共现边 | 12284 | 11212 |
| 全图总边 | 12329 | 11257 |
| `wrk-0458` 共现边 | 1075 | **3** |
| `trm-0032`（阿希雷姆石棺）→ `wrk-0458` | 存在(w=5) | **已删除** |

- `wrk-0458` 剩余 3 条边均为真正引用书《世纪》的卡：per-0890 德·文尼(w2)、
  per-0891 本顿(w2)、trm-0374 艺术总监(w1)。
- 删除的 1072 条边**全部**涉及 `wrk-0458`，零误删其他卡、零新增边。
- 卡片 3423、graph 14 边（build_graph.py）、claim 391、lead 428、relation 13+7 全部未动。
- 三道门禁回归：body FAIL 0、processing 全 OK、graph 正常。
- 三份图谱产物（graph-data.json / graph-data.js / index.html）数据一致，均 11257 边。

## 备份

`06-runtime/automation/wdhi-2026-12-05/backup-force-graph-pre/`：
修复前的 build_force_graph.py、graph-data.json、graph-data.js、index.html。

## 待办

图谱重建属于本地产物变更；`index.html` 与 `scripts/build_force_graph.py` 为已跟踪文件，
尚未 commit / push（逐次授权边界）。
