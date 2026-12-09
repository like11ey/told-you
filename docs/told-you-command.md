# Told You 日常上手与排查手册

## TOC

- [1. 在不同 AI 工具里怎么用](#1-在不同-ai-工具里怎么用)
- [2. 三种工作节奏（怎么让它问得更深或更快）](#2-三种工作节奏怎么让它问得更深或更快)
- [3. AI 跑偏时怎么一句话拽回来](#3-ai-跑偏时怎么一句话拽回来)
- [4. 常见症状与排查](#4-常见症状与排查)
- [5. 后台脚本参考（由 AI 自动调用）](#5-后台脚本参考由-ai-自动调用)

## 1. 在不同 AI 工具里怎么用

你不需要背子命令，也不需要自己敲 Python 命令。安装后直接在新聊天窗口里说自然语言即可：

| 你用的工具 | 推荐触发方式 | 说明 |
|---|---|---|
| **Claude Code** | 输入 `/told-you` 或直接发自然语言 | 安装器会自动写入 `.claude/commands/told-you.md`，支持斜杠补全 |
| **Cursor** | 直接说大白话，或手动打 `/told-you ...` | 读取项目 `.cursor/skills/told-you/`；不需要斜杠菜单 |
| **Codex / Antigravity / Pi / WorkBuddy** | 直接说大白话，或手动打 `/told-you ...` | 自动从对应用户技能目录加载 `SKILL.md` |

如果你只想问“怎么用”或“该选哪种方式”，不想立刻开始消耗额度，直接发：

```text
怎么用 told-you？先别帮我干活，告诉我针对【我的场景】该怎么发第一句话。
```

## 2. 三种工作节奏（怎么让它问得更深或更快）

Told You 会按你的任务重量自动调整追问深度，你也可以一句话显式切换：

- **快手模式（1–2 题即开工）**：适合日常小任务或赶时间。直接丢任务即可，随时回“按推荐的来”或“够了，直接开干”。
- **深度拷问模式（3–6 轮逐题剥洋葱）**：适合重要报告、论文、复杂工具或想法还很散的时候。在开头加一句 **“先别动手，逐题深度拷问我，把隐性假设和反例都问透”**，它会每次只问 1 个最致命的硬问题，并给出带代价的明确立场。
- **提深 / 重命名模式（`sharpen` / `reframe`）**：
  - 已有草稿提示词但觉得太浅，说：**“先别做任务，帮我提深这段提问：业内顶尖的人会多看什么一手材料、多做哪一步、怎么验收？”**
  - 连自己要做的东西叫什么都形容不清，说：**“这是我的草稿，帮我命名它属于哪类问题，教我几个最管用的行话再重写需求。”**

## 3. AI 跑偏时怎么一句话拽回来

不需要写长段解释，发下面对应的一句短话即可：

- AI 没确认就自己动手改文件：`我只让你先复述和诊断，没让你动手改。`
- AI 只说“改好了”但没给证明：`拿真实输出、Diff 或核对清单证明，别只说已经完成。`
- AI 讲得满屏术语听不懂：`说人话。`
- 想在同一个窗口切去聊另一件无关的事：`换新任务了，前面那些不延续。`
- 觉得讨论已经跑偏、上下文被污染：`冻结现状写一份 active_handoff.md，我开新窗口继续。`

## 4. 常见症状与排查

| 现象 | 原因 | 解决办法 |
|---|---|---|
| 电脑没装 Python，担心跑不了 | 以为脚本是硬依赖 | 无需安装 Python；Skill 会自动降级为纯对话与手工交接单运行 |
| 打 `/told-you` 没弹出补全菜单 | 非 Claude Code 不读 `.claude/commands/` | 直接发自然语言痛点或手动输入 `/told-you ...`，效果完全一致 |
| 它先反问而不是直接给答案 | 触发了复述对齐或逐题拷问门禁 | 回答 1–2 个关键分叉即可，或直接回“按推荐的直接开干” |
| 文件夹里多出 `user_profile.json` 与 `active_handoff.md` | 个人规则档案与 ≤12 行跨窗口书签 | 仅存于你本机，绝不上传，随时可编辑或删除 |
| 规则越攒越多，担心把提示词塞满 | 早期规则习惯已稳定却未退役 | 说一句“复盘一下，检查有没有可以毕业的规则”，已稳步掌握的项会自动退出导出 |

## 5. 后台脚本参考（由 AI 自动调用）

本机有 Python 3.9+ 时，宿主 Agent 会自动调用以下纯标准库脚本，普通用户无需手工执行（将 `<skill-root>` 与 `<workspace>` 替换为绝对路径；macOS / Linux 将 `py -B` 换为 `python3 -B`）：

- **只读扫描工作区**：`py -B "<skill-root>/scripts/scan_workspace.py" --workspace "<workspace>" --json`
- **一键初始化画像与交接单**：`py -B "<skill-root>/scripts/profile_ops.py" init --out "<workspace>/user_profile.json" --handoff "<workspace>/active_handoff.md" --stage professional --major "产品运营" --primary-track writing`
- **蒸馏会话与用户纠偏**：`py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"`
- **确认合并草稿**：`py -B "<skill-root>/scripts/profile_ops.py" merge-draft --profile "<workspace>/user_profile.json" --draft "<workspace>/learning_event_draft.json" --confirm-rules`
- **毕业检测与高置信导出**：`py -B "<skill-root>/scripts/profile_ops.py" check-graduation --profile "<workspace>/user_profile.json" --json` 与 `py -B "<skill-root>/scripts/profile_ops.py" export-rules --profile "<workspace>/user_profile.json"`
- **画像 Schema 校验**：`py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"`
