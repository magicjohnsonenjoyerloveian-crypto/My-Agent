# 结构反馈 — full1 / evt-0001

日期：2026-12-02

- 来源：`02-sources/full1/full1.md`（113 行；SHA-256 `ac0c7a54711eb145aeacab29074b2bcc030ee9de9f499261800f5fb289f42923`）
- 原件：E:\知识元\full.md（归档时改名 full1.md，字节未变，SHA-256 见上）
- 复制件只读。
- 范围：行 65（整段）
- 对象：1851 年威尔逊发表三时代体系｜`event`
- 卡片：`04-knowledge/events/evt-0001.yaml`

## 书目信息不全

- `citation` 仅有 `full1/full1.md`。
- 来源未载题名 / 作者 / 版本。
- 不编造出版项。

## event_kind 选择

- 选 `其他`。
- 理由：发表专著使一套分期法传开，不构成制度本身的改变（制度变更指改元、变法、废藩等）；现有六值无学术 / 技术 / 文化类事件，故只能取 `其他`。
- 不选 `制度变更`：避免日后检索「制度变更」命中学术发表。

## occurred_at

- 行 65 明载 1851 年。
- `{from: "1851", to: "1851"}`，单点。
- 未用「19 世纪中叶」。

## place_ref

- 材料未载事件发生地；省略。
- 丹麦国家博物馆是威尔逊模仿托姆森排列方式的地点语境，不是本事件发生地；苏格兰是人物国籍 / 活动语境；均不顶替。

## participants

- 托姆森：`actor_ref: per-0001`（已建 unit，ref 解析成功）；`role: 参与`；note：其古器排列方式被威尔逊模仿，是否直接参与待考。
- 威尔逊：`actor_ref: per-0002`（已建，见 `structure-feedback-per-0002.md`）；`role: 主使`；note：1851 年发表专著。
- 两条并存；未两条都省略。
- `participants[].evidence_ref` 必填，但库中无 evidence 类型，任何值均无法解析；本项为字段层缺口，按缺料停工处理。已删除该字段，未以 `unresolved:<位置>` 顶替。

## 补卡后更新（2026-12-03）

- per-0002 已由行 65 建卡；本卡 `participants[].actor_ref` 由 `unresolved:丹尼尔·威尔逊` 替换为 `per-0002`。
- 原占位文本保留在 `provenance.quote` 与本反馈中，不再留在 `actor_ref`。
- 本卡仍为 `blocked`：`participants[].evidence_ref` 必填但无 evidence 类型（B1b），不因 `actor_ref` 解析而解除。
- `version: 1`：首次字段变更。

## summary 省略

- 本事件全部材料信息已由 `occurred_at` / `participants` / `event_kind` 覆盖。
- `summary` 无可写内容，按三态省略；不填、不写 null。

## 实际填写字段清单（与 185 行清单比对）

| 字段 | 是否在 185 行清单 |
|---|---|
| `unit_id` | 是 |
| `label` | 是 |
| `provenance` | 是 |
| `provenance.citation` | 是 |
| `provenance.locator` | 是 |
| `provenance.quote` | 是 |
| `provenance.paraphrase` | 是 |
| `event.occurred_at` | 是 |
| `event.event_kind` | 是 |
| `event.participants` | 是 |
| `event.participants.actor_ref` | 是 |
| `event.participants.role` | 是 |
| `event.participants.note` | 是 |

- 已填字段全部命中；未出现清单外字段。
- `participants[].evidence_ref` 未填（字段缺口）；`event.summary` 省略。

## 字段缺口

- `participants[].evidence_ref`：必填但库无 evidence 类型，不可解析；已删除字段，按缺料停工。
- 已记 known-gaps：`容器内 evidence_ref 必填但库无 evidence 类型，不可解析 — 待第③步`。

## 省略字段

- `label_alt`：来源无英文事件名。
- `place_ref`：来源未载事件发生地。
- `cause_refs` / `outcome_refs`：行 65 未载。
- `related_unit_refs` / `derived_from`：未使用。
- 追踪层六项：仅启用 `version: 1`（本次字段变更）；其余不填。

## 准入四问

- 来源 pass / 类型 pass / 字段 blocked（`participants[].evidence_ref` 字段缺口）/ 归属 pass。
- `knowledge_match.status` = `novel`。
- 候选账本：`03-processing/full1/candidate-ledger.jsonl`；账本状态按缺料停工为 `blocked`。

## YAML 断言

- 命令：`python -c "import yaml;d=yaml.safe_load(open('04-knowledge/events/evt-0001.yaml',encoding='utf-8'));print(type(d),list(d))"`
- 输出：`<class 'dict'> ['unit_id', 'label', 'provenance', 'occurred_at', 'event_kind', 'participants', 'version']`
- `participants`: 2
- `version`: 1
- `occurred_at`: `{'from': '1851', 'to': '1851'}`
- `event_kind`: `其他`
- 结论：PASS

## 边界

- 只建这一张 event；丹尼尔·威尔逊见 `per-0002`，丹麦国家博物馆未建卡。
- 托姆森仅以 `per-0001` 引用，未新建。
- 未改契约、未补字段。
