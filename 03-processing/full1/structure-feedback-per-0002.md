# 结构反馈 — full1 / per-0002

日期：2026-12-03

- 来源：`02-sources/full1/full1.md`（113 行；SHA-256 `ac0c7a54711eb145aeacab29074b2bcc030ee9de9f499261800f5fb289f42923`）
- 原件：E:\知识元\full.md（归档时改名 full1.md，字节未变，SHA-256 见上）
- 复制件只读。
- 范围：行 65（整段）
- 对象：丹尼尔·威尔逊（Daniel Wilson）｜`person`
- 卡片：`04-knowledge/persons/per-0002.yaml`

## Q1 来源准入

- **pass**。行 65 对威尔逊作出超出名字的陈述：
  - 身份 / 地域：苏格兰、考古学家。
  - 生卒：1816—1892。
  - 行为：以三时代系统为依据；在丹麦国家博物馆模仿托姆森的古器排列；1851 年发表专著；向英语读者介绍「史前」。
- 按现行规则（`citation` 非空、`quote` / `paraphrase` 含名字之外的实质陈述）通过。

## Q2 类型准入

- **pass**。`person`，13 类之一。

## Q3 字段准入

- **pass**。person 无必填类型层字段；信封 `unit_id` / `label` / `provenance` 齐备。
- `birth_at` / `death_at` 为合法 `{from,to}`；`summary` 未超 300 字。
- Q4 归属：无既有 `per-0002`；`per-0001` 是托姆森，不是同一对象。`knowledge_match.status = novel`。

## 实际填写字段

| 字段 | 来源 / 说明 |
|---|---|
| `unit_id` | `per-0002`；按 `types.yaml` 分配 |
| `label` | 行 65，原文译名 |
| `provenance.citation` | `full1/full1.md` |
| `provenance.locator` | 行 65 |
| `provenance.quote` | 行 65 全行 |
| `provenance.paraphrase` | 行 65 中威尔逊相关语句 |
| `birth_at` | 行 65，1816 |
| `death_at` | 行 65，1892 |
| `summary` | 行 65，主体为威尔逊 |
| `version` | `1`；首次建卡 |

## label_alt：待 B9，暂不填

B9 未裁，`label_alt` 暂不写入。两种填法是：

1. **主体照原文**：`label` 用原文译名「丹尼尔·威尔逊」；`label_alt` 放 `Daniel Wilson`，`script: en`，`kind: 外文`。
2. **主体规范化**：`label` 用规范名；原文译名、英文名、异写 / 旧称分别进 `label_alt`，`kind` 按 `异写 / 外文 / 旧称` 选择。

per-0002 的原文名与英文名目前一致，但字段仍留空，等 B9 决定主从规则。

## related_unit_refs：待建关系，留在本文件

字段可空，但关系不能静默消失。行 65 支持以下待建关系：

| 起点 | 终点 | 关系 | 依据 | 状态 |
|---|---|---|---|---|
| `per-0002` | `per-0001` | 以三时代系统为依据，模仿托姆森的古器排列方式 | 行 65 | 待 B2；未写入 `related_unit_refs` |

另：`evt-0001` 的 `participants[].actor_ref` 已由占位替换为 `per-0002`，这是 event → person 单向引用；不在 per-0002 上新增反向字段。

## evidence_ref 结论

- `provenance.evidence_ref`：字段清单未标必填；契约只要求 `quote` / `paraphrase` 至少一项；现有卡均省略。按**可选**处理，per-0002 省略。
- `person.affiliations[].evidence_ref`：仅在建立 affiliation 条目时必填；per-0002 无 affiliation，不涉及。
- `event.participants[].evidence_ref`：必填；evt-0001 仍受 B1b 阻断，不因 per-0002 建卡而解除。
- 结论：B1b 对「可选 provenance 字段」降为「可选字段无类型可指」；对「event participants 必填字段」仍是阻断。

## 省略字段

- `label_alt`：待 B9。
- `gender`：行 65 无陈述，省略，不推断。
- `origin_place_ref`：行 65 只写「在苏格兰」，未述籍贯 / 出身地，省略。
- `affiliations`：行 65 无任职陈述；丹麦国家博物馆是模仿地点，不是任职机构。
- `related_unit_refs`：待 B2，关系记在上表。
- `derived_from`：未使用。
- `consensus` / `confidence`：未启用 tracking；本次不是 provenance 追加，不触发 7.6 重算。
- `evidence_ref`：按上文可选结论省略。

## 准入四问

- 来源 pass / 类型 pass / 字段 pass / 归属 pass。
- `knowledge_match.status` = `novel`。
- 候选账本：`03-processing/full1/candidate-ledger.jsonl`；状态 `applied`。

## YAML 断言

- 命令：`PYTHONIOENCODING=utf-8 python -c "import yaml;d=yaml.safe_load(open('04-knowledge/persons/per-0002.yaml',encoding='utf-8'));print(type(d),list(d))"`
- 输出：`<class 'dict'> ['unit_id', 'label', 'provenance', 'birth_at', 'death_at', 'summary', 'version']`
- `birth_at`: `{'from': '1816', 'to': '1816'}`
- `death_at`: `{'from': '1892', 'to': '1892'}`
- `version`: `1`
- 结论：PASS

## 边界

- 只建 per-0002；未建 per-0001、evt-0001 之外的新卡。
- 未改 `plc-0001` / `plc-0002` / `trm-0001` / `per-0001`。
- 未改契约、未改 `types.yaml`、未改 `body-template`。
