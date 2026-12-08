# Told You 命令入口

## TOC

- [1. Claude Code `/tell-you`](#1-claude-code-tell-you)
- [2. 跨 Agent 口令](#2-跨-agent-口令)
- [3. 本地会话导入](#3-本地会话导入)
- [4. 刷新画像页](#4-刷新画像页)
- [5. 隐私边界](#5-隐私边界)

## 1. Claude Code `/tell-you`

安装 Told You 后，Claude Code 会获得 `/tell-you` 自定义命令。输入：

```text
/tell-you
```

命令会读取当前工作区的 `user_profile.json`，根据你的意图路由到：

- 首次建档或补充画像；
- 日常学情复盘；
- 科研检索与离线基线；
- 模糊指令改写；
- 方向切换与 L3 毕业去向规划。

如果当前目录没有画像，命令会先询问是否创建，不会擅自写入。

## 2. 跨 Agent 口令

其他 Agent 不使用 Claude Code 命令文件时，直接粘贴：

```text
/tell-you 复盘一下今天，结合今天的对话更新我的档案，并给出下一步
```

首次建档：

```text
/tell-you 帮我建立学习画像，先问我最重要的问题
```

科研检索：

```text
/tell-you 我的专业是电子信息，想研究复杂网络韧性，请联网核对真实来源并更新科研处方
```

毕业去向：

```text
/tell-you 我准备就业，目标行业是工业软件，请帮我做 90 天毕业去向规划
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

## 4. 刷新画像页

Windows：

```powershell
py -B "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

## 5. 隐私边界

- 只导入用户愿意保存的会话片段。
- 导入前删除密码、令牌、私钥、身份证号与电话号码。
- 脚本不会上传记录，所有处理都在本机完成。
- 原始会话文件仍由用户保管；画像只保留截断后的学习事实。
