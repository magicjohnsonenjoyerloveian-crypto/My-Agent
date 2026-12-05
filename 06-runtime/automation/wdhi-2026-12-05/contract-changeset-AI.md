# Contract change-set AI — term 类型的 label 逐字约束放开

- 日期：2026-12-05
- 授权：用户 19:34「选a，(a) 放宽 validate_body_template.py 的 `label ⊆ quote` 硬约束——允许 label 用规范化术语，quote 仍逐字。」
- 影响文件：`scripts/validate_body_template.py`、`06-runtime/automation/wdhi-2026-12-05/pipeline/build_decisions.py`、`.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md`
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-AI-contract-pre.tar.gz`

## 一、问题

term 候选的 `label` 由提取层规范化为术语，源文用描述性措辞：

| 候选 label | 源文实际措辞 |
|---|---|
| 木活字 | 把文字刻在木块上 |
| 螺杆式印刷机 | 一种强大的机械，可以将纸张均匀地按压到凸文活字上 |
| 土耳其洛可可风格 | 欧洲的巴洛克和洛可可风格取代了…经典的奥斯曼风格 |

`scripts/validate_body_template.py` 的 `label_issues()` 要求 `label` 必须是 `provenance[].quote` 的逐字子串。实测 AF 批 14/100、AG 批 21/100 因此无法建卡，累计 deferred 87 项；term 待写回 371 项按此比例估约 126 项会永久卡住。

**关键事实**：契约 §2.2 只规定 `label` 必填、字符串、允许重名、不作唯一键，**从未要求 label 逐字出现在 quote 中**。逐字约束是校验脚本的实现，不是契约条文。本次改动使实现与契约对齐，并在契约内显式写出 term 的例外。

## 二、exact change-set

### 2.1 `scripts/validate_body_template.py`

`label_issues()` 签名由

```python
def label_issues(doc: dict, text: str, rel: str) -> tuple[list[str], list[str]]:
```

改为

```python
def label_issues(doc: dict, text: str, rel: str, unit_type: str | None = None) -> tuple[list[str], list[str]]:
```

在 `if any(label in quote for quote in quotes): return failures, warnings` 之后、`numbers = re.findall(...)` 之前插入：

```python
    if unit_type == "term":
        warnings.append(
            f"label {rel}:{line}: not quote substring; term 允许规范化术语（changeset AI）; 专名未校验"
        )
        return failures, warnings
```

调用处（原 `lf_label, lw_label = label_issues(data, text, rel)`）改为

```python
        lf_label, lw_label = label_issues(data, text, rel, type_name)
```

### 2.2 `06-runtime/automation/wdhi-2026-12-05/pipeline/build_decisions.py`

原

```python
        assert grounded, f'{cid}: label {label!r} not verbatim in any selected source line'
```

改为

```python
        if not grounded and ut != 'term':
            raise AssertionError(
                f'{cid}: label {label!r} not verbatim in any selected source line')
```

### 2.3 契约 `knowledge-unit-field-contract.md`

§2.2 label 末尾追加：

> term 类型例外：`label` 允许为规范化术语，不要求逐字出现在 `provenance[].quote` 中（依据 changeset AI，2026-12-05）。其余 12 类仍要求 `label` 为所选 quote 的逐字子串。`quote` 本身必须逐字来自源文，此项不放宽。

§6.11 表格下「注意」段后追加一条：

> **label 与 quote 的关系（AI-1）**：term 的 `label` 是术语的命名，源文常以描述性措辞表达同一概念，因此 term 的 `label` 不要求逐字命中 `quote`；但 `quote` 仍须为源文原句，且 `definition` 叙述的事实必须能在该句中找到对应。校验口径见 `validate_body_template.py` 的 `label_issues()`，非逐字 term 记 warning 而非 failure。

## 三、不放宽的部分

| 项 | 状态 |
|---|---|
| `provenance[].quote` 逐字来自源文 | 不放宽 |
| 其余 12 类的 `label ⊆ quote` | 不放宽 |
| `agent_guard.py` 的 `BLOCKED_KM`（undetermined / potential_conflict 硬拦） | 不放宽 |
| `agent_guard.py` 的「provenance 必须有 quote 或 paraphrase」 | 不放宽 |
| `definition` 必填且非空（T1） | 不放宽 |
| 字段边界（越界字段即 fail） | 不放宽 |
| `definition` / `summary` 末尾「依据：行 N」 | 不放宽 |

## 四、零回归验证

改动后须同时满足：

1. 全量 body gate 的 `label` failure 数归 0（此前已为 0，改动只能更宽，不得引入新 fail）。
2. 全量 body gate 的 `required` / `ref` / `locator` / `summary` / `field-boundary` failure 数不变。
3. `validate_processing_package.py` 仍 PASS。
4. `build_graph.py` 仍正常出图。
5. 新写入的 term 卡若 `label` 非逐字，只出现在 warning 区，不计入 failure。

## 五、已知代价

- `label` grounding 对 term 失去机械可判性：脚本不再能区分「源文里真有这个术语」与「提取层编的术语」。此风险由 `definition` 必须叙述源文事实 + `quote` 逐字 + 抽样人工复核三者兜底。
- 已观测的提取层错误类型（译名错误、拼写错误）在 term 上需靠 `definition` 与 `quote` 的一致性人工识别。
