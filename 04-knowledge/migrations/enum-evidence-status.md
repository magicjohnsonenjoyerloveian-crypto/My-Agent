# evidence_status 枚举映射表

> **本表只做单向 旧→新。禁止反向推导（不得由新值倒推旧值）。**
>
> 日期：2026-12-01
> 状态：**在 Step 3 完成 gate 改写前不得删除；Step 3 必须以本表为对照，不得凭记忆重写。**
> **`evidence_status` 已冻结为五值：`原始 / 转录 / 二次 / 存疑 / 推测`。后续任何扩张须走新裁决。**

## 一、来源与旧值逐值清单

以下为指定文件中实际出现的字面值（非描述）。

### `.agents/skills/03-verification/verify/SKILL.md`

- `unverified`
- `source_backed`
- `partially_verified`
- `externally_verified`
- `model_supported`
- `needs_evidence`（复核标记，不是 evidence_status 层级）
- `verification_level`（字段，L1–L7）

### `.agents/skills/03-verification/verify/references/result-handling.md`

- `unverified`
- `source_backed`
- `partially_verified`
- `externally_verified`
- `model_supported`
- `verification_level`（字段，L1–L7）

### `.agents/guards/apply-gates.md`

- `needs_evidence`（复核标记）
- `externally_verified`
- `confirmed`（consensus 值，不是 evidence_status）

### 同族文件补充

- `source_backed_only` — 出现在 `state-honesty.md`、`no-data-and-browser-research.md`
- `source_backed`、`partially_verified`、`externally_verified`、`model_supported` 亦散见于 `cascade.md`、`type-verification.md`、`claim-evidence-governance.md`

> Step 3 必须一并对照，不得只改三处。

## 二、新枚举定义（五值，冻结）

| 值 | 定义 |
|---|---|
| `原始` | 有直接原始来源支持 |
| `转录` | 来自转录 / 抄录文本，不是原件 |
| `二次` | 来自二手转引 / 二次文献 |
| `存疑` | 有证据，但证据相互矛盾 |
| `推测` | 无直接证据，由模型推断或逻辑推演得出 |

`存疑` 与 `推测` 的区别：`存疑` 是有证据但相互矛盾；`推测` 是根本没有证据。

## 三、evidence_status 映射

| 旧值 | 新值 | 等价依据 | 迁移方式 | 处置 / 说明 |
|---|---|---|---|---|
| `unverified` | 无对应 | 无等价：未验证 = 尚未核；存疑 = 已核且矛盾 | 废弃 | 按 #10 字段省略；不得映射为 `存疑` |
| `source_backed` | `原始` | 原始来源直接支持，与「原始」同义 | 自动 | |
| `partially_verified` | 无对应 | 无等价：部分核实 = 证据不完整；二次 = 二手转引，维度不同 | 人工判定 | 禁止自动迁移；逐条人工判定 |
| `externally_verified` | 无对应 | 无等价：外部核实可能是独立原始来源（→原始），也可能是转引（→二次），字面无法判定 | 人工判定 | 禁止自动迁移 |
| `model_supported` | `推测` | 无直接证据、由模型推断，与「推测」同义 | 自动 | 新增第五值；不得并入 `存疑` |
| `source_backed_only` | `原始` | 仅原始来源，与「原始」同义 | 自动 | 补入逐值清单 |
| `needs_evidence` | 无对应 | 无等价：复核标记，不是证据层级 | 废弃 | gate 逻辑改写或废弃 |
| `verification_level` | 无对应 | 无等价：字段移出追踪层，不是证据层级 | 废弃 | gate 逻辑改写或废弃 |
| `confirmed` | 无对应 | 无等价：consensus 值，不是 evidence_status | 废弃 | 归 consensus 表，不进 evidence_status |

## 四、相关枚举（同批参考）

### confidence

| 旧值 | 新值 | 等价依据 | 迁移方式 |
|---|---|---|---|
| `low` | `低` | 三档程度同义 | 自动 |
| `medium` | `中` | 三档程度同义 | 自动 |
| `high` | `高` | 三档程度同义 | 自动 |

### consensus

| 旧值 | 新值 | 等价依据 | 迁移方式 |
|---|---|---|---|
| `confirmed` | `定论` | 共识状态同义 | 自动 |
| `disputed` | `分歧` | 共识状态同义 | 自动 |
| `tentative` | `孤证` | 语义待判定：暂定未必只有孤证 | 人工判定 |

## 五、gate 降级规则

- 在 Step 3 按本表改写 `verify` / `result-handling` / `apply-gates` 前，**任何依赖 `evidence_status` 的 gate 一律降级为 warn，不得 block**。
- 旧值不会报错，只会永远不命中；不得把「不命中」当作「通过」。
- 本表落地后仍保留；Step 3 改写 gates 时必须逐值对照，不得凭记忆重写。
- 本表不构成实例许可，也不改变 `04-knowledge/types.yaml` 的 `fields` 状态。
