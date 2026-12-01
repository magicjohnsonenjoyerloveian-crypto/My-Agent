# 命名规范 v0.2

> 标识、字段与 unit 命名以 `01-domain/00-naming-and-envelope.md`（§0 v2 全文，#2–#12）与 `04-knowledge/types.yaml` 为准；本文件只保留文件命名、结构节点代码与 claim/evidence ID 规则。冲突时以 §0 v2 为准。

## 一、文件与目录

- 目录、文件名用英文 kebab-case：`maria-montessori.md`。
- 中文显示名写在 `label`（§0 v2）；不再使用 `title_zh`。
- 日期用 ISO 8601：`2026-12-01`。

## 二、知识元 ID

- 由 `04-knowledge/types.yaml` 的 `id_format: {prefix}-{seq:04d}` 决定，例如 `fam-0001`（§0 v2 #12）。
- 旧 `<type>-<slug>` 规则废止。
- 一旦分配不改、不复用；改名走 merge / migration。

## 三、结构节点代码

- domain / dimension / theme 使用稳定 slug。
- theme 可使用 `A.1` 这类稳定代码；代码不复用于其他语义。

## 四、Claim / Evidence

- `claim_id`：`claim-<slug>` 或 `claim-<8位短哈希>`。
- `evidence_id`：`ev-<source-id>-<序号>`。

## 五、禁止

- 禁止中文目录名与空格。
- 禁止在文件名中使用 `? * : " < > |`。
- 禁止用日期或 `_final` / `_new` 这类临时标记作为稳定标识。
