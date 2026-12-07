# 05-outputs — 输出

- 查询结果、写作稿、展示与图谱。
- 输出不是知识权威源；新发现必须回到候选账本，不能直接写成 KU 或 claim。
- 每次输出建议附带来源与元数据，便于回溯。

## 图谱

```bash
python scripts/build_graph.py
```

生成到 `05-outputs/graph/`（已 gitignore，随时可重建）：

| 文件 | 用途 |
|---|---|
| `graph.html` | 自包含单文件，双击用浏览器打开；点节点看类型 / 摘要 / 来源 / 关系，图例可开关类型 |
| `graph.json` | 节点 + 边 + `meta`（按类型计数、孤立节点、dangling、unresolved） |
| `graph.dot` | Graphviz 用，需要更正式的排版时 `dot -Tsvg graph.dot -o graph.svg` |

- 边来自卡内所有 `*_ref` / `*_refs` 字段，通用遍历，加新字段不用改脚本。
- 只画已写进卡的关系，不推断、不补全；指向不存在 unit 的引用在终端报为 dangling。
- 图稀疏是数据现状，不是脚本问题：`related_unit_refs` 只在材料明示两对象相关时写。

## 力导向图谱（主视图）

```bash
python scripts/build_force_graph.py                 # 构建一次
python scripts/build_force_graph.py --watch         # 监控 04-knowledge，卡片一落盘就重建
python scripts/build_force_graph.py --watch --serve # 再起本地 http，页面自动增量刷新
```

生成到 `05-outputs/graph/force/`（同样 gitignore）：

| 文件 | 用途 |
|---|---|
| `index.html` | 深色单页，内嵌快照，双击即可打开；侧栏筛选 / 搜索 / 点节点看详情 |
| `graph-data.json` | 最新图数据，页面每 4 秒轮询一次，`stamp` 变了就做增量更新 |
| `graph-data.js` | 同上，`file://` 下的兜底载体 |

### 为什么另起一套边

`build_graph.py` 只画 `*_ref`，全库目前个位数条，4505 张卡会摊成散点图。
力导向视图额外抽取一类**可核查的边**：

| 边 | 含义 | 现状 |
|---|---|---|
| `ref` 明示 | 卡片字段明写的关系（`related_unit_refs` / `participants` / `*_ref(s)`） | 29 条 |
| `co` 共现 | A 卡自己的 `provenance.quote` / `paraphrase` / `summary` 原文里出现了 B 卡的 `label` 或 `label_alt`；权重 = 出现该名字的证据条数 | 12893 条 |
| `dup` 同名 | 两张卡 label 完全相同（重复摄入线索，非语义关系） | 83 条 |

以上是 2026-12-07 的数字，随知识库增长会变；报数看构建日志即可。

`co` 不推断语义谓词，只陈述「A 的证据原文提到了 B」，任何一条都能回到 A 卡原文核对，
所以仍然符合「状态诚实」：图上没有一条边是模型补出来的关系。

### 随知识库增长

- 卡一加，重跑脚本 → `graph-data.json` 的 `stamp` 变化 → 打开着的页面 4 秒内自己长出
  新节点（带脉冲提示与 toast），已有节点的位置不动。
- 直接双击 `index.html` 时浏览器禁止读本地文件，页面用内嵌快照渲染；
  要看自动增长就用 `--serve`（或任意静态服务器）打开 `http://127.0.0.1:8765/`。
- 网址参数：`?sel=per-0052` 直接打开某张卡，`?warm=6000` 预跑 6 秒物理再出图，
  `?labels=0` 关标签。

### 章节名

章节取自卡片 `citation` 路径里的「第N章」；`full1.md` / `full2.md` / `full3.md`
这类来源文件本身没有章标题，脚本用 `CHAPTER_ALIAS` 补正式章名：

| 来源 | 显示 |
|---|---|
| `full1/full1.md` | 第1章 史前时代 |
| `full2/full2.md` | 第2章 早期文明 |
| `full3/full3.md` | 第3章 古典时期和早期拜占庭 |

要改章名只动 `build_force_graph.py` 顶部这一张表；若这些来源以后拆成带「第N章」
的目录，映射自动失效，不用回来删。
