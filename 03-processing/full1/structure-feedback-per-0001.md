# 结构反馈 — full1 / per-0001

日期：2026-12-02

- 来源：`02-sources/full1/full1.md`（113 行；SHA-256 `ac0c7a54711eb145aeacab29074b2bcc030ee9de9f499261800f5fb289f42923`）
- 原件：E:\知识元\full.md（归档时改名 full1.md，字节未变，SHA-256 见上）
- 复制件只读。
- 范围：行 65（整段）
- 对象：克里斯蒂安斯泰恩森·托姆森（Jurgensen Thomsen）｜`person`
- 卡片：`04-knowledge/persons/per-0001.yaml`

## 书目信息不全

- `citation` 仅有 `full1/full1.md`。
- 来源未载题名 / 作者 / 版本。
- 不编造出版项。

## 原文译名差异（非身份存疑）

- 原文译名：克里斯蒂安斯泰恩森·托姆森；英文：Jurgensen Thomsen。
- 与通行的 Christian Jürgensen Thomsen 拼写不同；生卒 1788—1865 与通行写法一致，身份已定。
- `label` 照抄原文，不自行更正；这不构成证据问题。
- 规范名待 `label_alt.kind` 扩值，受阻于 B9 值域半边；已作为 B9 值域半边第 2 个实例入池（实例计数 2）。

## 实际填写字段清单（与 185 行清单比对）

| 字段 | 是否在 185 行清单 |
|---|---|
| `unit_id` | 是 |
| `label` | 是 |
| `label_alt` | 是 |
| `label_alt.value` | 是 |
| `label_alt.script` | 是 |
| `label_alt.kind` | 是 |
| `provenance` | 是 |
| `provenance.citation` | 是 |
| `provenance.locator` | 是 |
| `provenance.quote` | 是 |
| `provenance.paraphrase` | 是 |
| `person.birth_at` | 是 |
| `person.death_at` | 是 |
| `person.summary` | 是 |

- 全部命中；未出现清单外字段。

## 省略字段

- `gender`：材料未载，按 N3 省略，不据姓名 / 职业推断。
- `origin_place_ref` / `affiliations` / `related_unit_refs` / `derived_from`：行 65 未载或未使用。
- 追踪层：`version: 1`、`evidence_status: 二次`（批 2）；其余不填。

## 准入四问

- 来源 pass / 类型 pass / 字段 pass / 归属 pass。
- `knowledge_match.status` = `novel`。
- 候选账本：`03-processing/full1/candidate-ledger.jsonl`

## YAML 断言

- 命令：`python -c "import yaml;d=yaml.safe_load(open('04-knowledge/persons/per-0001.yaml',encoding='utf-8'));print(type(d),list(d))"`
- 输出：`<class 'dict'> ['unit_id', 'label', 'label_alt', 'provenance', 'birth_at', 'death_at', 'summary']`
- 结论：PASS

## 边界

- 只建托姆森一张；丹尼尔·威尔逊未建卡。
- `summary` 只写行 65 支持的内容；不写「考古学之父 / 体系创立者」。
- 未改契约、未补字段。
