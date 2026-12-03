# 批 4：G1 与 publication 规则（已就位，未实测）

日期：2026-12-03

## G1

- 改为：「任何 `_ref` / `_refs` 解析失败，必须写 `unresolved:<原文>`，不得留空字符串；`work_ref` 除外。」
- `work_ref: unresolved:<原文>` 一律 FAIL，不再放行。

## publication 建卡前提

- `work_ref` 必须解析成功。
- 缺对应 `wrk-` 时不建卡。
- 候选账本 `state: pending`。
- `reason` 写明缺哪张 `wrk-`：对象名 + 需要什么材料。
- `work_ref: unresolved:<原文>` 不得作为降级写法。

## 诚实标注

- 库里无 publication 卡，G1 例外与 pending 规则**已就位，未实测**。
- 首张 publication 卡建卡时验证。
- 校验输出不打印这条规则的 PASS；没有实例就没有 PASS。

## 同步文件

- `.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md`
  - G1 条文；
  - publication 建卡前提；
  - `event.participants[].evidence_ref` 改为可选，证据以卡级 provenance 为准（B1b 甲）。
- `01-domain/workflow/reading-extraction.md` §6：publication work_ref 例外与 pending。
- `scripts/validate_body_template.py`：`work_ref` unresolved 由 warning 改为 FAIL。
- `.agents/skills/01-intake/ingest/references/body-template.md`：event participants 注释同步。
- `04-knowledge/places/plc-0002.yaml`：恢复 summary / paraphrase 年代；version 3。
- `04-knowledge/migrations/2026-12-03-b1b-evidence-ref-decision.md`：B1b 选甲。
- `04-knowledge/migrations/observation-pool.md`、`review-queue.md`：落地轮结束挂账。
- README / quality 文件未引用 G1 或 work_ref 规则，未改。

## 未实测

- 无 publication 卡，`pending` 与 `work_ref` FAIL 路径没有实例。
- 不在校验器里新增「publication 建卡前提」检查项；本批只改既有 ref 检查。
