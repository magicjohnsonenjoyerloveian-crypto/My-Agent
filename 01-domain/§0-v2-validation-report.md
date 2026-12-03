# §0 v2 校验报告（第 5 步）

日期：2026-12-01
范围：`01-domain/00-naming-and-envelope.md`、`04-knowledge/types.yaml`、`knowledge-unit-field-contract.md`、目录与实例状态。
结论：规则 1–6 **PASS**；规则 7 **N/A（需实例）**；附加检查全部通过。

## 规则 1–7 + 三态

| # | 规则 | 结果 | 依据 |
|---|---|---|---|
| 1 | 键名一律英文 snake_case，不得中文键 | PASS | 契约新 schema 字段均为 snake_case；中文仅作值 / 枚举说明 |
| 2 | 前缀语义 `_id` / `_ref` / `_refs` / `_at` / `_from` / `_to` / `_kind` / `_note` | PASS | 信封、引用、时间章节均已使用对应后缀 |
| 3 | 组名只作一级容器，容器用复数 | PASS | `members` / `alliances` / `records` / `holdings`；新 schema 不再使用 `marriages` / `transcriptions_and_citations` |
| 4 | 叶子可判定 + 叙述白名单 | PASS | 叙述出口仅 `definition` / `abstract` / `summary`；旧叙述字段只出现在迁移/改向表 |
| 5 | null / [] 三态 | PASS | 字段契约第十节明确：省略 / null / [] |
| 6 | civilization 定稿前只允许信封字段 | PASS | 实际字段：`unit_id` / `label` / `label_alt` / `provenance`；`types.yaml` 为 `fields: undefined`；无 TODO 占位；无从其他类型反推字段 |
| 7 | 跨源边单向 | N/A | 需实例才能验证；当前无 unit 实例 |
| + | 三态检查 | PASS | 不要求写满字段、不以 null 占位、不自动补 null；无实例可补 |

## 规则 6 重跑明细（文本级，不依赖实例）

| 检查 | 结果 |
|---|---|
| `types.yaml` civilization 记录 | `{name: civilization, dir: civilizations/, prefix: civ, fields: undefined}` |
| 契约 civilization 允许字段 | `unit_id` / `label` / `label_alt` / `provenance` |
| 追踪层字段是否允许 | 不允许（civilization 定稿前只允许信封字段） |
| 类型层字段是否允许 | 不允许 |
| TODO 占位字段名 | 无（唯一出现是禁止性条款「不得使用 TODO 占位字段名」） |
| 从其他类型反推的字段 | 无 |
| 结论 | **PASS** |

## 附加检查

| 检查 | 结果 | 说明 |
|---|---|---|
| types.yaml 13 类 | PASS | 13 条记录 |
| 前缀与裁决一致 | PASS | `civ/fam/per/ins/pol/plc/ach/arv/wrk/pub/trm/prc/evt` |
| 目录与注册表一致 | PASS | 13 目录 = 13 注册 |
| 注册目录仅 `.gitkeep` | PASS | 无 unit 实例 |
| 禁用前缀登记 | PASS | `arc` / `bld` / `ku` |
| 字段契约新章节齐全 | PASS | 一至十四节 |
| 信封字段齐全 | PASS | `unit_id` / `label` / `label_alt` / `provenance` |
| kind 六项 | PASS | 别名 / 异写 / 外文 / 旧称 / 副题 / 原名 |
| 容器名 | PASS | `alliances` / `records` / `holdings` |
| 引用字段改名 | PASS | `related_unit_refs` 等 |
| 时间字段 | PASS | `birth_at` / `death_at` / `created_at` / `sent_at` / `{from, to}` |
| 叙述白名单 | PASS | `summary` / `definition` / `abstract` |
| evidence_status 五值 | PASS | `原始 / 转录 / 二次 / 存疑 / 推测`；映射表已更新 |
| 引用完整性（契约） | PASS | `_ref` 可解析，否则 `unresolved:<原文>`；实例级 N/A |
| `derived_from` map | PASS | 契约第十一节；键须存在，`source_type` 取 `types.yaml` 类型名；实例级 N/A |
| `body-template.md` 未改 | PASS | `git diff --quiet HEAD` |
| `ku-field-spec.md` 标记为非契约 | PASS | 已加 §0 v2 生效说明 |
| 关键文件存在 | PASS | `00-naming-and-envelope.md` / `types.yaml` / 迁移清单 / 目录对账 |
| 无 unit 实例文件 | PASS | 仅 `.gitkeep` |

## 已知遗留（不冒充通过）

1. `body-template.md` 本批未改，字段与 §0 v2 存在差异；按裁决待第 2 批之后处理。
2. `verify` / `result-handling.md` / `apply-gates.md` 仍使用旧 `evidence_status` 枚举；映射表已落盘 `04-knowledge/migrations/enum-evidence-status.md`，相关 gate 已临时降级为 **warn**，Step 3 按表改写。
3. 类型专有字段未落定；`types.yaml` 中除 `civilization` 为 `undefined` 外均为 `envelope-only`。
4. 当前无 unit 实例，规则 6、7 的实例级校验为 `N/A`；不得据此声称实例可通过。

## 第 2 批：family / archive 字段校验

| 检查 | 结果 |
|---|---|
| `types.yaml` family / archive `fields: defined` | PASS |
| `00-naming-and-envelope.md` 类型表同步 | PASS |
| family 字段齐全（members / alliances / custody / records / summary / derived_from） | PASS |
| archive 字段齐全（custodian_ref / custody_kind / holdings / entries / related_unit_refs / summary / derived_from） | PASS |
| 类型级校验规则 F1–F5 / A1–A3 / G1 | PASS |
| 无 `scope` / `abstract` / `title` 容器键 | PASS |
| 骨架仅字段名、无值 | PASS |
| 无 unit 实例 | PASS |
| `body-template.md` 未改 | PASS |

结论：第 2 批 **16 项 PASS / 0 FAIL**。

## 第 2 批补丁校验

| 检查 | 结果 |
|---|---|
| `derived_from` 使用点路径 `custody.place_ref`，无 `[]` | PASS |
| `00-naming-and-envelope.md` #11 加入点路径规则 | PASS |
| D1–D3（derived_from 键解析） | PASS |
| F6–F7（object_ref / item_ref 目标类型） | PASS |
| W1（family.related_unit_refs 与 members 重复 → WARN） | PASS |
| `known-gaps.md` 记录 object 类型缺口 | PASS（当时记录；2026-12-03 已转 `04-knowledge/audit/boundaries.md` O1） |
| family 顶层与骨架含 `related_unit_refs` | PASS |
| 无实例、`body-template.md` 未改 | PASS |

结论：第 2 批补丁 **13 项 PASS / 0 FAIL**。

## 第 3 批：polity / architecture 字段校验

| 检查 | 结果 |
|---|---|
| `types.yaml` polity / architecture `fields: defined` | PASS |
| `00-naming-and-envelope.md` 类型表同步 | PASS |
| polity 顶层字段齐全（authority_bearer_refs / legitimation / succession_rule / jurisdiction_* / fiscal_basis / seat_ref / related_unit_refs / summary / derived_from） | PASS |
| architecture 顶层字段齐全（site_ref / footprint_area / storeys / function_primary / condition / related_unit_refs / summary / derived_from） | PASS |
| 无嵌套 `jurisdiction` / `footprint` 对象 | PASS |
| `procedure[]` 容器与「只记规则、不记事件」约束 | PASS |
| P1–P5 / R1–R6 | PASS |
| 跨源边单向（seat_ref / sponsor_ref） | PASS |
| 无 `polity_refs` 反查 | PASS |
| 无实例、`body-template.md` 未改 | PASS |

结论：第 3 批 **19 项 PASS / 0 FAIL**。

## 第 4 批：8 类字段校验

| 检查 | 结果 |
|---|---|
| `types.yaml` 除 civilization 外 12 类 `defined`；civilization `undefined` | PASS |
| `00-naming-and-envelope.md` 类型表同步 | PASS |
| 6.5–6.13 八类章节齐全 | PASS |
| 8 类字段齐全（person / institution / place / work / publication / term / procedure / event） | PASS |
| N1–N3 / I1–I3 / L1–L4 / K1–K2 / B1 / T1–T2 / C1–C3 / E1–E3 / W2–W3 | PASS |
| polity `procedure_unit_refs` 与 W2/W3 | PASS |
| 单向边清单；无 `publication_refs` / `children_refs` / `member_refs` / `event_refs` 字段行 | PASS |
| publication 用 `abstract`、term 用 `definition`、event 用 `occurred_at` | PASS |
| 无实例、`body-template.md` 未改 | PASS |

结论：第 4 批 **25 项 PASS / 0 FAIL**（含 2 项误报复核：`member_refs` 只在禁止表/通用映射，`summary` 只在「非 summary」说明中）。

## 第 5 批：body-template 同步校验（V1–V5）

| 检查 | 结果 |
|---|---|
| V1 模板与契约字段集双向相等（12 类） | PASS |
| V2 无预填 `null` / `[]` / `""` | PASS |
| V3 字段行无非注释值 | PASS |
| V4 无已删字段（title / name_en / name_zh / sources / scope / legitimation_note / type / status / rule_note） | PASS |
| V5 无 civilization 骨架节 | PASS |
| 12 类骨架齐全，单文件，无示例数据 | PASS |
| 无实例、`body-template.md` 已按 5.2–5.6 重写 | PASS |

结论：V1–V5 **PASS**。校验脚本：`scripts/validate_body_template.py`；CI：`.github/workflows/quality.yml`。
说明：当前仓库此前无既有校验脚本；本批新增该脚本并接入 CI。Step 3 汇总校验时应并入同一次运行。
