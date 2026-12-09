# Told You 命令与入口指南

## TOC

- [1. 两种唤醒方式（无需记子命令）](#1-两种唤醒方式无需记子命令)
- [2. 先赢第一仗（Quick-Win First）](#2-先赢第一仗quick-win-first)
- [3. 确定性脚本工作流](#3-确定性脚本工作流)
- [4. 三专家路由与能力包](#4-三专家路由与能力包)
- [5. 无 Python 降级与隐私边界](#5-无-python-降级与隐私边界)

## 1. 两种唤醒方式（无需记子命令）

- **Claude Code**：输入 `/told-you`（兼容 `/told you`），或在后面跟一句大白话。
- **Cursor / Codex / Antigravity / Pi / WorkBuddy**：这些工具不读取 `.claude/commands/` 斜杠命令，**直接用自然语言说你的痛点或目标即可**（也可以手动输入 `/told-you ...`），路由效果完全相同。

常见自然语言入口：

```text
AI 写出来的周报太水了，教我怎么把要求说清楚再重写一版
帮我选一下这个任务该用哪个模型和思考深度
复盘一下今天，把我刚才纠正 AI 的坑沉淀成规则
我准备从科研转向工业软件就业，帮我做 90 天方向切换规划
```

## 2. 先赢第一仗（Quick-Win First）

- **带着具体事来但还没建档**：直接进 `experts/copilot.md`，先用 2–3 句复述目标、帮你把眼前的任务做成并看清改前/改后差距，最后再问一句要不要顺手建档，不拿长表单劝退新手。
- **裸输 `/told-you` 且还没建档**：进入 `experts/diagnoser.md`，先做只读目录扫描再问 1 组短问，快速建档。
- **裸输 `/told-you` 且已有画像**：先检查是否有值得复盘的会话或可毕业的旧规则，再给出一句现状与推荐下一步。

## 3. 确定性脚本工作流

以下脚本全部仅用 Python 3.9+ 标准库，本地运行不上传任何数据；将 `<skill-root>` 与 `<workspace>` 替换为绝对路径（macOS / Linux 将 `py -B` 换为 `python3 -B`）。

### 3.1 一键初始化画像与交接单

```powershell
py -B "<skill-root>/scripts/profile_ops.py" init --out "<workspace>/user_profile.json" --handoff "<workspace>/active_handoff.md" --stage professional --major "产品运营" --primary-track writing
```

### 3.2 会话复盘与用户纠偏蒸馏

```powershell
py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"
```

脚本会提取收获、卡点、证据、下一步以及**用户纠正 AI 的瞬间**（作为 `confidence: 0.3` 候选规则），生成 `learning_brief.md` 与 `learning_event_draft.json`，绝不静默修改正式画像。

### 3.3 确认合并、规则导出与毕业检测

```powershell
py -B "<skill-root>/scripts/profile_ops.py" merge-draft --profile "<workspace>/user_profile.json" --draft "<workspace>/learning_event_draft.json" --confirm-rules
py -B "<skill-root>/scripts/profile_ops.py" check-graduation --profile "<workspace>/user_profile.json" --json
py -B "<skill-root>/scripts/profile_ops.py" export-rules --profile "<workspace>/user_profile.json"
py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"
```

## 4. 三专家路由与能力包

每次只加载一位对口专家正文，按需最多挂载一份 `references/packs/*.md`：

- **开始前**：`experts/diagnoser.md` — 环境自探、模型/思考档诊断、轻量建档。
- **做事中**：`experts/copilot.md` — 先赢第一仗、复述对齐、术语点拨、三段式改写、跨天交接。
- **做完后**：`experts/evolver.md` — 纠偏蒸馏、规则置信度与毕业瘦身、跃迁、换方向与毕业/职业规划。

`active_handoff.md` 硬限 ≤12 行，用于中断或换窗口后 10 秒恢复上下文。

## 5. 无 Python 降级与隐私边界

- 本机未安装 Python 时，宿主 Agent 自动降级为纯 Markdown 对话引导与手工交接单，不报错阻塞。
- 导入会话前请删除密码、令牌、私钥、身份证号与手机号；原始会话文件仅留存本地。
- 跨 Agent 安装器仅拷贝运行必需文件，并默认排除所有密钥与个人运行期产物。
