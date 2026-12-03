# 第④步 Q1 / B6 / tracking 变更记录

日期：2026-12-03

## 1. 改了什么

- `01-domain/workflow/reading-extraction.md` §1：Q1 由「字段非空」改为「来源对该对象作出超出名字的陈述」。
- 同文件新增 §7「补卡」：触发、Q1 → Q2 → Q4 → 字段差异 → Q3、写回位置、单向引用、冲突、version、provenance / tracking。
- §7 的补卡冲突使用现有 `blocked`，不新增 `potential_conflict`。
- `version`：字段或 provenance 每次变更 +1；无 `version` 的卡首次补卡记 1。
- B9：拆两半。规则半边已闭环：`label` 必须为 `quote` 子串；值域半边：`规范名` 入 `value-domain-candidates.md`，断点 B9 移除，字段层归零。
- B10：图注可用；`locator` 格式 `行 N（图注）`；校验器只校验 `行 N` 前缀，括号部分 warn。
- B11：选甲，受约束生成；summary 全段末尾统一标一次「依据：行 N」，不是逐句标；关键实体 / 数值只 warn。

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
| `plc-0002` | pass | 行 70（图注）：兰代尔派克斧头工场产品，图注可用（B10 甲） |
| `trm-0001` | pass | 行 37 / 39：奥杜韦文化的定义、原料与技术特征、Mode 1 别名 |
| `evt-0001` | pass | 行 65：1851 年发表专著、向英语读者介绍「史前」 |
| `per-0002` | pass | 行 65：苏格兰考古学家、1816—1892、模仿托姆森排列、1851 年发表专著 |

`plc-0001` 不回溯改卡，只标记待复核。统计口径：**Q1 合格 5；必填完整 0；Q1 不合格 1（plc-0001）；必填缺失 12**（见 `review-queue.md`）。原「5 张卡合格」结论作废。

## 5. Tracking 现状

6 张卡中：

| 卡 | tracking 字段 |
|---|---|
| `evt-0001` | `version: 1` |
| `per-0002` | `version: 1` |
| `per-0001` / `plc-0001` / `plc-0002` / `trm-0001` | 无 |

原 5 张卡 0 项 tracking；本轮两张仅写 `version: 1`。`evidence_status` / `confidence` / `consensus` / `last_verified` / `review_due` 均 0 张。

裁决：分层启用。

- `version`：必填；现 2 张有、5 张无，后续补齐。
- `evidence_status`：必填；每张卡都该有；`plc-0001` 因 Q1 待处置留空。
- `confidence` / `consensus`：可选；多来源才有意义，单来源卡不写。
- `last_verified` / `review_due`：可选；有时效性才写。

5 张卡 0 项 tracking 不是执行懒，是契约未说哪些必填。批 2 已补 `version` ×4、`evidence_status` ×5、summary 依据行 ×4；`plc-0001` 的 `evidence_status` 留空待处置；`confidence` / `consensus` 仍按可选不填。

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
- B12 已定关闭，断点由 13 改为 12：必填优先级表已定，省略 = 缺失 → FAIL，容器整体省略 = 未处理 → 跳过。
- ref 可解析性仍未检，作为落地轮校验项。
- B1b 保持原义：`evidence_ref` 指向 13 类中不存在的 evidence 类型，是目标类型缺口；与 B12 不是一件事，不合并。
- `provenance.evidence_ref` 无必填标记，按可选；`person.affiliations[].evidence_ref` 仅在 affiliation 条目存在时必填；`event.participants[].evidence_ref` 必填。

## 8. B9 / B10 / B11 记录

- **B9**：规则半边已闭环：`label` 必须是 `quote` 的子串，照原文写法；`label` 不在 `quote` 即 FAIL。值域半边：`规范名` 不在 §0 #3 现有六值内，入 `value-domain-candidates.md`；断点 B9 移除，字段层归零。per-0002 的 `label_alt` 继续空，理由改为「`kind` 缺规范名一档」。
- **B10**：`locator` 格式 `行 N（图注）`；校验器只校验 `行 N` 前缀，括号部分 warn 不阻断。plc-0002 只登记，不改。
- **B11**：选甲，受约束生成；summary 全段末尾统一标一次「依据：行 N」，不逐句标。每个断言必须能在 `provenance.quote` 或 `paraphrase` 找到对应文字。机器只查关键实体与数值是否出现在 `quote`；部分可判，判不了进 warn，不硬阻断。硬阻断 = quote 逐字一致、locator 行存在、citation 非空、summary 超长；warn = 关键实体/数值不在 quote、字面复述、Chicago 格式。

## 9. 配套表

- 必填字段优先级表：`04-knowledge/migrations/required-field-priority.md`。
- 待复核卡清单：`04-knowledge/migrations/review-queue.md`。

## 10. 已裁待落地

- **B5**：时间格式统一、字段按类型；`place` 增加**正式字段** `existed_period`（不走候选池，与 ≥5 规则冲突，已判例外），语义为「该地点被使用或存在的时期」；`plc-0002` 的 `-3500` / `-2100` 迁入，provenance 只留出处。见 `2026-12-03-b5-time-field-decision.md`。
- **B1a**：K1 优先，`work_ref` 禁 `unresolved:`；G1 只列 `work_ref` 一项例外，硬约束字段新增须在契约同一处显式登记；无 `wrk-` 的 publication 记 `pending`、不建卡。卡内 `unresolved:` 扫描 0 条。见 `2026-12-03-b1a-k1-priority-decision.md`。

## 11. 落地动作与影响文件

| 项 | 状态 | 落地动作 | 影响文件 |
|---|---|---|---|
| B5 | 已裁待落地 | 新增 `place.existed_period`；`plc-0002` 年代迁入；provenance 只留出处 | `types.yaml`、字段清单、`plc-0002`（未来） |
| B1a | 已裁待落地 | G1 加 `work_ref` 例外；publication 无 work 记 `pending`；unresolved 扫描 | 契约、workflow、publication 卡（未来） |
| B1b | 已落地（批 3） | `participants[].evidence_ref` 改可选；校验器第 206 行与 required 表已同步 | 校验器、required-field-priority.md |
| B12 | 已定关闭 | 按必填优先级表实现 FAIL / 跳过；补 ref 可解析性检查 | 校验脚本、`required-field-priority.md` |
| tracking | 已落地（批 2） | `version` ×4、`evidence_status` ×5 已补；`plc-0001` 留空待处置；`confidence` / `consensus` 可选 | 5 张旧卡、tracking 字段 |
| version 基线 | 已裁 | `version=1` = 首次成卡基线；tracking 回填与 summary 依据行不计入 | `2026-12-03-version-baseline.md` |
| B9 | 规则闭环 + 值域入池 | `label` ⊆ `quote`；`规范名` 入候选池 | label 校验、`value-domain-candidates.md` |
| B10 | 已裁待落地 | `locator` 用 `行 N（图注）`；括号部分 warn | 校验脚本、相关 locator |
| B11 | 已裁待落地 | summary 末尾统一「依据：行 N」；关键实体/数值只 warn | 校验脚本、summary 流程 |
