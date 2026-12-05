# Batch AH — term 第三批（变更 changeset AI 后首跑）

- 日期：2026-12-05
- 输入：`worksheet-AH.jsonl`（100 项 term / km=novel）
- 裁决：`adj-AH.jsonl` → `decisions-AH.jsonl`
- 备份：`backup-AH-pre.tar.gz`（账本/清单/汇总/terms）、`backup-AI-contract-pre.tar.gz`（门禁脚本/契约）

## 结果

| 指标 | 值 |
| --- | --- |
| 写回 | **100 / 100**（deferred 0、blocked 0） |
| 分配 ID | `trm-0227 … trm-0326` |
| guard | 100/100 ALLOW |
| body gate | FAIL lines = 0 |
| processing gate | RESULT: PASS (ok=18, warn=0, error=0) |
| graph | 卡 1693 张、边 7 条、孤立 1679 |
| 账本 | total 4834 / applied **1656** / pending **3012** / blocked 36 / deferred 87 / dup 43 |

本批 **deferred 归零**——是 changeset AI 生效后的直接效果。此前 AF 批 14 项、AG 批 21 项因 `label ⊆ quote` 而被 deferred 的同类项，本批全部入库。

## 契约变更（changeset AI）

用户 19:34 授权：「放宽 `validate_body_template.py` 的 `label ⊆ quote` 硬约束——允许 label 用规范化术语，quote 仍逐字。」

改动三处：

1. `scripts/validate_body_template.py`：`label_issues()` 增加 `unit_type` 参数；`unit_type == "term"` 时 label 非逐字记 **warning** 而非 failure；调用处传 `type_name`。
2. `pipeline/build_decisions.py`：`assert grounded` 改为仅对非 term 生效。
3. `pipeline/apply_decisions.py`：同口径放开，并对非逐字 term label 发 `UserWarning`。

契约文档同步：`knowledge-unit-field-contract.md` §2.2 增 term 例外，§6.11 增「label 与 quote 的关系（AI-1）」段。

**核校发现**：契约 §2.2 原本只规定 label 必填、字符串、允许重名、不作唯一键，**从未要求 label 逐字**。逐字约束一直是校验脚本的实现，不是契约条文。本次改动使实现回到契约，并在契约内显式写出 term 例外，而非「放宽契约」。

不放宽的部分：`quote` 仍须逐字来自源文；其余 12 类 `label ⊆ quote` 不变；`BLOCKED_KM` 硬拦不变；`definition` 必填不变；字段边界不变。

零回归验证：改动前后 body gate 全项 PASS，failure 数为 0；processing PASS；graph 正常。

## 裁决口径变化

label 改回候选的规范术语名（去英文括注），不再强行改成源文片段。行号用 anchor 词在源文定位，由 `adj_ah_data.py` 机械校验：anchor 必须命中源文行、definition ≤300 字。

典型 label：`murassa宝石镶饰`、`苏雷曼尼亚火盆`、`Riq'a Diwani`、`Jeli Diwani`、`Urpu陶罐`、`Paccha灌洒器`、`Icipalli高背椅`、`Quipu结绳记录工具`、`整木掏空独木舟`、`殖民地改良斧`、`斯托克顿—达灵顿铁路`、`康尼格蒸汽滚筒印刷机`。

## 本批 UNC（保留标记，未外校）

- **cand-wdhi-1260 迪瓦尼书体**：同段「迪瓦尼」既指书体又指内阁，卡限书体义。
- **cand-wdhi-1353 Paccha灌洒器**：源文该处拼作 `Paccba`，同段另见 `Paccha`，两种拼写并存。
- **cand-wdhi-1603 工业革命**：章题 1750—1830 与正文 1860 起点不同，均作叙述分期，不固定为全球统一起讫。
- **cand-wdhi-1643 大西方号**：正文 1837 年与图注 1838 年可能指不同阶段。
- **cand-wdhi-1632/1633 铁路**：`term_kind` 六值中无「交通线路」专值，落「其他」；「世界第一条」须限定运营、动力与公共性条件，未裁定。
- **cand-wdhi-1749 埃及体**：图 8.11 的「古埃及语」为字体名译法疑点，不建语言实体。
- **cand-wdhi-1525 乐烧器**：原文「高温、红黑陶土、含铅光泽」可能混写不同工艺，整段照录不作制作流程定义。
- **cand-wdhi-1794 康尼格蒸汽滚筒印刷机**：上墨滚筒与压印滚筒在原文中可能混写。

## 队列余量

term 剩余 novel **271** 项；全库 novel 待写回 **1767** 项（publication 673 / institution 346 / term 271 / work 186 / place 93 / architecture 71 / event 59 / polity 41 / archive 14 / family 9 / procedure 4）。

architecture 71 / polity 41 / procedure 4 按用户「第3步先不要做」暂缓；undetermined 404 项仍待口径。

全程未 commit、未 push。
