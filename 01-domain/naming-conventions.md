# 命名规范 v0.1

## 一、文件与目录

- 目录、文件名用英文 kebab-case：`maria-montessori.md`。
- 中文显示名写在 frontmatter 的 `title_zh`。
- 日期用 ISO 8601：`2026-12-01`。

## 二、知识元 ID

- 格式：`<type>-<slug>`，例如 `person-maria-montessori`。
- 一旦写入正式知识，ID 不复用、不改名；改名走 merge / migration。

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
