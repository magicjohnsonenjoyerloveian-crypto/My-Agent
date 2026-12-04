# 阅读提炼主链（第三步）

> 本文件只定义「阅读提炼」一条主链。其余四项（补足 / 验证 / 发现 / 呈现）依赖未定，本步不定义。
> 字段白名单：`01-domain/step3-field-usage-list.md`。不在此清单的 unit 字段不得出现在本规格或执行记录中。
> 本文件不含实例、示例值、占位条目。

## 0. 角色定义（判角色）

`角色` = 处理工件中的候选处置状态，不是 unit 字段。

- 承载：`03-processing/<doc-id>/candidate-ledger.jsonl` 的 `payload.knowledge_match.status`
- 取值：
  - `novel` = 新对象
  - `existing_target` = 已有对象
  - `potential_duplicate` = 重复
  - `potential_conflict` = 冲突
  - `undetermined` = 无法判断
- 不进 `04-knowledge/fields.yaml`；不建 `field-gaps.md`。
- `候选` 是 candidate-ledger 的 `state`（值域见 `01-domain/00-naming-and-envelope.md` §0.6），不是本节的 `knowledge_match.status`；两者不合并。
- `knowledge_match.status` 为 `undetermined` 时等同挂起，不得建卡；挂起须记入 ledger 并注明未定原因，不得静默跳过。
- 字段清单中类型层各行的「判角色/类型」对 unit 字段读作「判类型」；「判角色」使用 candidate-ledger，不在 unit 字段清单内。

## 1. 准入四问

四问为「与」关系；全部通过才建卡。任一不过即挂起，并在 `candidate-ledger.jsonl` 记录卡在第几问。

1. **来源准入**：来源是否对该对象作出超出名字的陈述？
   须有至少 1 条 `provenance`，`citation` 非空，且 `quote` / `paraphrase` 含名字之外的实质陈述。
   `locator` 为可选字段，不表述为「可定位」。
2. **类型准入**：对象是否属于 `04-knowledge/types.yaml` 的 13 类之一？
   `civilization` 挂起：判到即挂起，不建 unit、不定义字段。
3. **字段准入**：是否满足该类型的必填字段与校验规则？
4. **归属准入**：是否与现有 unit 重复或冲突？

处置：

- 第 4 问判为重复或冲突：一律挂起并登记；不得合并、不得删除、不得改 `unit_id`、不得自造合并类字段（`superseded_by` 仍挂账）。
- 挂起也是产出，必须落表；不得静默丢弃、不得只留在对话里。

## 2. 主链

| 步骤 | 输入 | 产出（文件 / 字段） | 判定不过时怎么办 |
|---|---|---|---|
| 1. 切分 | `02-sources/<doc-id>/` 来源资产 | `03-processing/<doc-id>/source-map.jsonl`（`block_id` / `source_file` / `line_start` / `line_end` / `read_status`） | `read_status: needs_review` 或无法切分 → 停工并记录缺口；不得进入下一步 |
| 2. 逐段读 | `source-map.jsonl` 的 blocks | `03-processing/<doc-id>/semantic-units.jsonl`（`semantic_unit_id` / `source_block_refs` / `semantic_type` / `summary` / `uncertainty`） | 存在未读 block（`unread > 0`）→ 停工；不得进入候选构造 |
| 3. 发现对象 | `semantic-units.jsonl` | `03-processing/<doc-id>/candidate-ledger.jsonl`（`candidate_id` / `origin_type` / `origin_ref` / `candidate_type` / `payload` / `state`） | 无对象 → `no_candidate_reason`；不确定 → `deferred` 或 `undetermined` |
| 4. 判角色 / 类型 | candidate + 现有 unit 索引 + `04-knowledge/types.yaml` | `payload.knowledge_match.status`（`novel` / `existing_target` / `potential_duplicate` / `potential_conflict` / `undetermined`）；目标目录 `04-knowledge/<types.yaml dir>/` | 角色为 `potential_duplicate` / `potential_conflict` / `undetermined` → 挂起并登记，不建卡；类型为 `civilization` → 挂起；不在 13 类 → 进入 `04-knowledge/other-pool/other-pool.jsonl`，不建卡 |
| 5. 准入四问 | candidate + 字段白名单 + `types.yaml` | `candidate-ledger.jsonl` 的 `decision.status` 与 `decision.reason`；记录卡在第几问 | 任一问不过 → 挂起，记录 `decision.reason`；不得建卡 |
| 6. 建卡 / 补卡 / 挂起 | 通过四问的 candidate | `04-knowledge/<types.yaml dir>/<unit_id>.yaml`（命名与存放以 §0「unit 文件命名与存放」为准）；`candidate-ledger.jsonl` 的 `state` 更新为 `applied` / `deferred` / `blocked` | 建卡失败 → 不得标 `applied`；保留 `deferred` / `blocked`；不得静默丢弃 |
| 7. 记 provenance | 来源 blocks / quotes | 该 unit 的 `provenance` 字段（`citation` / `locator` / `quote` / `paraphrase` / `evidence_ref`） | `provenance` 不成立（无 `citation`）→ 不建卡；挂起并记录 |

### 2.0 发现对象的枚举（第 3 步）

一行或一段里能作为 unit 的对象有几个，就登记几个候选；不得只取一个「段落主体」。

- 一句里同时给出甲的概念定义、乙的生平、丙的行为时，甲、乙、丙各一个候选，可各自建卡，共用同一行 `quote`。
- 同一行被多张卡引用时，`quote` 仍全行照抄（见 §2.1），不因分卡而截断。
- 判类型针对**单个候选**问「它属于哪一类」，不对段落问「这段讲的是什么」。「这段的主角是谁」不是判据 —— 判据是「这段对每一个对象各自说了什么」。
- 枚举不足的后果：候选漏登即该对象不建卡，且不落表，违反「挂起也是产出」。宁可多登一个 `deferred`。

依据：S19 盲判回归（见 `04-knowledge/audit/boundaries.md` B14）。同批 8 段中 2 段被判错，原因均为取了「段落主体」而非逐对象枚举。

## 2.1 provenance 取值规则

一条原文行内含多个对象时：

- `quote` 全行逐字照抄，不得截取（截取即篡改原文边界）。
- `paraphrase` 只摘与本 unit 相关的语句，不概括整行。
- 该行内其他对象不入本卡的任何字段。

> 与 §0.2「时间值格式」并列：均为取值级规则，不新增字段。

## 2.2 summary 压缩规则

summary 压缩三不：

1. 不复述 — 已由结构化字段承载的值（时间、引用、枚举）不得在 summary 重复。
2. 不换主体 — 谁的年代、谁的行为、谁的作品，压缩后主体不得位移。
3. 不改范围 — 不得收窄或扩张（「大陆内外」≠「迁出」；「器物年代」≠「地点年代」）。
4. 无可写则省略 — 结构化字段已覆盖材料全部信息时，summary 省略，不得为填而填。补填的 summary 必然发生主体位移（写成了相邻对象的内容）。

## 3. 缺口

- 无（unit 文件命名与存放以 §0「unit 文件命名与存放」为准；本规格不重复定义）。
- 本步骤不新增字段；若发现字段不足，只能进入 `04-knowledge/migrations/field-gaps.md`，不得就地发明。

## 4. 未定义的四项

- 补足：依赖未定，本步不定义。
- 验证：依赖未定，本步不定义。
- 发现：依赖未定，本步不定义。
- 呈现：依赖未定，本步不定义。

## 5. 约束

- 字段白名单：`01-domain/step3-field-usage-list.md`；不在此清单的 unit 字段不得出现在本规格或执行记录中。
- 处理工件使用 ingest 现有 schema；其中任何指向 unit 的字段名必须使用新名，不得使用旧名。
- 不建实例、不写示例值、不预填模板。
- 不以「流程跑通」当作「流程正确」。

## 6. 建卡顺序依赖

| 先建 | 后建 | 依赖字段 |
|---|---|---|
| `work` | `publication` | `work_ref` |
| `place` | `architecture` | `site_ref` |
| `polity` | `architecture` | `construction_phases[].sponsor_ref` |
| `person` | `event` | `participants[].actor_ref` |

遇到某类型因引用目标未建而无法通过字段准入时，判断被引用对象能否由当前材料独立建卡：

- 能独立建卡 → 先建被引用者，再建引用者（分两卡、两次提交）
- 不能独立建卡（材料仅出现名称）→ 写 `unresolved:<原文>`，卡照建

`publication.work_ref` 例外：必须解析成功。缺 `wrk-` 时不建卡，候选账本记 `pending`，`reason` 写明缺哪张 `wrk-`（对象名 + 需要什么材料）；`work_ref: unresolved:<原文>` 一律 FAIL。

## 7. 补卡

补卡是既有 unit 被新材料再次命中后的更新，不是新建 unit。

### 7.1 触发条件

同时满足：

1. `knowledge_match.status = existing_target`，命中既有 unit。
2. 新材料至少含一项「可由该类型现有字段承载、且旧卡未记录」的事实。
3. 该事实与旧卡不冲突。

不触发：

- 只有名字 / 提及，无新增事实 → 按 B4 记提及无更新，不补卡。
- 新事实无字段承载 → 字段缺口，记 `blocked`，不补卡。
- 与旧卡同字段值矛盾 → 走 7.5。
- 仅新增独立来源、无新事实 → 不算补卡；记 provenance 追加，按 7.6 重算 tracking，不改字段。

### 7.2 判定顺序

Q1 来源 → Q2 类型 → Q4 归属 → 字段差异 → Q3 字段。

与新建卡的 Q1 → Q2 → Q3 → Q4 不同：补卡先确认命中目标和归属，再做字段差异，最后判字段准入；否则会在未确认目标卡上判字段。

### 7.3 写在哪里

- `03-processing/<doc-id>/candidate-ledger.jsonl`：记 `target_ref`、`knowledge_match.status: existing_target`、`decision.reason`（补了哪些字段、依据哪些行）；成功记 `applied`。
- `03-processing/<doc-id>/structure-feedback-<unit_id>.md`：逐项记旧值、新值、来源行、冲突与否。
- `04-knowledge/<types.yaml dir>/<unit_id>.yaml`：原地更新；`unit_id` 不变；不新建文件、目录，不合并卡。
- `version`：字段或 provenance 每次变更 +1；无 `version` 的卡首次补卡记 1。

### 7.4 单向引用

- 先建被引用 unit，再回到引用方把 `unresolved:<原文>` 替换为真实 `unit_id`。
- 只改当前引用方；不在被引用 unit 上新增反向字段。
- 不保留「占位 + 真 id」并存；原文留在 provenance / feedback。
- 全库替换待反查索引定义后再做；本次只改当前工作包内的精确占位。

### 7.5 冲突

- 同字段旧值与新值矛盾：记 `blocked`，详情写 feedback；不新增 `potential_conflict`，不覆盖、不合并、不删除、不改 `unit_id`。
- 多值容器 / `_refs` 可追加，不视为冲突；单值字段值不同即冲突。
- 只补空字段：正常补卡。
- 新材料指向另一对象：不补卡，另立候选。
- B1a 不因补卡解决：K1 禁止 `unresolved:` 的 `work_ref` 仍无合法降级。

### 7.6 provenance 追加与 tracking

- 独立来源按 `citation` 的 doc-id 去重；同一 doc-id 的多个条目算一个来源。
- `consensus` 重算（草案，阈值待裁）：1 源=孤证；≥2 源且无矛盾=主流；≥3 源且无矛盾=定论；有矛盾=分歧。
- `confidence` 重算（草案，阈值待裁）：原始+≥2 独立源=高；原始+1=中；转录 / 二次=中；存疑 / 推测=低。
- 时机：追加 / 删除 provenance 的同一提交，写卡前重算。
- 结果：写卡片 tracking 字段；旧值、新值、独立来源数记入 feedback。卡片尚无 tracking 字段时，先在 feedback 记拟算值，待该卡下次补卡一并落卡。
