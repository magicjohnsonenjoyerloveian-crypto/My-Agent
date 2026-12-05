# Batch H — 半自动流水线试点（2026-12-05）

- 批次号：H-2026-12-05
- 执行者：WorkBuddy
- 范围：队列首批 12 项 pending（主编序/作者序/译后记来源）
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-H-pre-pilot.tar.gz`
- 机制：**新流水线试点**——Agent 逐条语义裁决 + 脚本做机械活（prepare_batch.py → 裁决 JSONL → apply_decisions.py）
- 边界：source_backed_only；未做外部核验；未改受保护文件；先 guard 后写回

## 机制说明

- `pipeline/prepare_batch.py`：只读，按队列顺序取 N 项，自动定位源文逐字引文行，产出 worksheet 供 Agent 裁决。
- Agent 逐条裁决：Q1、label grounding、definition/summary 措辞、来源限定，写入 `decisions-H.jsonl`。
- `pipeline/apply_decisions.py`：机械执行——校验引文逐字/label grounded → 置 approved+pending → 重算哈希 → guard 逐项 ALLOW → 幂等落卡 → 同步账本/计数/哈希 → 跑三道门禁。
- 系统红线遵守：脚本不创建 KU 裁决语义，只执行 Agent 已裁决的决策；新 KU 由 Agent 逐条判断后写入。

## 裁决结果（12 项）

**7 项 applied**：

| candidate | unit_id | 类型 | label | 源行 |
|---|---|---|---|---|
| `cand-wdhi-0001` | `per-0017` | person | 维克多·马格林 | L31 |
| `cand-wdhi-0004` | `per-0018` | person | 李砚祖 | L33 |
| `cand-wdhi-0009` | `per-0019` | person | 柳冠中 | L5 |
| `cand-wdhi-0010` | `per-0020` | person | 王明旨 | L5 |
| `cand-wdhi-0005` | `ins-0001` | institution | 中国艺术研究院 | L3 |
| `cand-wdhi-0007` | `ins-0002` | institution | 中央工艺美术学院 | L3/L5 |
| `cand-wdhi-0008` | `ins-0003` | institution | 中国工业设计协会 | L5 |

**5 项未能落卡（新暴露的契约障碍）**：

- 4 项 publication（`cand-wdhi-0002/0003/0006/0011`）：必填 `work_ref` 指向 `wrk-`，但库内无任何 work 卡，无法合法引用；且 label 在源文无逐字形式。标记 `blocked`。
- 1 项 publication（`cand-wdhi-0012`，KM=undetermined）：题名独立出版身份待核 + work_ref 缺失。标记 `deferred`。

保留来源限定：维克多·马格林去世消息来自主编序、不外部核验；柳冠中/王明旨的教育与进修照录、生年未载不补；中国工业设计协会旧称作为同一机构线索不另造机构；日期未外核。

## 门禁结果

- 写前 guard：7/7 ALLOW
- `validate_body_template.py`：PASS（98 卡，0 FAIL）
- `validate_processing_package.py`：PASS（ok=18, warn=0, error=0）
- `build_graph.py`：98 节点、7 边、84 孤立

## 执行瑕疵（如实记录）

流水线脚本在本次调试中经历多次失败与修复：ROOT 层级、目标目录不存在、缺 `import re`、summary 计数正则不匹配、guard 前包状态不一致、幂等重跑断言过严。已从备份恢复 processing 包到写前状态后重构脚本（抽出 `sync_counts()` 统一同步计数与哈希，guard 前后各调一次），最终一次跑通。所有中间失败均未产生错误卡片（卡片内容在落盘前已逐字校验）。

## 计数

- total 4834；pending 4690；blocked 36；deferred 4；duplicate_skipped 43；applied 61。
- `manifest.output_hashes` 与 `summary.md` 末尾计数已同步。

## 规模化评估（关键）

- 流水线机械部分已可复用，单批准备+裁决+落卡+门禁约 5–7 次工具调用（原手搓约 20 次/项）。
- 但**瓶颈转移到 Agent 逐条裁决**：12 项中 5 项因 publication 契约障碍无法落卡。按此比例，3456 项 novel unit 中约 965 项 publication、76 architecture、47 polity 等类型存在同类必填障碍——这已不是速度问题，是契约结构问题。
- 下一步应先处理 publication 的 work_ref 障碍（与既有 blocked 32 同类），否则流水线跑到这些类型会大面积 blocked。
