# Dimension Registry — 分析维度注册规则 v0.1

Dimension 是五级主干的 Level 2，是 Domain 内部稳定的分析轴。它把一个总问题域切成可比较、可检索的切面。

## 一、层级关系

```text
Domain -> Dimension -> Theme -> Topic -> KU
```

- 一个 Dimension 必须归属于一个 Domain。
- 一个 Dimension 应能稳定组织多个 Theme。
- 跨 Dimension 的归属用 `secondary_dimensions` 表达，不复制 KU。

## 二、Dimension Candidate 条件

只有同时满足以下条件，才可提出新 Dimension：

1. 现有 Dimension 无法在不混淆语义的情况下容纳该组问题；
2. 能稳定组织至少 2 个 Theme，且每个 Theme 已有 Topic 与 KU / claim / evidence 支撑；
3. 与其他 Dimension 的边界可用反例测试说明；
4. 有多个独立来源持续支持；
5. 已说明与现有 Dimension 的重叠、迁移和查询价值。

数量阈值、Cluster 密度或共享标签只能召回候选，不能自动创建 Dimension。

## 三、生命周期

```text
candidate -> needs_evidence -> ready_for_review -> approved
         -> pilot -> active | merged | split | deprecated
```

审批与结构迁移由 `evolve-hierarchy` 执行。历史 Dimension 标识必须保留映射，KU 不因 Dimension 调整而复制。

## 四、当前 Dimension

| code | 名称 | 所属 Domain | 状态 |
|---|---|---|---|
| — | — | — | 尚未定义 |

> 当前是**通用骨架**，没有 materialize 任何 Dimension。
> Step 4 确定具体领域后，在这里登记第一个 Domain 的 Dimension。
> 不要因为空表就臆造分类；Dimension 必须由用户确认。
