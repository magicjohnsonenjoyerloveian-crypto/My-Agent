# 结构反馈 — full1 / trm-0001

日期：2026-12-02

- 来源：`02-sources/full1/full1.md`（113 行；SHA-256 `ac0c7a54711eb145aeacab29074b2bcc030ee9de9f499261800f5fb289f42923`）
- 原件：E:\知识元\full.md（归档时改名 full1.md，字节未变，SHA-256 见上）
- 复制件只读。
- 范围：行 37 与行 39（两条 provenance，不合并）
- 对象：奥杜韦文化（Oldowan）｜`term`
- 卡片：`04-knowledge/terms/trm-0001.yaml`

## 书目信息不全

- `citation` 仅有 `full1/full1.md`。
- 来源未载题名 / 作者 / 版本。
- 不编造出版项。

## term_kind = 其他

- 现行 `term_kind` 六值为：官名 / 地名 / 制度名 / 器物名 / 概念 / 其他。
- 无「考古学文化」值，故填 `其他`；此处「其他」具体指**考古学文化**。
- `term` 无 `summary`；唯一叙述出口是 `definition`，不能用来解释枚举值。
- 已在 `04-knowledge/migrations/known-gaps.md` 记：
  `term_kind 无「考古学文化」值，且 term 无 summary 兜底 — 待第③步评估`

## definition（99 字）

> 奥杜韦文化是考古学家对与「能人」及东非直立人、直立猿人相关的石器工具制造的称呼，得名于坦桑尼亚的奥杜韦峡谷。其工具以溪流中的光滑岩心为原料，用石锤击打剥取薄鳞片石；鳞片石边缘用于切割，岩心用于砍斫。

- 写「是什么」、技术特征与「得名于何地」。
- 未写「最早」「最重要」等评价。

## 两条 provenance

1. `行 37`：`quote` 全行；`paraphrase` 只摘奥杜韦文化相关部分，未写路易斯·利基。
2. `行 39`：`quote` 全行；`paraphrase` 只摘「Mode 1」别名，未写阿舍利 / Mode 2。

## 实际填写字段清单（与 185 行清单比对）

| 字段 | 是否在 185 行清单 |
|---|---|
| `unit_id` | 是 |
| `label` | 是 |
| `label_alt` | 是 |
| `label_alt.value` | 是 |
| `label_alt.script` | 是 |
| `label_alt.kind` | 是 |
| `provenance`（两条） | 是 |
| `provenance.citation` | 是 |
| `provenance.locator` | 是 |
| `provenance.quote` | 是 |
| `provenance.paraphrase` | 是 |
| `term.term_kind` | 是 |
| `term.definition` | 是 |

- 全部命中；未出现清单外字段。

## 省略字段

- `parent_term_ref`：无可判上位术语，省略；未用 `unresolved:`。
- `related_unit_refs` / `derived_from`：未使用。
- `summary`：`term` 无此字段。
- 追踪层六项：验证未定义，本卡不填。

## 第五轮重复检测

- 同一输入再次扫描，命中已建 `trm-0001`；`knowledge_match.status` = `existing_target`。
- `ownership` 问出现 pass / fail 之外的第三值；按「挂起」处理，`state` = `duplicate_skipped`，未建卡。
- `ownership` 返回值域未定义，已记 known-gaps：`ownership 问返回值域未定义（pass / fail 之外存在 existing_target）— 待第③步`。
- 注：`duplicate_skipped` 为本次已办状态，未写入候选状态词表；词表更新待第③步。
- 契约原文（`model-semantic-processing.md:31`）：`status` 只能是 `novel`、`existing_target`、`potential_duplicate`、`potential_conflict` 或 `undetermined`。

## 准入四问

- 来源 pass / 类型 pass / 字段 pass / 归属 pass。
- `knowledge_match.status` = `novel`。
- 候选账本：`03-processing/full1/candidate-ledger.jsonl`

## YAML 断言

- 命令：`python -c "import yaml;d=yaml.safe_load(open('04-knowledge/terms/trm-0001.yaml',encoding='utf-8'));print(type(d),list(d))"`
- 输出：`<class 'dict'> ['unit_id', 'label', 'label_alt', 'provenance', 'term_kind', 'definition']`
- 结论：PASS

## 边界

- 只建奥杜韦文化一张；路易斯·利基、阿舍利、Mode 2、奥杜韦峡谷、东非直立人、能人均未建卡。
- 本卡无年代字段，不涉及公元前。
- 未改契约、未补字段。
