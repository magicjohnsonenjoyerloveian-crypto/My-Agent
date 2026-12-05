# Batch K — 连续跑第 2 批（publication→work 20 项）

日期：2026-12-05
前置：Batch J（applied 95 / pending 4656）

## 处理

队列后续 20 项 `publication` + `novel`，全部按契约 §6.8 重裁决为 `work`（`wrk-0041`—`wrk-0060`），
`work_kind: 其他`。来源：full2 第 2 章网络资料 2 项、full3 第 3 章文献综述 + 著作/论文书目 15 项、
full4 第 4 章（中世纪欧洲和伊斯兰世界）文献综述 + 书目 3 项。

## 关键裁决

- **跨文件行号串写（已修正）**：`cand-wdhi-0528`「精巧的迷宫」的 `The Maze of Ingenuity` 书目在
  full3 **L170**，初稿误写成 full4 的 L221（超出 full3 行数），`build_decisions.py` 的行号断言拦下，
  修正后重跑通过。这正是「脚本做机械校验、Agent 做语义裁决」的分工价值。
- **断行书目**：full4 的 White Jr. 条目跨 L229/L231，用 3 条 provenance 给出完整依据；
  文献综述行（L199）与书目行分别引用，summary 末尾仍只保留单个「依据：行 N」。
- **去括号改标 4 项**：科技与西方文明、中世纪科技和社会变革、大教堂建设者、中世纪机器
  （原候选 label 含外文括注，源文无该连写形式）。
- **原文错排不改写**：full3 L144 把两本书的外文题名连写、full3 L144/full4 L199 把两种著作中文题名连写，
  均依原文并存、在 summary 标明，不自行纠正或合并；同行两个不同题名（Havelock 篇名 / 论文集名）分别建卡。
- worksheet 的 L144 exact 命中为长段落噪声者（`Machines, Power and the Ancient Economy`），
  已人工核验真实书目行 full3 L182。

## 结果

- 写前 dry-check 20/20（最长 summary 235 字）
- **guard 20/20 ALLOW**；body `FAIL lines = 0`（152 卡）、processing `RESULT: PASS (ok=18, warn=0, error=0)`、graph 152 节点
- 计数：applied 95 → **115**，pending 4656 → **4636**
- 备份 `backup-K-pre.tar.gz`；产物 `worksheet-K.jsonl`、`adj-K.jsonl`、`decisions-K.jsonl`、20 张 work 卡

全程未 commit。
