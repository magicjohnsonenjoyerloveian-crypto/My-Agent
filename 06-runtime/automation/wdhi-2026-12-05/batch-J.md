# Batch J — 连续跑第 1 批（publication→work 20 项）

日期：2026-12-05
前置：Batch I（契约打通 + 14 项试点，applied 75 / pending 4676）

## 处理

按「连续自动跑、分批报告」取队列后续 20 项 `publication` + `novel`，全部按契约 §6.8 FRBR 边界
重裁决为 `work`（`wrk-0021`—`wrk-0040`），`work_kind: 其他`。

来源：个人附记（期刊 2 项）、总论（词典 / 专著 / 教材 12 项）、full2 第 2 章文献综述与参考文献（6 项）。

## 关键裁决

- **2 项 label 源文无逐字形式**：`cand-wdhi-0409`「非洲简史」→ 源文参考文献逐字 `A Short History of Africa`（L254）；
  `cand-wdhi-0411` 完整英文标题跨 L266/L268 两行、非任一单行逐字子串 → 改标 `Bevelled Rim Bowls`（L266），
  另一行号写入正文，两条 provenance 均给出。
- **stripped 命中含噪声**：worksheet 的「去括号命中」把通用词当书名（如「工业设计」命中 L5、「家具」命中 L9/L25）。
  已逐条人工核验真实书名行（L31、L43），不盲信自动匹配；`家具` 依候选 locator 以总论《家具》为准，
  不与 full2 参考文献著录的 `Furniture: A Concise History` 合并。
- 去括号改标 4 项（工业设计、平面设计史、家具、全球设计史）；文献综述中连写的中文题名与书目行英文题名并存，不合并。
- 所有 summary 保留来源限定（「总论记」「作者记」「本章文献综述记」「总论评价」），不写定论、不外部核验。

## 结果

- 写前 dry-check 20/20（引文逐字、label grounded、ID 无冲突、依据后缀正确、summary ≤300，最长 251 字）
- **guard 20/20 ALLOW**；body `FAIL lines = 0`（132 卡）、processing `RESULT: PASS (ok=18, warn=0, error=0)`、graph 132 节点
- 计数：applied 75 → **95**，pending 4676 → **4656**
- 备份 `backup-J-pre.tar.gz`；产物 `worksheet-J.jsonl`、`adj-J.jsonl`、`decisions-J.jsonl`、20 张 work 卡

全程未 commit。
