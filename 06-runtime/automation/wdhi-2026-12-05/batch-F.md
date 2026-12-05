# Batch F — 第2章 place 候选写回（2026-12-05）

- 批次号：F-2026-12-05
- 执行者：WorkBuddy（接替；前序批次由 Claude Code 执行）
- 范围：第2章 `full2` 中 6 项 `knowledge_match=novel` 的 place 候选
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-F-pre-ch2-places.tar.gz`
- 边界：source_backed_only；未做外部史实核验；未改受保护文件
- 流程：严格执行「先 guard 后写回」

## 裁决

逐条读 `02-sources/full2/full2.md` 原文验证 Q1（超出名字的实质陈述），6/6 通过：

| candidate | unit_id | label | place_kind | 源行 | 实质陈述 |
|---|---|---|---|---|---|
| `cand-wdhi-0268` | `plc-0005` | 美索不达米亚 | 区域 | L13 | 两河附近、今叙利亚/土耳其/伊拉克部分地区 |
| `cand-wdhi-0275` | `plc-0006` | 新月沃地 | 区域 | L76 | 含美索不达米亚的区域，腓尼基人定居西部 |
| `cand-wdhi-0277` | `plc-0007` | 比布鲁斯 | 城 | L76 / L97 | 腓尼基主要城市；阿希雷姆石棺铭文所在地 |
| `cand-wdhi-0335` | `plc-0008` | 哈拉帕 | 城 | L152 | 印度河下游发达城市之一 |
| `cand-wdhi-0367` | `plc-0009` | 半坡 | 村 | L174 | 西安东部仰韶村落，专门制陶区与陶器符号 |
| `cand-wdhi-0379` | `plc-0010` | 二里头文化遗址 | 城 | L180 / L182 | 中央宫殿、车辙、早期漆器、青铜工坊 |

保留来源限定：区域概念不等同政体（美索不达米亚、新月沃地）；城市与考古文化不等同（哈拉帕）；半坡符号的早期汉字说标注为受质疑、并存图腾/工匠标志/纯装饰等解释；比布鲁斯城市与王国对象未拆出政体。

## label 修订

候选 `cand-wdhi-0379` 的 label 为「二里头遗址」，但源文无此逐字形式（仅有「二里头文化遗址」1 处）。按 batch D/E 的 label grounding 规则，卡片 label 采用源文逐字形式「二里头文化遗址」，未放宽门禁。

## 写前门禁（先 guard 后写回）

1. 备份 `backup-F-pre-ch2-places.tar.gz`。
2. 6 项 `decision.status=approved`，`state` 保持 `pending`，重算 ledger 哈希。
3. guard 逐项 `check --action apply --candidate-id <id> --target <path>`：**6/6 ALLOW**（reasons/warnings 均空），此后落卡。

## 门禁结果

- `validate_body_template.py`：PASS（87 卡；4 个既有 WARN，0 FAIL）
- `validate_processing_package.py`：PASS（ok=18, warn=0, error=0）
- `build_graph.py`：87 节点、7 边、73 孤立、unresolved 2
- 写前 guard：6/6 ALLOW

## 执行瑕疵（如实记录）

写回脚本首次运行时第 6 张卡缺 `place_kind` 字段触发 KeyError，前 5 张已落盘、账本未更新。补齐字段并将脚本改为幂等（已存在卡片跳过）后重跑，第 6 张补写、账本/计数/哈希一次性更新成功。最终内容经三道门禁验证无误。

## 计数

- total 4834；pending 4706；blocked 32；deferred 3；duplicate_skipped 43；applied 50。
- `manifest.output_hashes` 与 `summary.md` 末尾计数已同步。

## 下一批入口

- 继续先 guard 后写回。
- 第2章 remaining novel units：term 19、person 10、publication 8、architecture 4（避开 blocked 类型与 KM=undetermined）。
- relation 13 与 blocked 32 仍待用户裁决。
