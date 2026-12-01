# Mainline-First Git Governance

本仓库默认采用单主线 Git 工作流。该约束适用于 Codex、VS Code、命令行和其他客户端。

## 规则

1. 默认唯一长期分支是 `main`。
2. 默认禁止功能分支、临时分支、IDE 自动分支和额外 worktree。
3. 确需实验分支时，必须先满足以下全部条件：
   - 在 `06-runtime/governance/system-upgrade-log.md` 或当前 work package 记录分支目的、预计范围和清理条件；
   - 实验完成后合并回 `main` 并删除该分支；
   - 不得让实验分支成为第二套现行规则入口。
4. 所有治理修订在同步后的 `main` 上执行；提交前必须先运行受控检查，推送前必须重新确认远端状态。
5. `origin` 必须指向正式仓库；如使用远端跟踪，fetch refspec 默认只跟踪 `refs/heads/main`。
6. 发布完成后必须确认：
   - 当前分支为 `main`；
   - 本地仅有 `refs/heads/main`（实验分支已清理）；
   - 跟踪引用仅有 `refs/remotes/origin/main` 和可选的 `refs/remotes/origin/HEAD`；
   - 仅有主工作树；
   - `origin/main...main = 0/0`。

## 取舍

单主线工作流降低了分支隔离和 PR 审查能力。作为补偿：

- 修改必须保持小批次；
- 中间 checkpoint 运行按变化集合路由的 `python scripts/run_sync_closure.py`；
- 工作包最终提交前运行 `python scripts/run_sync_closure.py --full` 和 `python scripts/pre_commit_check.py`；
- 推送前运行 `git fetch origin main` 并检查 ahead / behind；
- 推送后再次检查远端同步状态。

## 客户端边界

仓库内规则无法可靠禁用 VS Code 或其他客户端的"创建分支"按钮。防线是确定性治理检查：一旦出现未登记的分支或 worktree，`scripts/audit_rule_drift.py` 和 pre-commit 必须失败，直到清理完成或登记为已授权实验。
