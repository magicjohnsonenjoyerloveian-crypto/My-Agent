# 图谱共现误关联修复：柯达/斯柯达、图拉/福图拉

日期：2026-12-07
范围：仅 `scripts/build_force_graph.py` 的 `SUBSTRING_TRAPS` 映射 + 力导向图谱三份产物；**不改动任何知识卡**。
前置：法家/书法家修复已完成（见 `batch-FIX-fajia-co.md`），本次在其基础上继续。

## 一、来源

用户「再找一下有没有和法家/书法家一样的问题」后，三轮只读全库扫描
（`pipeline/analyze_substring_traps.py` / `refine_substring_traps.py` / `analyze_substring_final.py`）
在 10047 条共现边中确认两处新的专名错切，详见 `substring-trap-analysis.md`。
用户 16:35 授权「修」。

## 二、两处错切

### 1. 柯达 / 斯柯达
- `trm-0472` label「柯达」(Kodak) 是 `ins-0146`「斯柯达厂」(Škoda) 的后缀子串。
- 证据原文为「斯柯达(Emil Ritter von Škoda)」，与柯达相机毫无关系。
- 删除 2 条纯错切边：`ins-0146 斯柯达厂`、`trm-0416 民族复兴`（同一段斯柯达文本连带误命中）。
- 保留 3 条真实边：`per-0875 乔治·伊士曼`、`ins-0211 伊士曼柯达公司`、`trm-0473 布朗尼相机`。

### 2. 图拉 / 福图拉
- `plc-0089` label「图拉」(俄国 Tula 城) 是「福图拉(Futura)」字体名的后缀子串。
- 删除 5 条纯错切边：`ins-0180 德布茨学校`、`per-0821 威廉·凡·德布茨`、`per-0822 索菲亚·陶柏`、`per-0823 汉斯·阿尔普`、`wrk-0370 艾克曼体范例`。
- 保留 10 条真实边：红磨坊、劳特累克、阿方斯·穆查、露易丝·韦伯、无骨人瓦伦汀、珍妮·阿芙莉、依薇·吉尔伯特、阿里斯蒂德·布里昂、黄铜俄式水壶、红磨坊海报（来自图 8.19「图拉(Tula)泛京工厂」真实图拉文本）。

## 三、修复

`scripts/build_force_graph.py` 的 `SUBSTRING_TRAPS` 增加两条按 unit_id 的精确映射：

```python
SUBSTRING_TRAPS = {
    "trm-0076": ("书法家",),  # 法家（战国诸子）≠ 书法家（书写者）
    "trm-0472": ("斯柯达",),  # 柯达（Kodak）≠ 斯柯达（Škoda）
    "plc-0089": ("福图拉",),  # 图拉（Tula 城）≠ 福图拉（Futura 字体）
}
```

复用 `trapped_at()` + `match_ids()` 的既有机制，不引入新逻辑。与 `STRICT_BOOKS` 一样按 unit_id 精确施加，不按 label 字符串全局收紧。

结果：总边 **10038 → 10031**，共现 **9993 → 9986**，删 7 条、零新增。

## 四、验收

`pipeline/verify_FIX_kodak_tula.py`：**23 OK / 0 FAIL**。

- 节点 3423 张、id 集合与静态属性零变化；
- 删除边恰为预期 7 条、全部 `co` 边、零新增；
- 柯达保留 3 条真实边、图拉保留 10 条真实边；
- 共有边权重零变化；meta 计数与预期一致；
- 8 项 `match_ids` 单测全过（斯柯达/福图拉内部拦截、柯达/图拉真实用法放行、法家既有规则未回退）；
- `graph-data.json` / `.js` / `index.html` 三份产物一致；
- `git status` 确认 `04-knowledge/` 零改动。

## 五、产物与备份

- 修改：`scripts/build_force_graph.py`、`05-outputs/graph/force/{index.html,graph-data.json,graph-data.js}`。
- 新增验收脚本：`pipeline/verify_FIX_kodak_tula.py`。
- 备份：`backup-force-graph-kodak-tula/`（修复前脚本 + 三份图谱产物）。
- 分析：`substring-trap-analysis.md`、`substring-trap-candidates.md` 及三个分析脚本。
- 报告：本文件。

## 六、说明

至此「短名卡 label 嵌在更长专名里」这一类错切已确认并处理 3 张卡（法家、柯达、图拉），
三轮扫描其余候选均判为正常语法附着或真实专名嵌套，未发现新的确认错切。
未修的 B/C/D 类书卡通用名词问题（如「设计史论坛⊃论坛」）属另一范畴，需另行裁决。

commit / push 未执行，等待用户授权。
