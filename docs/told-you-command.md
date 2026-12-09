# Told You 命令入口

## TOC

- [1. Claude Code `/told-you`](#1-claude-code-told-you)
- [2. 跨 Agent 口令](#2-跨-agent-口令)
- [3. 本地会话导入](#3-本地会话导入)
- [4. 校验画像与交接](#4-校验画像与交接)
- [5. 隐私边界](#5-隐私边界)

- [6. 三专家路由](#6-三专家路由)
## 1. Claude Code `/told-you`


你不需要记任何子命令。只需输入 `/told-you`，剩下的交给它判断；也兼容 `/told you`。

```text
/told-you
```


命令会读取当前工作区的 `user_profile.json`，并按情况智能处理：

- 裸输 `/told-you` 且没有画像：自动启动环境自探与轻量首次建档；
- 裸输 `/told-you` 且已有画像：先判断当前会话是否值得复盘、是否有规则可毕业，再给出一句现状与带推荐项的选项；
- `/told-you` 后跟任意一句自然语言大白话：自动识别意图并无缝路由到建档、复盘、模型/思考、目录、会话交接、模糊指令、科研、方向切换或毕业规划。
- 没有画像但明确要求改指令、任务护航或复盘：直接进入 copilot / evolver，完成当前教练请求；首次建档作为可选后续，不阻塞。

## 2. 跨 Agent 口令

其他 Agent 不使用 Claude Code 命令文件时，直接粘贴：

```text
/told-you 复盘一下今天，结合今天的对话更新我的档案，并给出下一步
```

首次建档：

```text
/told-you 帮我建立学习画像，先问我最重要的问题
```

科研检索：

```text
/told-you 我的专业是电子信息，想研究复杂网络韧性，请联网核对真实来源并更新科研处方
```

毕业去向：

```text
/told-you 我准备就业，目标行业是工业软件，请帮我做 90 天毕业去向规划
```

## 3. 本地会话导入

`distill_conversation.py` 只做确定性提取，生成简报与待确认事件，不替代教练判断。

Windows：

```powershell
py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"
```

脚本会：

1. 提取用户消息中的收获、卡点、证据与下一步候选；
2. 生成 `learning_brief.md`；
3. 在画像同目录写入 `learning_event_draft.json`，不修改 `user_profile.json`；
4. 用户核对平台、Agent、截止日与证据后，才由宿主 Agent 去重合并事件，且不自动修改五维习惯分。

## 4. 校验画像与交接

更新画像后，运行纯 Python 标准库校验器；它不上传数据，也不生成前端页面。

Windows：

```powershell
py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"
```

校验通过后，终端简报必须报告 `user_profile.json` 与 `active_handoff.md` 路径，并给出可复制的 `AGENTS.md` 高置信度规则片段。

## 5. 隐私边界

- 只导入用户愿意保存的会话片段。
- 导入前删除密码、令牌、私钥、身份证号与电话号码。
- 脚本不会上传记录，所有处理都在本机完成。
- 原始会话文件仍由用户保管；画像只保留截断后的学习事实。

## 6. 三专家路由

命令先判断你处在哪个阶段，每次只加载一位专家正文：

- **开始前**：`experts/diagnoser.md` 负责环境自探、首次建档、模型与思考深度诊断。
- **做事中**：`experts/copilot.md` 负责改指令、术语点拨、跨天交接与任务护航。
- **做完后**：`experts/evolver.md` 负责复盘蒸馏、规则置信度与毕业、跃迁、方向切换和毕业规划。

需要具体方法时，由当前专家挂载最多一份 `references/packs/*.md`，避免同时加载多位专家或多份能力包。`active_handoff.md` 是不超过 12 行的冷热上下文交接文件，用于下一次会话快速恢复。
