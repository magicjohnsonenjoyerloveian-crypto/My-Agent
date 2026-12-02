# 结构反馈 — full1 / pub-0001（未建卡）

日期：2026-12-02

- 来源：`02-sources/full1/full1.md`（113 行；SHA-256 `ac0c7a54711eb145aeacab29074b2bcc030ee9de9f499261800f5fb289f42923`）
- 原件：E:\知识元\full.md（归档时改名 full1.md，字节未变，SHA-256 见上）
- 复制件只读。
- 范围：行 103（正文提及）、行 110（书目条目）
- 对象：Clive Ponting《World History: A New Perspective》（London: Chatto & Windus, 2000）｜`publication`
- 卡片：无。

## 书目信息

- 行 103 载作者与书名；行 110 载出版地、出版社与年份。
- `citation` 仅有 `full1/full1.md`；来源未载 ISBN / 版次，不编造。
- 原文行 110：

> Ponting, Clive. World History: A New Perspective. London: Chatto & Windus, 2000.

## K1 — `work_ref` 不可解析

- `publication.work_ref` 必填，目标限 `wrk-`。
- 库中无 `works/` 目录，无任何 `wrk-` unit。
- K1 明禁以 `unresolved:` 绕过（版本必有著作归属）。
- 本轮不建 work 卡。
- 结果：字段准入 `blocked`。

## K2 — `medium` 无适用值

- `publication.medium` 必填，六值：`刻本` / `抄本` / `活字` / `石印` / `影印` / `数字`。
- 该对象为 2000 年 London: Chatto & Windus 现代排印本，六值均不适用。
- 不得以「未知」占位；K2 规定未载则整条不成立。
- 结果：字段准入 `blocked`。

## 不做的处置

- 不建 `pub-` 卡。
- 不建 `wrk-` 卡。
- 不填 `medium`，不选近似值。
- 不以 `unresolved:` 绕过 `work_ref`。
- 不改契约、不加枚举、不就地发明字段。

## 准入四问

- 来源 pass（`citation` 非空，行 110 可全文引用）。
- 类型 pass（已出版书目版本归 `publication`；其抽象文本归 `work`）。
- 字段 blocked（K1 + K2）。
- 归属 pass（无既有 `publication` / `work`）。
- `knowledge_match.status` = `novel`。
- 账本状态 = `blocked`。

## 账本记录

- `candidate_id`：`cand-full1-pub-0001`
- `state`：`blocked`
- 无 `target_ref`：本轮不建卡，且无既有目标 unit。
- 记录位置：`03-processing/full1/candidate-ledger.jsonl`。

## 实际写入字段清单

- 无 unit 文件，故无字段写入。
- `work_ref` / `medium` / `issued_at` / `publisher_ref` / `abstract` 均未落盘。

## 边界

- 只处理 Ponting 一种；未处理行 103–114 内其余参考书。
- 未建 Clive Ponting、Chatto & Windus 等关联对象。
- 未改契约、未补字段、未新增枚举值。
