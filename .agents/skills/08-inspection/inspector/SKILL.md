---
name: inspector
kind: leaf
triggers:
  - inspector
  - 当前健康状态
description: >
  系统健康检查技能。以 audit_repo.py 和 current-health.json 为事实入口，
  区分结构门禁、证据链完整性、知识成熟度、研究债务与候选机会。
---

# inspector v5.0

## 目的

Inspector 报告仓库当前状态与下一可执行边界，不重写规则，也不把机械分数当作语义验收。

## 输入

- `scripts/audit_repo.py`：只读实时审计（Step 3 落地）。
- `06-runtime/state/current-health.json`：生成快照。
- `06-runtime/governance/governance-backlog.md`：分类派生待办。
- `06-runtime/state/discovery-manifest.json`：活跃候选基线。

## 必须区分

1. `structural_health`：结构契约与工作流门禁分数。
2. `knowledge_structure_quality`：schema / 状态完整性分数。
3. `evidence_quality`：证据链完整性分数。
4. `knowledge_maturity`：不评分。直接报告 source-count、confidence、consensus、evidence-status、isolation 和 candidate 分布。
5. 研究债务不是系统缺陷；候选机会不是已接受知识。

> 各分数的分值权重是**当前配置**，由 Step 3 的审计脚本与配置决定，可随领域调整；不得把满分结构健康推导为发布就绪或语义成熟。

## 执行

```powershell
python scripts/audit_repo.py --summary
```

仅在任务授权刷新生成状态时运行 `python scripts/write_current_health.py`。刷新后读取 `governance-backlog.md`，并保持以下分区独立：

- 系统缺陷 P0 / P1 / P2；
- 研究债务；
- 候选机会；
- 已完成的机械信号。

## 报告格式

```markdown
# 健康检查 - YYYY-MM-DD

## 阻断性系统缺陷
- ...

## 研究债务
- ...

## 候选机会
- ...

## 指标
- Structural health: N / 配置上限
- Knowledge structure integrity: N / 配置上限
- Evidence-chain integrity: N / 配置上限
- Single-source units: N
- Tentative units: N
- Isolated units: N
- Candidates needing evidence: N
```

不得从满分结构健康推导发布就绪或语义成熟。
