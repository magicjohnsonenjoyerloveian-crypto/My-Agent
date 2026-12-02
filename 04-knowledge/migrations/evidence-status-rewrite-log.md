# evidence_status 三处改写清单

日期：2026-12-02
范围：
- `.agents/skills/03-verification/verify/SKILL.md`
- `.agents/skills/03-verification/verify/references/result-handling.md`
- `.agents/guards/apply-gates.md`

规则：逐值处理；无对应值删除判断分支，不换值；`confirmed` 归 consensus，统一写 `定论`，不保留旧值。

## 改写清单

| 文件 | 旧值 | 新值 | 处置方式 |
|---|---|---|---|
| verify/SKILL.md | `source_backed` | `原始` | 映射（强制规则 6；结果字段列表） |
| verify/SKILL.md | `model_supported` | `推测` | 映射（强制规则 6；结果字段列表） |
| verify/SKILL.md | `confirmed` | `定论` | 移层（consensus；强制规则 4） |
| verify/SKILL.md | `unverified` | — | 删分支（结果字段列表） |
| verify/SKILL.md | `partially_verified` | — | 删分支（强制规则 7；结果字段列表） |
| verify/SKILL.md | `externally_verified` | — | 删分支（结果字段列表） |
| verify/SKILL.md | `needs_evidence` | — | 删分支（多来源模式第 5 条） |
| verify/SKILL.md | `verification_level` | — | 删字段（强制规则 2；结果字段；级联 L1–L7 标签） |
| verify/SKILL.md | `source_backed_only` | — | 不存在 |
| result-handling.md | `source_backed` | — | 删表（旧 claim_scope 上限表；不替换为五值） |
| result-handling.md | `model_supported` | `推测` | 映射（阻断规则；正文格式） |
| result-handling.md | `confirmed` | `定论` | 移层（consensus；阻断规则第 36 行） |
| result-handling.md | `unverified` | — | 删分支（正文格式旧枚举） |
| result-handling.md | `partially_verified` | — | 删表（旧 claim_scope 上限表） |
| result-handling.md | `externally_verified` | — | 删分支 / 删表（阻断规则；旧表；旧条件段） |
| result-handling.md | `needs_evidence` | — | 不存在 |
| result-handling.md | `verification_level` | — | 删字段（第一节第 6 条；第二节字段；正文「验证层级」） |
| result-handling.md | `source_backed_only` | — | 不存在 |
| apply-gates.md | `source_backed` | — | 不存在（旧措辞 source-backed 改为中文） |
| apply-gates.md | `model_supported` | — | 不存在 |
| apply-gates.md | `confirmed` | `定论` | 移层（consensus；Claim Gate 5；Evidence Apply Gate 5；Controlled Automation 5） |
| apply-gates.md | `unverified` | — | 不存在 |
| apply-gates.md | `partially_verified` | — | 不存在 |
| apply-gates.md | `externally_verified` | — | 删分支（Evidence Apply Gate 5；Controlled Automation 5） |
| apply-gates.md | `needs_evidence` | — | 删分支（Claim Gate 2；Relation Gate 4） |
| apply-gates.md | `verification_level` | — | 不存在 |
| apply-gates.md | `source_backed_only` | — | 不存在 |

## confirmed 的保留问题

- 未保留旧值 `confirmed`。
- consensus 语境统一写 `定论`；证据状态语境不使用 `confirmed`。

## warn 处置

- 三处保持 **warn**，不恢复 **block**。
- 恢复条件：库中存在至少 1 个走完整链路的真实 unit，且该 unit 在 block 模式下不被误拦。
- warn 输出必须显式区分「枚举不匹配」与「证据不足」两类原因。

## 校验

- 九个旧值 grep：`NONE`
- `L7` grep：`NONE`
- 五值在 verify / result-handling 的结果字段与正文格式中已出现。
