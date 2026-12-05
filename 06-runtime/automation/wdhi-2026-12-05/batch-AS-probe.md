# Batch AS — work 队列命中率探针（未写回）

- 用 `prepare_batch --types work --km novel --size 60` 取 60 项，直接用 `adj_entity_data.py --type work` 试跑。
- 结果：**2 / 60** 的 label 在源文逐字存在，58 项未命中。
- 原因与 institution 批同源：work 队列的候选 label 多为编者概括（“执矛人”“赫格索石碑浮雕”“携鞋丘比特店铺标识”“维拉尔永动机图”“廉颇蔺相如列传（黄庭坚书法卷）”），不是书中的《…》写法。
- `worksheet-AS-t.jsonl` / `adj-AS-t.jsonl` 只作证据保留，未产生任何卡片。
