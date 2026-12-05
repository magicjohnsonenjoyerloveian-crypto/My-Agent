# Batch I — work_ref 入口 / publication 类型打通 + 书目条目重裁决试点

日期：2026-12-05
授权：用户「走第 1 条，先授权处理 work_ref 入口和 publication 类型」+「请继续完成未完成的任务」
前置批次：H（半自动流水线试点，applied 61 / pending 4690）

## 一、诊断：堵点是类型错配，不是 work_ref 该放宽

`candidate-ledger.jsonl` 中 960 项 `pending` + `unit_type=publication` 的候选，
实为**书目 / 文献条目**（书名、篇名、期刊名）：如「现代设计史（大卫·瑞兹曼）」
「设计问题（期刊）」「Technics and Civilization」「A Global History of Architecture」。

契约 §6.8 的 FRBR 边界：`work` = 著作本身，`publication` = 具体版本 / 刊本；
判据「会不会有两个内容相同但版本不同的东西」。因此这批候选的正确类型是 `work`。
系统已有先例：`wrk-0001`《死亡之书》、`wrk-0006`《考工记》均为书目条目按 work 建卡。

§6.10 K1（`work_ref` 必须解析至 `wrk-`、不得 `unresolved:`）、G1（`work_ref` 解析失败一律 FAIL）
与「建卡前提：缺 `wrk-` 则不建卡、候选保持 pending」是维护 FRBR 边界与状态诚实的硬约束，
**本次不放宽、不删除、不改写其结论**。放宽会让「版本必有著作归属」失效。

数据分层（960 项）：
- `knowledge_match.status`：novel 847 / undetermined 111 / potential_duplicate 2
- label 在源文逐字：严格 149 / 去括号后 552 / 无逐字 259（可 grounded 73%）
- `works/` 已有 2 张卡；`publications/` 目录尚不存在

## 二、契约层改动（exact change-set，见 `contract-changeset-I.md`）

依据：契约 §十二.5「正式修订先形成 exact change-set，再跑最近邻门禁」；
`01-domain/field-audit-v0.1.md` #29 已把 `publication.medium` 加「其他」列为 P1 建议
（理由「版本形态开放（铅印、油印、稿本等）」），且该文件规定「所有改动均需单独裁决后才可落」——
本次用户授权即该裁决。

| # | 文件 | 改动 |
|---|---|---|
| 1a | 契约 §6.10 `medium` 行 | 枚举加 `其他` |
| 1b | 契约 §6.10 K2 行 | 补 `其他` 的使用边界（须在 `abstract` 写明依据，不得作缺省值） |
| 1c | 契约 §6.10 建卡前提后 | 新增「work_ref 入口与书目条目的类型裁决」说明段（5 条） |
| 2a | `body-template.md` `### publication` 的 `medium` 注释 | 同步加 `|其他` |

**显式不改**：`types.yaml`、`validate_body_template.py`（`TYPE_REQUIRED` 不变）、
`required-field-priority.md`、`step3-field-usage-list.md`、`field-audit-v0.1.md`、任何已有卡。
K1 / G1 / §6.14 单向边清单 / §九叙述字段白名单均不动。

新增条款要点：书目条目按 §6.8 裁决为 `work`（不含 `work_ref` / `medium`）；
确为具体版本者须先有 `wrk-` 卡再建 `pub-` 卡；类型裁决由 Agent 依 `apply-gates.md` §一.6 完成，
守卫 `effective_type = unit_type or payload_type` 允许以 `--unit-type` 显式声明。

**零回归验证**（改前 / 改后同为）：body-template 全 PASS（98 卡 / 0 FAIL）、
processing `RESULT: PASS (ok=18, warn=0, error=0)`。
因为改动仅为枚举值文本与说明文字，未新增/删除字段表格行，V1 / 2.3 / requiredness mirror 不受影响。

## 三、流水线改造

- `pipeline/apply_decisions.py`：guard 调用对 `candidate_type=unit` 的项追加 `--unit-type <裁决类型>`，
  使重分类候选按 `works/` 目录校验（守卫 `check_target` 要求 target dir 匹配 type dir）。
- 新增 `pipeline/build_decisions.py`：读 Agent 裁决表 + worksheet，机械完成
  ID 分配、源文逐字引文提取、label grounding 断言、summary 依据后缀断言。
  **语义裁决（label 选词、类型重裁决、summary 措辞、applied/deferred/blocked）仍由 Agent 逐条给**，
  符合 `automation-risk-policy.md`「runner 不得创建 KU / 决定语义」与 `apply-gates.md` §一.6。

## 四、Batch I 试点结果

取队列前 14 项 `publication` + `novel`（低风险）做语义裁决，全部按 §6.8 重裁决为 `work`，
label 一律改为源文逐字形式（去括号补充，如「现代设计史（大卫·瑞兹曼）」→「现代设计史」），
`work_kind` 归「其他」（现代设计史著作 / 期刊 / 文章不在既有枚举内）。

| 候选 | 卡片 | 标签 | 主源行 |
|---|---|---|---|
| cand-wdhi-0028 | wrk-0007 | 现代设计的先驱者——从威廉·莫里斯到格罗皮乌斯 | L9 |
| cand-wdhi-0031 | wrk-0008 | 现代设计史 | L11 / L9 |
| cand-wdhi-0032 | wrk-0009 | 世界现代设计史 | L9 |
| cand-wdhi-0033 | wrk-0010 | 世界设计史 | L9 |
| cand-wdhi-0034 | wrk-0011 | 世界现代平面设计史 | L9 |
| cand-wdhi-0035 | wrk-0012 | 世界时装史 | L9 |
| cand-wdhi-0038 | wrk-0013 | 工业设计史 | L9 |
| cand-wdhi-0067 | wrk-0014 | 设计问题 | L17 / L5 |
| cand-wdhi-0069 | wrk-0015 | 技术与文明 | L7 |
| cand-wdhi-0071 | wrk-0016 | 迄今为止的电影 | L9 |
| cand-wdhi-0073 | wrk-0017 | 当代艺术：世界潮流 | L9 |
| cand-wdhi-0077 | wrk-0018 | 全球建筑史 | L9 |
| cand-wdhi-0079 | wrk-0019 | 科技与世界文明 | L9 |
| cand-wdhi-0081 | wrk-0020 | 设计史状态 | L17 |

- 写前 dry-check：14/14 引文逐字、label grounded、ID 无冲突、依据后缀正确
- **guard 14/14 ALLOW**（`--unit-type work` 生效，未绕过任何门禁）
- 三道门禁：body `FAIL lines = 0`（112 卡）、processing `RESULT: PASS (ok=18, warn=0, error=0)`、graph 112 节点
- 计数：applied 61 → **75**，pending 4690 → **4676**，blocked 36、deferred 4、duplicate_skipped 43、total 4834
- manifest / ledger / summary.md 三处计数一致
- 叙述保留来源限定（「序文称」「原文记」「序文评价」「书目年代仅据转引」），不写定论，不外部核验

## 五、通道打通后的剩余量

- publication 剩余 **946 项**（960 − 14）：其中 111 项 `undetermined` 需先做去重/语义裁决
  （守卫 `BLOCKED_KM` 拦 undetermined）；259 项 label 无逐字形式，须逐条改 label 为源文写法。
- 其余 pending 仍含 architecture 76 / polity 47 / civilization 等必填字段无目标的类型，
  属此前挂起的 blocked 32 同类，需另行裁决。
- 本批未处理 claim 391 / evidence 428 / relation 13。

## 六、文件清单

改动：契约 §6.10、`body-template.md` §publication、`pipeline/apply_decisions.py`、
ledger / manifest / summary.md、README。
新增：`contract-changeset-I.md`、`pipeline/build_decisions.py`、
`worksheet-I.jsonl`、`adj-I.jsonl`、`decisions-I.jsonl`、
`backup-I-pre-contract-change.tar.gz`、`backup-I-pre-pilot.tar.gz`、
14 张 work 卡 `wrk-0007`…`wrk-0020`、本文件。
全程未 commit。
