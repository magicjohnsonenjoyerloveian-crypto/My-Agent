# Contract change-set AJ — 「源文无专名」与「源文未载」两类显式标记

- 日期：2026-12-05
- 授权：用户 21:11 三条裁决
  1. 「允许『用编者概括名 + 注明源文无专名』建卡」
  2. 「按你推荐的来」（architecture / polity / procedure 的必填口径）
  3. 「按你推荐的来」（relation / claim / evidence 的处理次序）
- 本 changeset 只实现第 1 条与第 2 条中**可机械校验**的部分；第 3 条不动库（见第五节）。
- 影响文件：`scripts/validate_body_template.py`、`06-runtime/.../pipeline/build_decisions.py`、`06-runtime/.../pipeline/apply_decisions.py`、`06-runtime/.../pipeline/adj_entity_data.py`、`.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md`、`body-template.md`
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-AJ-contract-pre.tar.gz`

## 一、问题

### 1.1 第 1 条：deferred 110 项里有一批「源文无专名」

institution / place / event 等队列中，源文只用通称指称对象（「开设了一家印刷社」「一个重要的工业博物馆于1879年在那不勒斯成立」「哈伯德在东奥罗拉建立起手工艺者和学徒的工作社群」），全库无该机构的专名。原口径判 deferred。用户现裁决：**可以用编者概括名建卡，但必须注明源文无专名**。

技术障碍：`validate_body_template.py` 的 `label_issues()` 要求 `label` 是 `provenance[].quote` 的逐字子串（term 除外，见 changeset AI）。编者概括名天然不逐字。

### 1.2 第 2 条：architecture 76 / polity 47 / procedure 5 的必填枚举

| 类型 | 必填字段 | 现有取值 | 源文能否给出 |
|---|---|---|---|
| architecture | `function_primary` | 居住/祭祀/行政/仓储/防御/生产/交通 | 19—20 世纪博览会建筑、工厂、印刷所，多不属于这七类 |
| architecture | `condition` | 存/残/毁/已改建/仅存基址 | 源文不载现存状态 |
| architecture | `construction_phases[].change_kind` | 始建/扩建/重修/改建/废毁 | 有年份但未言明是始建还是重修时无法判定 |
| polity | `legitimation` | 世袭/受命/推举/征服/契约/混合 | 源文不载权力正当性来源 |

`site_ref` / `authority_bearer_refs` 已有 `unresolved:` 通道（R1 / P1），`ref_issues()` 除 `work_ref`（G1）外均放行 `unresolved:`，故 ref 类字段不需要改代码。procedure 的 `procedure_kind` 已含 `其他`（C2 可满足），**不新增值**。

## 二、exact change-set

### 2.1 `scripts/validate_body_template.py`

**(a)** `PROVENANCE_KEYS` 增加 `label_basis`：

```python
PROVENANCE_KEYS = {"citation", "locator", "quote", "paraphrase", "evidence_ref", "label_basis"}
```

**(b)** `label_issues()` 在 term 例外之前插入编者概括分支：

```python
    basis = [
        item.get("label_basis")
        for item in (doc.get("provenance") or [])
        if isinstance(item, dict)
    ]
    if any(isinstance(b, str) and b.strip() == "编者概括" for b in basis):
        body = " ".join(
            str(doc.get(k) or "") for k in ("summary", "definition")
        )
        if "源文未给专名" not in body:
            failures.append(
                f"label {rel}:{line}: label_basis=编者概括 但正文未注明「源文未给专名」"
            )
        else:
            warnings.append(
                f"label {rel}:{line}: 编者概括名（源文无专名，changeset AJ）; 专名未校验"
            )
        return failures, warnings
```

### 2.2 `06-runtime/.../pipeline/build_decisions.py`

原

```python
        if not grounded and ut != 'term':
            raise AssertionError(
                f'{cid}: label {label!r} not verbatim in any selected source line')
```

改为

```python
        basis = a.get('label_basis')
        if not grounded and ut != 'term' and basis != '编者概括':
            raise AssertionError(
                f'{cid}: label {label!r} not verbatim in any selected source line')
```

并在构造 `prov` 时按 `basis` 写入标记：

```python
            prov.append({'line': n, 'quote': text, **({'label_basis': basis} if basis else {})})
```

### 2.3 `06-runtime/.../pipeline/apply_decisions.py`

原

```python
            if not grounded and d['unit_type'] != 'term':
                raise AssertionError(f'{cid}: label not grounded in any quote')
```

改为

```python
            basis = any(
                (p.get('label_basis') == '编者概括') for p in d['provenance'])
            if not grounded and d['unit_type'] != 'term' and not basis:
                raise AssertionError(f'{cid}: label not grounded in any quote')
```

### 2.4 `06-runtime/.../pipeline/adj_entity_data.py`

新增可选参数 `--label-basis`，写入每条记录的 `label_basis`：

```python
    ap.add_argument('--label-basis', default=None,
                    help='编者概括：label 为编者概括名，源文无专名（changeset AJ）')
...
    if a.label_basis:
        rec['label_basis'] = a.label_basis
```

同时 `--label-basis 编者概括` 时不要求 `label in text`，但仍要求「行号存在」且 quote 逐字；summary 末尾自动追加「源文未给专名」。

### 2.5 契约 `knowledge-unit-field-contract.md`

**(a)** §2.2 末尾追加：

> 源文无专名例外：当源文只以通称指称该对象、全库无其专名时，`label` 允许取编者概括名，但必须在 `provenance[]` 中标注 `label_basis: 编者概括`，且 `summary`／`definition` 正文须写明「源文未给专名」（依据 changeset AJ，2026-12-05）。未标注或未注明者仍按非逐字失败处理。`quote` 本身必须逐字来自源文，此项不放宽。

**(b)** §2.4 provenance「每项五键」改为「每项五键 + 可选第六键」：

> 每项五键：`citation` / `locator` / `quote` / `paraphrase` / `evidence_ref`；另有可选 `label_basis`（仅取 `编者概括`，见 §2.2）。

**(c)** §6.3 `legitimation` 枚举追加 `未载`：

> `世袭 / 受命 / 推举 / 征服 / 契约 / 混合 / 未载`
> 「未载」仅用于源文确无可判定线索的 polity；填「未载」时 `summary` 须说明源文未言及权力正当性，不得据此推定。

**(d)** §6.4 `function_primary`、`condition`、`construction_phases[].change_kind` 各追加 `未载`：

> `function_primary`：`居住 / 祭祀 / 行政 / 仓储 / 防御 / 生产 / 交通 / 未载`
> `condition`：`存 / 残 / 毁 / 已改建 / 仅存基址 / 未载`
> `change_kind`：`始建 / 扩建 / 重修 / 改建 / 废毁 / 未载`
> 三者填「未载」时 `summary` 须说明源文未给出相应信息；不得以「未载」代替判断（源文有线索就必须判）。

**(e)** §6.12 不改（`其他` 已足）。

### 2.6 `body-template.md`

provenance 模板块加注释行：

```yaml
  # label_basis: "编者概括"   # 仅当源文无专名、label 取编者概括名时填（changeset AJ）
```

## 三、不放宽的部分

| 项 | 状态 |
|---|---|
| `provenance[].quote` 逐字来自源文 | 不放宽 |
| 无 `label_basis` 标记的 12 类 `label ⊆ quote` | 不放宽 |
| 标了 `label_basis` 但正文未写「源文未给专名」 | 仍 FAIL |
| term 之外用 `label_basis` 规避逐字（不写正文说明） | FAIL |
| `work_ref` 的 `unresolved:`（G1） | 不放宽 |
| enum 取值表以外的值 | 仍 FAIL（字段清单镜像校验不变） |
| 其余必填 / 字段边界 / 依据行号 | 不放宽 |

## 四、零回归验证

1. 改动前后全量 body gate：`label` failure 数不变（现为 0）；`required` / `ref` / `locator` / `summary` / `field-boundary` failure 数不变。
2. `validate_processing_package.py` 仍 PASS。
3. `build_graph.py` 仍正常出图。
4. 新增机制单独试跑 1 张卡：不标 `label_basis` 时报 FAIL；标注且正文含「源文未给专名」时仅 warning。

## 五、第 3 条（relation / claim / evidence）不在本次改动内

- `claim` 391 / `evidence` 428 不是 unit 卡层对象，`04-knowledge/` 无对应目录与 writer，`relation` 13 亦无 relation-index 与写入入口。三者落库都需要新建 schema + writer，属独立一轮。
- 本轮只定次序：**先把 unit 队列 973 项清完，再单独开一轮 relation/claim/evidence 契约提案给您审**，不在本轮静默建新表。
