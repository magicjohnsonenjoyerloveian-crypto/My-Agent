# 结构反馈 — full3 / plc-0001（既有对象命中）

日期：2026-12-03

- 来源：`02-sources/full3/full3.md`（181 行；SHA-256 `cfa5c86df79fbfdd5733e458f63e993a7bffccde1513228eeb2671e0409916f2`）
- 原件：E:\知识元\full3.md（归档时复制为 full3.md，字节未变，SHA-256 见上）
- 复制件只读。
- 范围：行 1–20（章题 + 简介；简介本体为行 4–20）
- 对象：非洲｜`place`
- 卡片：无；命中既有 `04-knowledge/places/plc-0001.yaml`。

## 选取说明

- 行 1–20 是 full3 中唯一提到既有 unit 的小节范围。
- 行 14 出现「非洲北部」；既有 `plc-0001` 的 `label` 为「非洲」，`place_kind` 为「区域」。
- 「非洲北部」是该既有区域的范围提及，不是新的独立地点对象。
- 同一范围内另有苏美尔、埃及文明、希腊、罗马、柏拉图、帕特农神庙、罗马帝国、苏格兰等名称；本轮只处理指定的「非洲」，其余不建候选、不建卡。

## 原文依据

- `citation`：`full3/full3.md`
- `locator`：`行 14`
- `quote`：行 14 全文（见账本与下方摘录）
- `paraphrase`：行 14 称罗马帝国扩张至非洲北部，最北至苏格兰；此处「非洲北部」位于既有「非洲」区域之内。

> 他们致力于扩张，到公元2世纪，罗马帝国从近东的幼发拉底河扩展至非洲北部，最北至苏格兰。

## 判定

- `knowledge_match.status` = `existing_target`。
- 命中目标：`04-knowledge/places/plc-0001.yaml`。
- 不是 `novel`：既有区域 unit 已存在。
- 不是 `potential_duplicate`：没有出现同物异名的第二个对象；只是既有区域的范围提及。
- 不是 `potential_conflict`：来源没有给出与 `plc-0001` 相矛盾的名称、类型或范围断言。

「非洲北部」判为 plc-0001 之部分，依据：行 14 语境为罗马帝国扩张所至的地理范围，与 plc-0001（区域级 place）为包含关系，非独立聚落。

## 为什么不建卡

- 既有 `plc-0001` 已覆盖「非洲」这一区域对象。
- 本轮不新建「非洲北部」place：材料只把它作罗马扩张的地理边界，未给出可独立成卡的区域边界、坐标或行政关系。
- 不合并、不删除、不改 `plc-0001` 的 `label` / `place_kind` / `summary`。
- 补卡 / 回填机制仍未定义；不把这次命中当作补卡操作。

## 准入四问

- 来源 pass：`citation` 非空，行 14 可全文引用。
- 类型 pass：`place`，13 类之一。
- 字段 pass：本轮不建新卡，既有 unit 字段不再判。
- 归属 existing_target：命中 `plc-0001`；按第三值记录，不视为 fail。
- 账本状态：`deferred`。
  - 不是 `duplicate_skipped`：输入不是已处理输入的完全重复，而是新来源中的既有对象提及。
  - 取 `deferred` 的理由：命中既有 unit 后的补卡机制未定，按 §0.6 的「补卡机制未定」挂起。
- 候选账本：`03-processing/full3/candidate-ledger.jsonl`。

## 未写入的字段

- 无 unit 文件，故无字段写入。
- 未写 `label_alt`、`admin_parent_ref`、`coord_lat`、`coord_lng`、`summary`、`related_unit_refs`、`derived_from`。
- 未改 `plc-0001`。

## 边界

- 只处理「非洲」；未建苏美尔、埃及文明、希腊、罗马、柏拉图、帕特农神庙、罗马帝国、苏格兰等任何卡。
- 未改契约、未补字段、未新增枚举。
- 未用 `unresolved:` 绕过任何必填。
