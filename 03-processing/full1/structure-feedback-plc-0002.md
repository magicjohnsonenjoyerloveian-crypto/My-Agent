# 结构反馈 — full1 / plc-0002

日期：2026-12-02

- 来源：`02-sources/full1/full1.md`（113 行；SHA-256 `ac0c7a54711eb145aeacab29074b2bcc030ee9de9f499261800f5fb289f42923`）
- 原件：E:\知识元\full.md（归档时改名 full1.md，字节未变，SHA-256 见上）
- 复制件只读。
- 范围：行 70（图注）与行 75 末句（「在英国湖区……（图1.04）。」）
- 对象：兰代尔派克（Langdale Pike）｜`place`
- 卡片：`04-knowledge/places/plc-0002.yaml`

## 书目信息不全

- `citation` 仅有 `full1/full1.md`。
- 来源未载题名 / 作者 / 版本。
- 不编造出版项。

## 公元前纪年约定

- §0.2 原文：`年份编号采用历史纪年（无公元 0 年）：负号即公元前年份，"-0500" 表示公元前 500 年；本库不沿用 ISO 8601 的年份编号规则。`
- 按此：公元前 3500 → `-3500`，公元前 2100 → `-2100`。
- `place` 无结构化时间字段（`existed_period` 仍在 known-gaps 待第③步评估）；本卡将年代写入 `summary` 叙述，未新增字段、未自定字段。
- 若将来新增 `existed_period`，应写 `{from: "-3500", to: "-2100"}`。
- `summary` 将年代归属于「斧头工场产品」，不归于地点本体；器物年代 ≠ 地点存续年代。

## 图注作为来源

- 行 70 为图注，属编辑体例，非作者正文。
- 年代信息只在此处；行 75 只说明原料与地区，故据图注取年代，并另取行 75 说明湖区 / 绿岩。
- 两条 provenance 分列，未合并。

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
| `place.place_kind` | 是 |
| `place.summary` | 是 |

- 全部命中；未出现清单外字段。
- `provenance` 有两条，字段集合不变。

## 省略字段

- `admin_parent_ref` / `coord_lat` / `coord_lng`：行 70/75 未载。
- `related_unit_refs` / `derived_from`：未使用。
- 追踪层六项：验证未定义，本卡不填。

## 准入四问

- 来源 pass / 类型 pass / 字段 pass / 归属 pass。
- `knowledge_match.status` = `novel`。
- 候选账本：`03-processing/full1/candidate-ledger.jsonl`

## YAML 断言

- 命令：`python -c "import yaml;d=yaml.safe_load(open('04-knowledge/places/plc-0002.yaml',encoding='utf-8'));print(type(d),list(d))"`
- 输出：`<class 'dict'> ['unit_id', 'label', 'label_alt', 'provenance', 'place_kind', 'summary']`
- 结论：PASS

## 边界

- 只建兰代尔派克一张；英国湖区未建卡。
- `place_kind` = `山川`（山峰按山川取值）。
- 未改契约、未补字段。
