# 未归类暂存池（Other Pool）契约 v0.1

> 本文件定义 other pool 的定位、记录、阈值与类型涌现判断。
> other pool **不是第 14 类知识元，不是任何类型的子类**，不进入 `04-knowledge/units/`，不建 KU 卡。

---

## 一、定位

- 对象在**完成语义分析**后，仍无法归入 `01-domain/taxonomy-registry.md` 登记的 13 类，才进入 other pool。
- other pool 是**积累池**，不是类型、不是子类、不是结构节点、不是 `candidate_type`。
- 池中对象**不建卡**；只保留完整记录。
- 池中对象**不计入 13 类的类型统计**、健康分数中的类型分布、图谱节点数和 `by_type`。
- 池大小单独统计为 `other_pool_size`，不与类型计数相加。

---

## 二、存储

```text
04-knowledge/other-pool/
  README.md
  other-pool.jsonl        # 仅在出现第一条记录时创建
```

- 不放入 `04-knowledge/units/`。
- 不生成 KU Markdown 卡。
- 原始材料仍按 `02-sources/` 只追加规则保存；池记录只引用，不复制来源全文。
- 长期未决的池记录可归档到 `06-runtime/automation/<work-package>/`，但必须保留完整记录与决策链。

---

## 三、记录字段（v0.1）

每条记录至少包含：

```json
{
  "pool_id": "pool-YYYYMMDD-NNN",
  "created_at": "ISO-8601",
  "updated_at": "ISO-8601",
  "source_ref": {
    "doc_id": "YYYY-creator-keyword",
    "source_file": "02-sources/...",
    "source_span": "lines / page / section"
  },
  "source_independence_group": "same-ecosystem-group",
  "semantic_summary": "该对象是什么、为何值得记录",
  "raw_excerpt": "必要原文片段；没有则留空",
  "proposed_kind": "Agent 的临时归类标签；不是 type",
  "classification_attempts": [
    {"type": "person", "reason": "为何不适用"},
    {"type": "institution", "reason": "为何不适用"}
  ],
  "why_no_existing_type": "为什么 13 类都无法表达",
  "related_terms": [],
  "evidence_refs": [],
  "status": "pooled",
  "threshold": {
    "same_kind_count": 1,
    "independent_source_count": 1,
    "reached": false,
    "basis": "计数说明"
  },
  "decision": {
    "outcome": null,
    "reason": null,
    "decided_by": null,
    "decided_at": null
  },
  "review_after": "触发复核的条件或日期",
  "notes": ""
}
```

### 字段说明

- `pool_id`：`pool-YYYYMMDD-NNN`，稳定标识。
- `status`：`pooled | threshold_reached | under_review | decided_new_type | decided_new_subtype | decided_merge | decided_keep | migrated`。
- `proposed_kind`：**临时标签，不是 type**，不进入 taxonomy，不用于统计类型。
- `classification_attempts`：必须记录对现有 13 类的尝试与失败理由，至少说明最接近的类型为何不适用。
- `source_independence_group`：用于独立来源计数；同一平台不同接口不自动算独立。
- `threshold`：计数与是否触发；由脚本计算，Agent 确认同类性。
- `decision`：类型涌现判断的结果、理由、决定者与时间。

> 字段细化属于第②步；本契约先保证池可记录、可计数、可裁决。

---

## 四、进入池的门槛

1. Agent 已完成语义阅读；不得把"未读 / 没时间分"的对象丢进池。
2. 已逐一尝试现有 13 类，并记录失败理由。
3. 不得为了凑类型强行选一个不合适的 `type`。
4. 不得把 claim、evidence、structure node 或 cluster 放入池；它们有各自层级。
5. 池记录不是 KU，不得被 query / compose 当作已成立知识引用。

---

## 五、阈值与触发

- 阈值：**≥5 个同类项**，或 **≥3 个独立来源支持同一同类项**。
- "同类项"由 Agent 语义确认；脚本可按 `proposed_kind` 聚合，但不得自动裁决同类。
- "独立来源"按 `source_independence_group` 去重；同一平台的百科与结构化接口不自动算独立。
- 达到阈值只触发**类型涌现判断**，不自动新增类型。
- 计数脚本（Step 3 落地）只输出 `threshold_reached` 信号，不写 taxonomy、不建卡。

---

## 六、类型涌现判断

达到阈值后，建立类型涌现判断工作包，Agent 按以下顺序裁决：

1. **新增类型**：现有 13 类都无法表达，且满足 `taxonomy-registry.md` 的类型候选条件。
2. **新增子类**：现有类型能表达大类，但需要 `sub_type` 区分。
3. **并入现有类型**：现有类型已足够，只是此前分类不当。
4. **继续留池**：证据不足、同类性不成立、或边界仍不清；必须写明理由与下次复核条件。

判断结果写入 `decision` 字段，并同步：

- **新增类型 / 子类**：按 `taxonomy-registry.md` 第五节变更流程，更新类型清单、目录、脚本与测试。
- **并入现有类型**：把池记录转为 candidate，走正常 ingest / reconcile 写回，不自动建卡。
- **继续留池**：保留记录，更新 `review_after` 或触发条件。

---

## 七、迁移与统计

- 池记录迁出后，保留原记录与迁移目标，不删除历史。
- 类型统计、健康分数、图谱和 `by_type` **永远排除 other pool**。
- `other_pool_size` 单独报告；不得与 13 类计数混写。
- 不得因为池中有记录就声称"出现新类型"；只有 `decision.outcome` 才能宣布。

---

## 八、禁止

- 不把 other pool 建成第 14 类，或写成 `type: other`。
- 不把池记录当 KU、claim、evidence 或 structure node。
- 不为池记录自动建卡、自动晋升或自动计入统计。
- 不把"暂未归类"当作"已分析但无法归类"的替代。
- 不以脚本计数替代 Agent 的同类性与类型判断。
