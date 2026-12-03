# 第④步 Q1 / B6 / tracking 变更记录

日期：2026-12-03

## 1. 改了什么

- `01-domain/workflow/reading-extraction.md` §1：Q1 由「字段非空」改为「来源对该对象作出超出名字的陈述」。
- 同文件新增 §7「补卡」：触发、Q1 → Q2 → Q4 → 字段差异 → Q3、写回位置、单向引用、冲突、version、provenance / tracking。
- §7 的补卡冲突使用现有 `blocked`，不新增 `potential_conflict`。
- `version`：字段或 provenance 每次变更 +1；无 `version` 的卡首次补卡记 1。
- B9：`label` 必须为 `quote` 子串；规范化名与异写进 `label_alt`，`kind` 用 `规范名 / 外文`。
- B10：图注可用；`locator` 格式 `行 N（图注）`；校验器只校验 `行 N` 前缀，括号部分 warn。
- B11：选甲，受约束生成；每句必须能指回材料行号，不是指回字段。

## 2. 为什么

- `evt-0001` 的 `unresolved:丹尼尔·威尔逊` 没有补卡路径，只能长期占位。
- 原 Q1 只要字段非空，`plc-0001` 这类薄卡也能通过，准入没有实质门槛。
- B6 的补卡动作此前只有定义、没有实测；per-0002 是首个实测样本。
- B9 / B10 / B11 的主从、出处范围、summary 校验一直未定。

## 3. 影响哪些既有卡

- `per-0002`：新建，作为补卡动作实测样本。
- `evt-0001`：`participants[].actor_ref` 由 `unresolved` 替换为 `per-0002`；`version: 1`。
- `plc-0001`：新 Q1 复核不过（存疑），卡上标记待复核；内容不删不改。
- 其余旧卡：不改内容；仅纳入 Q1 复核。

B6 只闭环「补卡动作」；冲突路径未测。

## 4. Q1 复核（6 张）

| 卡 | Q1 | 依据 |
|---|---|---|
| `per-0001` | pass | 行 65：丹麦考古学家、1788—1865、系统总结三时代 |
| `plc-0001` | 不过（存疑） | 行 29：只把非洲作为人类起源 / 迁出地点，未对非洲本身作超出名字的陈述 |
| `plc-0002` | pass | 行 70：兰代尔派克斧头工场产品，图注可用（B10 甲） |
| `trm-0001` | pass | 行 37 / 39：奥杜韦文化的定义、原料与技术特征、Mode 1 别名 |
| `evt-0001` | pass | 行 65：1851 年发表专著、向英语读者介绍「史前」 |
| `per-0002` | pass | 行 65：苏格兰考古学家、1816—1892、模仿托姆森排列、1851 年发表专著 |

`plc-0001` 不回溯改卡，只标记待复核。原「5 张卡合格」结论作废。

## 5. Tracking 现状

6 张卡中：

| 卡 | tracking 字段 |
|---|---|
| `evt-0001` | `version: 1` |
| `per-0002` | `version: 1` |
| `per-0001` / `plc-0001` / `plc-0002` / `trm-0001` | 无 |

原 5 张卡 0 项 tracking；本轮两张仅写 `version: 1`。`evidence_status` / `confidence` / `consensus` / `last_verified` / `review_due` 均 0 张。

结论：tracking 层尚未真正启用，`consensus` / `confidence` 重算目前无载体。是启用（新卡起写）还是删掉，待裁；不得继续挂着。

## 6. consensus / confidence 值域核查

- `01-domain/00-naming-and-envelope.md` §5 已定义：
  - `consensus`：定论 / 主流 / 分歧 / 孤证。
  - `confidence`：高 / 中 / 低。
- 值域存在，照用，不新增值。
- `evidence_status` 五值（原始 / 转录 / 二次 / 存疑 / 推测）与 `consensus` / `confidence` 是不同维度，不合并。
- §7.6 的「1 / 2 / 3 源」映射是流程草案，不是值域；阈值待裁。

## 7. B12 与 B1b

- `04-knowledge/events/evt-0001.yaml` 第 10–16 行 participants 中**没有** `evidence_ref` 键：不是 `null`，不是空字符串，不是 `unresolved:`。
- V1–V5、nullable 断言、字段清单比对、YAML parse 均 PASS，说明校验器不查必填性与 ref 可解析性。
- 新增 B12「校验缺口 · 必填性与 ref 可解析性未检」。
- B1b 定性由「无类型可指」升级为「必填字段长期空置并过检」；与 B12 合并看。
- `provenance.evidence_ref` 无必填标记，按可选；`person.affiliations[].evidence_ref` 仅在 affiliation 条目存在时必填；`event.participants[].evidence_ref` 必填。

## 8. B9 / B10 / B11 记录

- **B9**：`label` 必须是 `quote` 的子串，照原文写法；规范化名与异写进 `label_alt`，`kind` 用 `规范名 / 外文`。`规范名` 不在 §0 #3 现有六值内，入 `value-domain-candidates.md`；per-0002 本轮未改 `label_alt`。
- **B10**：`locator` 格式 `行 N（图注）`；校验器只校验 `行 N` 前缀，括号部分 warn 不阻断。plc-0002 只登记，不改。
- **B11**：选甲，受约束生成；每句必须能指回材料行号。硬阻断 = quote 逐字一致、locator 行存在、citation 非空、summary 超长；warn = 字面复述、Chicago 格式；不可判项不进校验。
