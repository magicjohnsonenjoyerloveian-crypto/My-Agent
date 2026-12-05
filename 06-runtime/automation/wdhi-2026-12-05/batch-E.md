# Batch E — 第2章 person 候选写回（2026-12-05）

- 批次号：E-2026-12-05
- 执行者：WorkBuddy（接替；前序批次由 Claude Code 执行）
- 范围：第2章 `full2` 中 5 项 `knowledge_match=novel` 的 person 候选
- 备份：`06-runtime/automation/wdhi-2026-12-05/backup-E-pre-ch2-persons.tar.gz`
- 边界：source_backed_only；未做外部史实核验；未改受保护文件
- 流程：本批严格执行「先 guard 后写回」（修正 Batch D 的流程偏差）

## 裁决

逐条读 `02-sources/full2/full2.md` 原文验证 Q1（超出名字的实质陈述），5/5 通过：

| candidate | unit_id | label | 源行 | 实质陈述 |
|---|---|---|---|---|
| `cand-wdhi-0282` | `per-0012` | 阿希雷姆 | L93 / L97 | 比布鲁斯国王；石棺刻现存最早腓尼基字母铭文 |
| `cand-wdhi-0319` | `per-0013` | 赫特弗瑞丝 | L119 / L121 | 王后、胡夫之母；家具在吉萨出土 |
| `cand-wdhi-0320` | `per-0014` | 胡夫 | L119 | 原文以「基奥普斯（即法老胡夫）」指称，金字塔建造者 |
| `cand-wdhi-0373` | `per-0015` | 莎拉·艾兰 | L178/180/182 | 商朝为考古可证实最早朝代、二里头宫殿、青铜盛酒器 |
| `cand-wdhi-0388` | `per-0016` | 秦始皇 | L216 | 公元前2世纪统一文字（小篆） |

保留来源限定：阿希雷姆石棺年代正文公元前11世纪、图注公元前10世纪两说并存不合并；赫特弗瑞丝生卒不由家具推定；胡夫保留译者注别称线索、不补在位年；莎拉·艾兰仅据所引观点、未读原著，书目「艾伦」作为同一署名线索；秦始皇仅记统一文字。

## 写前门禁（先 guard 后写回）

1. 先建备份 `backup-E-pre-ch2-persons.tar.gz`。
2. 将 5 项 `decision.status` 置为 `approved`，`state` 保持 `pending`，重算 ledger 哈希。
3. 对每项以 `agent_guard.py check --action apply --candidate-id <id> --target <path>` 逐个检查：**5/5 ALLOW**（reasons/warnings 均空），此后才落卡。

## 写回与门禁修正

- 5 张 person 卡：`per-0012` … `per-0016`。引文逐字取自源文，label 均为 quote 逐字子串。
- body template 门禁发现 3 张卡的 `summary` 末尾「依据：行 N」写成多行的「行 93、97」等格式；按规则改为正文含其他行号、末尾只留主行号，未放宽门禁。
- 账本计数、manifest 哈希、summary.md 计数同步：`total 4834 / applied 44 / pending 4712 / blocked 32 / deferred 3 / duplicate_skipped 43`。

## 门禁结果

- `validate_body_template.py`：PASS（81 卡；4 个既有 WARN，0 FAIL）
- `validate_processing_package.py`：PASS（ok=18, warn=0, error=0）
- `build_graph.py`：81 节点、7 边、67 孤立、unresolved 2

## 计数

- total 4834；pending 4712；blocked 32；deferred 3；duplicate_skipped 43；applied 44。
- `manifest.output_hashes` 与 `summary.md` 末尾计数已同步。

## 下一批入口

- 继续先 guard 后写回。
- 第2章 remaining novel units：term 13、place 13、architecture 4、publication 8（避开 blocked 类型与 KM=undetermined）。
- relation 13 与 blocked 32 仍待用户裁决。
