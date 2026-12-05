# 这个库怎么用

## 1. 这个库是什么

- 13 类知识元卡片，加一份确定性校验器。
- 刻意不做：关系谓词、发现层、派生核验状态。
- 不是为了「看起来全」，是为了「写进去的每张卡都能被校验和追溯」。

## 2. 目录导航

| 目录 | 放什么 |
|---|---|
| `04-knowledge/<type>/` | 正式卡，一卡一文件 |
| `02-sources/<doc-id>/` | 冻结来源，只读 |
| `04-knowledge/audit/` | 边界清单与审计记录 |
| `04-knowledge/_quarantine/` | 隔离卡，不可引用；引用即 ref FAIL |
| `03-processing/<doc-id>/candidate-ledger.jsonl` | 候选账本 |
| `04-knowledge/migrations/` | 裁决、迁移、挂账、观察池 |
| `04-knowledge/other-pool/` | 13 类装不下的对象暂存，不建卡 |
| `.agents/skills/01-intake/ingest/references/body-template.md` | 类型骨架；V1 用它比对 |
| `.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` | 权威契约 |
| `01-domain/step3-field-usage-list.md` | 字段清单；三源比对用 |

## 3. 两条命令

```bash
python scripts/validate_body_template.py   # 校验卡片
python scripts/build_graph.py              # 出图
```

校验：

- `PASS`：该检查通过。
- `WARN`：可读性问题，不改退出码。
- `FAIL`：硬失败，退出码 1。
- `EXIT 0`：没有 FAIL；warn 不影响。
- 输出头部会写明覆盖与不覆盖的范围。

出图：读 `04-knowledge/*/*.yaml`，把卡里所有 `*_ref` / `*_refs` 写成边，产出 `05-outputs/graph/` 下 `graph.html`（双击即看）、`graph.json`、`graph.dot`。只画已写进卡的关系，不推断；指向不存在 unit 的引用列为 dangling 报出，不静默丢。

## 4. 建一张卡的六步

| 步 | 做什么 | 做完的标志 | 做错了会怎样 |
|---|---|---|---|
| 1 | 读材料，定行号 | 能指出行 N，并抄下全行 | 行号漂移，quote 失效 |
| 2 | 判 Q1 | 来源对它有超出名字的实质陈述 | 只凭名字建卡，必被 Q1 挡 |
| 3 | 定类型 | 13 类之间靠 `work_kind` / `term_kind` 的枚举值反推；器物本体走 `term(器物名)`；civilization 无类型层，挂起不建卡 | 类型错，字段全错 |
| 4 | 建卡 | 只写声明字段，不写占位值 | 越界字段会被校验器报出 |
| 5 | 跑校验 | FAIL 0；warn 已读并接受 | 带着 FAIL 提交，后面全脏 |
| 6 | 提交 | 一卡一提交，消息说清对象 | 多卡混提交，回滚困难 |

## 5. 判据卡

**Q1**：来源对它的陈述是否超出名字本身。三个反例：只出现在图注、只出现在书目、只是归属句（X 属于 Y）。

**work / term 界线**：有可独立阅读的文本内容 → `work`；器物本体 → `term(器物名)`。器物上的铭文、浮雕、题记属器物自身的装饰，不算「可独立阅读的文本」；材料在描述器物的形制、纹饰、材质、出土情境时，对象仍是器物。

判据卡不附对象名与 `unit_id`：把答案写进判据，下一次判类型会直接抄，卡片是否判对就永远验不出来。历史反例记在 `04-knowledge/audit/boundaries.md`。

**三态**：省略 = 未处理；`null` = 已核无载；`[]` = 已核明示无。没有「已判定不合格」这一档；不合格走 `_quarantine/`。

**label 三档**：quote 子串 → PASS；非子串但数字全在 quote 内 → warn；其余 FAIL；专名不校验。

**summary**：不复述、不换主体、不改范围；末尾写「依据：行 N」；该后缀不计入 300 字。

**unit_id 变更**：unit_id 是身份；id 从 A 换成 B 即新身份，version 重置为 1。旧 id 的历史由 git 保留，不靠 version 传承。

**时间**：`{from,to}` 闭区间；负号即公元前；无公元 0 年；精度写值里。

**引用**：解析不到写 `unresolved:<原文>`；`work_ref` 是唯一例外，写 `unresolved:` 即 FAIL。可选字段填不出就按三态省略，不要用 `unresolved` 占位；`unresolved` 只用于必填 ref 解析不到的情形。

**字段名歧义**：本库 `evidence_status` 表示来源层级，不表示核验程度；`role` 是对象属性，不是准入角色。

## 6. 遇到没见过的东西

1. 先查契约。
2. 契约没有 → 记 `field-gaps` 或入候选池。
3. 不许现场改契约来迁就材料。
4. 拿不准就停下问人。

## 7. 灌一份新材料

一份材料从落到磁盘到出图，只动这几个位置：

| 步 | 落点 | 说明 |
|---|---|---|
| 1 | `02-sources/<doc-id>/<doc-id>.md` | 原文，一个 doc-id 一个目录，只读不改写；行号就是 locator，放进来后**不许再动行** |
| 2 | `03-processing/<doc-id>/candidate-ledger.jsonl` | 先列候选，一行一对象，含 `state`（pending/applied/blocked/deferred/duplicate_skipped）与 `decision` |
| 3 | `03-processing/<doc-id>/summary.md` | 分诊表：Q1 通过 / 不足 / 挂起，各自理由 |
| 4 | `04-knowledge/<type>/*.yaml` | 过 Q1 的才建卡，一卡一文件，一卡一提交 |
| 5 | `04-knowledge/other-pool/`、`migrations/` | 装不进 13 类的入池；裁决写 migrations |
| 6 | `05-outputs/graph/` | 跑 `build_graph.py` 生成 |

- 原文一旦进 `02-sources/` 就是冻结件；要改文本另开 doc-id，不要原地改行号，否则已建卡的 `locator` 全部失效。
- 候选账本先于卡片。台账里没有的对象，不应直接出现在 `04-knowledge/`。
- 图谱密度 = 卡里写了多少引用，不是材料有多少关系。当前 48 张卡只有 8 条边、33 张孤立，属正常：`related_unit_refs` 只记材料明示的关系，不补推。

## 8. 已知未做

- 关系层只有指针，没有谓词。图谱的边名取字段名（`related_unit` / `actor`），不是语义谓词，「前驱 / 后继」这类关系画不出来。
- 发现层未做。
- 核验状态不派生。
- 13 类中 5 类有卡（term 34 / person 6 / place 3 / event 3 / work 2，共 48 张），8 类空：
  civilization / family / institution / polity / architecture / archive / publication / procedure。
  polity 与 architecture 各有 4 个对象因必填字段在材料中填不出而挂起，不是没扫到。
- publication 规则已就位，未实测。
- `plc-0001` 在 `_quarantine` 待处置，不得被任何卡引用。
- B7 同物异名、O1 非 13 类对象待材料；断点清单在 `04-knowledge/audit/boundaries.md`。

> 如果这份文件读起来像契约摘要，退回重写：它只回答「现在做什么」和「这一步对不对」。
