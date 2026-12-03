# B1b 裁决：participants[].evidence_ref 改为可选（已裁，未落地）

日期：2026-12-03

## 裁决

1. `participants[].evidence_ref` 改为**可选**；省略不算缺失。
2. **不需要逐条标注**：事件参与关系的证据以卡级 `provenance` 为准，契约已写明。
3. 13 类**不新增** evidence 类型。
4. 理由：证据是「某文献某行的断言」，天然不是库里的一张卡；用 ref 去指本身就是设计错位，不是加类型能解决的；同一事件的多条参与关系共用卡级 provenance，不需要逐条复制。
5. 后果：`evt-0001` 的 2 处 `participants[].evidence_ref` 从「待裁」变为「可省」；真实返工量 **12 → 10**。不得回填 `unresolved:`。
6. 本轮只写记录：不改 `types.yaml`、不改字段清单、不改 `evt-0001`。

## 未落地

- 字段清单中 `event.participants[].evidence_ref` 仍标为必填。
- 校验脚本本轮仍按现行必填表跑，因此 `evt-0001` 的 2 处会暂时报 FAIL，并标注「B1b 已裁 · 待字段清单更新后消失」。

## 影响

- 字段清单落地时把 `event.participants[].evidence_ref` 改为可选。
- 校验脚本对应检查从 FAIL 降为跳过。
- `evt-0001` 卡内容不动；两处缺失不改。

## 批 3 落地

- 校验器 `CONTAINERS` 第 206 行已移除 `evidence_ref` 必填。
- `required-field-priority.md` 已同步；requiredness 自检 PASS。
- 字段清单保留 `event.participants.evidence_ref` 行（字段存在性），不承载必填性。
- 契约与 body-template 已注明：证据以卡级 `provenance` 为准。
- `doc_id` 未进 provenance 白名单；B1b 选甲，不逐条标注，`{doc_id, locator}` 结构未启用。
- 当前 `evt-0001` 不再因这两处报 FAIL。
