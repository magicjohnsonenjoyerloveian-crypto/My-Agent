# 结构反馈 — full1 / plc-0001

日期：2026-12-02

- 来源：`02-sources/full1/full1.md`（113 行；SHA-256 `ac0c7a54711eb145aeacab29074b2bcc030ee9de9f499261800f5fb289f42923`）
- 原件：E:\知识元\full.md（归档时改名 full1.md，字节未变，SHA-256 见上）
- 复制件只读。
- 小节：`石器时代的迁徙`（行 27–31）
- 对象：`非洲`（Africa）｜`place`
- 卡片：`04-knowledge/places/plc-0001.yaml`

## 书目信息不全

- `citation` 仅有 `full1/full1.md`。
- 来源未载题名 / 作者 / 版本。
- 不编造出版项。

## 选取说明

- 小节内第一个具名地点为「非洲」。
- 未出现具体遗址、洞穴、聚落名；只出现大区域名（非洲、澳大利亚、美拉尼西亚）。
- 按指令取第一个大区域「非洲」。
- 未建 `publication` / `work` / 关于本文的卡。

## 已填字段

- `unit_id` / `label` / `provenance` / `place_kind` / `summary`
- `place_kind` = `区域`
- `summary` 只写地点的直接陈述；`paraphrase` 保留原文句意；两者分工不同。
- `provenance.quote` 为 `行 29` 完整原文；两项论断（约 10 万年前起源于非洲 / 10 万至 5 万年前迁出）同处行 29。

## 省略字段（来源未载）

- `label_alt`（来源无英文名）
- `admin_parent_ref` / `coord_lat` / `coord_lng`（来源未载）
- `related_unit_refs` / `derived_from`（未使用）
- 追踪层六项（验证未定义，本卡不填）

## 准入四问

- 来源准入：PASS（provenance 至少 1 条，citation 非空）
- 类型准入：PASS（place，13 类之一）
- 字段准入：PASS（place_kind 必填；summary 可选）
- 归属准入：PASS（无既有 place，knowledge_match.status = novel）
- 候选账本：`03-processing/full1/candidate-ledger.jsonl`

## YAML 断言

- 命令：`python -c "import yaml;d=yaml.safe_load(open('04-knowledge/places/plc-0001.yaml',encoding='utf-8'));print(type(d),list(d))"`
- 输出：`<class 'dict'> ['unit_id', 'label', 'provenance', 'place_kind', 'summary']`
- 结论：PASS

## 材料观察

- 材料对「非洲」本身几乎无独立描述；`place` 仅要求 `place_kind`，建卡门槛偏低。
- 已在 `04-knowledge/migrations/known-gaps.md` 记一行，待第④步评估。

## 新 Q1 复核（2026-12-03）

- 按新 Q1「来源对该对象作出超出名字的陈述」复核：**不过（存疑）**。
- 行 29 只把非洲作为人类起源 / 迁出地点，未对非洲本身作超出名字的陈述。
- 卡上标记待复核；不删不改。B8 复活。

## 卡点

- 小节只有大区域，没有更具体的地点；无法细化 `place_kind` 或坐标。
- `provenance.locator` 依赖冻结行号（`行 29`）；任何重排/改行都会失效。
- `unit_id` 使用 `plc-0001`（首个 place unit；无既有 place）。
- 未改契约、未补字段。
