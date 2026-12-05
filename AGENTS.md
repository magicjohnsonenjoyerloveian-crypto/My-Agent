# 个人知识系统 — 总纲 v0.1

> 本文件是系统权威入口，只保留总纲、边界、优先级与索引。
> 流程细节、字段清单、模板与历史记录必须下沉到最近的 skill、reference 或 runtime 索引。
>
> 血统：由 `COPYS/knowledge-distillation-workflow` v5.3.0 改造。保留其决策层设计（workflow-first、候选制、风险分级、状态诚实），移除"信息图表史"领域绑定。

---

## 一、文件角色

- `AGENTS.md`：总纲、架构边界、执行优先级、规则分发表、关键入口。
- `.agents/skills/**/SKILL.md`：技能触发、输入、执行、权限、状态、产物与下一跳。
- `.agents/skills/**/references/*.md`：跨技能共享、篇幅较长或只在条件分支读取的契约。
- `CLAUDE.md`、`.claude/settings.json`、`.claude/skills/`：客户端薄适配；只调用共享门禁或链接权威 Skill，不另存语义规则。本文件同时是 Codex 的入口（Codex 读 `AGENTS.md`）；**`.codex/hooks.json` 尚未创建**，Codex 侧无自动门禁，硬门禁以手动执行 `scripts/agent_guard.py` 为准。
- `01-domain/*.md`：类型体系、领域、命名与工作流覆盖规则。
- `06-runtime/`：运行状态、治理记录与工作包。

### 按需披露规则

1. `AGENTS.md` 只保留摘要规则、决策边界和路径索引。
2. `SKILL.md` 必须足以完成常规路径；每次执行必读的短规则不得拆成 reference。
3. 只有跨 Skill 共享、篇幅较长、独立版本化或条件性规则才下沉到 reference。
4. 活跃规则最大阅读深度为 `AGENTS -> SKILL -> direct reference`；reference 不得再引出未登记的必读 reference。
5. 用户级 AGENTS/CLAUDE 指令与自动记忆只作非权威背景；可变事实以当前磁盘与实时检查为准。

---

## 二、三层架构

```text
Layer 3 - Structure Nodes 结构节点
  domain / dimension / theme / topic
  目录: 04-knowledge/structure/

Layer 2a - Knowledge Units 知识元
  person / family / institution / place / polity / civilization / work / architecture / publication / archive / term / procedure / event
  目录: 04-knowledge/<types.yaml 的 dir>/（terms/ persons/ places/ events/ works/ 等，按类型分目录，无统一 units/）

Layer 2b - Assertion & Evidence 断言与证据
  claim / source / evidence
  目录: 04-knowledge/quality/
```

判断边界：

- 能自然容纳多个 knowledge unit 的对象属于 structure node。
- `claim` 属于断言与证据层，不是 knowledge unit。
- 如果某个对象无法归入现有 13 类，先进入候选，不直接新建目录。

> 通用骨架说明：13 类 KU 与 5 级层级是**默认起点**，不是永久上限。修改类型体系必须同步 `01-domain/taxonomy-registry.md`、脚本与测试，并保留迁移映射。
> 当前已明确的边界：地理区域归 `place`；政权归 `polity`；长期文明体归 `civilization`；建筑本体归 `architecture`，非建筑类创作对象归 `work`；家族归 `family`；已出版书目文本归 `publication`，未刊档案 / 手稿 / 书信归 `archive`。

---

## 三、系统总原则

1. 中文优先；代码、路径、字段名与标准名称保留英文。
2. workflow-first：中心是 Agent + Skill 契约 + 事件路由 + 状态诚实，不是脚本集合。
3. 来源只读：`02-sources/` 只追加，不改写、不删除。
4. 摄入必须保留覆盖证明；禁止用脚本替代语义阅读。
5. 验证走 `collect -> evidence JSONL -> apply` 两阶段，不跳步。
6. 证据不足必须保留不确定状态，不得伪装成已确认。
7. health、backlog 和脚本输出只是运行信号，不是知识裁决本体。
8. `AGENTS.md` 与 `README.md` 必须与磁盘事实同步。
9. 编码执行遵循最小改动、先读后写、状态诚实和显式验证。
10. Git 默认 `main` 单主线；确需实验分支时须记录原因，合并后删除。
11. 生成式状态快照必须幂等；发布门禁用 `--check-generated` 阻断未提交漂移。
12. commit、push 等外部状态变更必须由用户当次明确授权。
13. 仓库内唯一 Skill 根为 `.agents/skills/`；`.claude/skills/` 只含指向它的链接。
14. 任何候选不得直接等同于正式 KU、claim、relation、theme 或层级变更。
15. 一个用户目标原则上只建立一个 work package；语义裁决不得自动化。
16. 类型与层级可替换，但必须保持"规则 / 代码 / 测试"三者同步。
17. 未归类对象进入 other pool：完成语义分析后仍无法归入 13 类的对象，存入 `04-knowledge/other-pool/`，不建卡、不计入类型统计，但保留完整记录；达到阈值触发类型涌现判断，脚本只报信号，Agent 裁决。other pool 不是第 14 类，也不是任何类型的子类。

---

## 四、规则分发

| 规则主题 | 权威落点 |
|---|---|
| 摄入流程与覆盖证明 | `.agents/skills/01-intake/ingest/SKILL.md` |
| 系统契约 | `.agents/skills/01-intake/ingest/references/distillation-system-contract.md` |
| KU 字段与存储 | `.agents/skills/01-intake/ingest/references/knowledge-unit-field-contract.md` |
| 类型体系 | `01-domain/taxonomy-registry.md` |
| unit 命名与字段结构 | `01-domain/00-naming-and-envelope.md`；`04-knowledge/types.yaml` |
| 领域定义 | `01-domain/domain-registry.md` |
| 命名规范 | `01-domain/naming-conventions.md` |
| 验证级联 | `.agents/skills/03-verification/verify/SKILL.md` |
| 质量与冲突治理 | `.agents/skills/05-quality/` |
| 知识成长 | `.agents/skills/06-growth/` |
| 输出与查询 | `.agents/skills/07-output/`；图谱脚本 `scripts/build_graph.py` → `05-outputs/graph/` |
| 检查与升级 | `.agents/skills/08-inspection/`、`.agents/skills/00-coordination/` |
| 自动化风险语义 | `.agents/guards/automation-risk-policy.md` |
| 写回门禁 | `.agents/guards/apply-gates.md` |
| 状态诚实 | `.agents/guards/state-honesty.md` |
| 客户端硬门禁 | `.claude/settings.json`（权限拦截，仅 Claude Code 生效）；`scripts/agent_guard.py` **尚未实现** |
| 运行状态 | `06-runtime/README.md` |

> skills 与 scripts 已落地：`.agents/skills/**/SKILL.md`、`scripts/`、`tests/`。上表路径均为现行入口，不是规划。

---

## 五、执行优先级

1. `AGENTS.md`
2. `01-domain/taxonomy-registry.md`
3. `01-domain/domain-registry.md`
4. `01-domain/naming-conventions.md`
5. `.agents/guards/`
6. `.claude/settings.json` 的权限拦截（仅 Claude Code 生效）；`scripts/agent_guard.py` 尚未实现，不得据本文件假定存在自动门禁
7. 对应 skill 的 `SKILL.md`
8. 对应 skill 的 `references/*.md`
9. `README.md` 与其他导航文档

---

## 六、关键入口

### 工作流路由

- `.agents/pipeline.md`
- `.agents/guards/automation-risk-policy.md`

### 领域与类型

- `01-domain/taxonomy-registry.md`
- `01-domain/00-naming-and-envelope.md`
- `04-knowledge/types.yaml`
- `01-domain/domain-registry.md`
- `01-domain/dimension-registry.md`
- `01-domain/naming-conventions.md`
- `01-domain/other-pool-contract.md`

### 运行时

- `06-runtime/README.md`
- `06-runtime/state/`
- `06-runtime/governance/`

---

## 七、版本

- 当前版本：v0.1（2026-12-01）
- 本次修订：从 COPYS v5.3.0 提取通用决策层，建立 My-Agent 骨架；移除信息图表史领域绑定。技能、脚本与测试已在后续步骤落地（`.agents/skills/`、`scripts/`、`tests/`）；知识元实体已按类型分目录写入 `04-knowledge/`，跨客户端入口统一为 `AGENTS.md`。
- 升级记录：`06-runtime/governance/system-upgrade-log.md`
