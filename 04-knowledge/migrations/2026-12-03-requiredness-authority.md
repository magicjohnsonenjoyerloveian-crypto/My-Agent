# 必填性权威（已定）

日期：2026-12-03

## 结论：乙

必填性当前硬编码在校验脚本，不在字段清单。

- `scripts/validate_body_template.py`：
  - `TYPE_REQUIRED`：第 161 行起。
  - `CONTAINERS`：第 178 行起。
  - `event.participants` 条目：第 206 行
    `("participants", ["actor_ref", "role"], False)`。
  - requiredness 自检：第 398 行 `required_mirror_issues()`。
  - `_quarantine` 显式跳过：第 562 行 `card_files` 生成。
- `01-domain/step3-field-usage-list.md`：表头第 3 行只有「字段全路径 / 出自契约哪一节 / 用在哪一步」，**没有必填列**；185 行是字段清单，不是必填性权威。
- `04-knowledge/types.yaml`：类型注册表，只有 `fields: defined/undefined`，没有字段级必填性。

## 为什么

批 3 预演说「清单 0 行改动」只在「字段清单」意义上成立；它不能说明必填性没改。`participants[].evidence_ref` 转可选，必须改校验器第 204 行，不能只改清单。

## 批 3 改哪一边

- 改 `scripts/validate_body_template.py` 第 206 行：从 participants 的必填列表移除 `evidence_ref`。
- 字段清单的 `event.participants.evidence_ref` 行保留，因为它是字段存在性清单，不承载必填性。
- `required-field-priority.md` 作为人类可读镜像同步更新。

## 防止漂移

- 已实装 `required_mirror_issues()`（第 398 行）：校验器启动时导出 `TYPE_REQUIRED` / `CONTAINERS`，与 `required-field-priority.md` 的必填表逐行比对；不一致 → FAIL 并打印差异。
- 任何必填性变更仍须在同一次提交中同时更新：
  1. 校验器 `TYPE_REQUIRED` / `CONTAINERS`；
  2. `required-field-priority.md`；
  3. 本迁移记录或新的变更记录。
- 字段清单不是机器可读的必填源；字段存在性与必填性仍是两套语义。
