# 必填性权威（已定）

日期：2026-12-03

## 结论：乙

必填性当前硬编码在校验脚本，不在字段清单。

- `scripts/validate_body_template.py`：
  - `TYPE_REQUIRED`：第 159 行起。
  - `CONTAINERS`：第 176 行起。
  - `event.participants` 条目：第 204 行
    `("participants", ["actor_ref", "role", "evidence_ref"], False)`。
- `01-domain/step3-field-usage-list.md`：表头第 3 行只有「字段全路径 / 出自契约哪一节 / 用在哪一步」，**没有必填列**；185 行是字段清单，不是必填性权威。
- `04-knowledge/types.yaml`：类型注册表，只有 `fields: defined/undefined`，没有字段级必填性。

## 为什么

批 3 预演说「清单 0 行改动」只在「字段清单」意义上成立；它不能说明必填性没改。`participants[].evidence_ref` 转可选，必须改校验器第 204 行，不能只改清单。

## 批 3 改哪一边

- 改 `scripts/validate_body_template.py` 第 204 行：从 participants 的必填列表移除 `evidence_ref`。
- 字段清单的 `event.participants.evidence_ref` 行保留，因为它是字段存在性清单，不承载必填性。
- `required-field-priority.md` 作为人类可读镜像同步更新。

## 防止漂移

- 任何必填性变更必须在同一次提交中同时更新：
  1. 校验器 `TYPE_REQUIRED` / `CONTAINERS`；
  2. `required-field-priority.md`；
  3. 本迁移记录或新的变更记录。
- 目前没有自动化的「校验器 ↔ 必填表」交叉检查；字段清单不是机器可读的必填源。未来若要让两者自动对齐，需要把必填性写入机器可读表（或给字段清单加必填列）。
