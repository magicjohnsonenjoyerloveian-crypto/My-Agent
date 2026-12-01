@AGENTS.md

# Claude Code adapter

- `.agents/skills/` 是唯一语义 Skill 根；`.claude/skills/` 只放指向它的链接，不在适配层编辑 Skill 正文。
- Markdown guards 只解释治理边界；硬阻断由 `scripts/agent_guard.py` 执行（Step 3 启用）。
- 用户级指令与自动记忆只作非权威背景；可变事实先查当前磁盘。
