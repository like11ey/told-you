# Told You

面向大学生与研究生的跨 Agent「AI 使用教练」Skill。先探测真实环境，再用带推荐答案的动态前沿追问建立 `user_profile.json`，日常复盘更新，并生成无外部依赖的浅色现代编辑部风格 `dashboard.html`。

![Told You 工作台预览](assets/dashboard-preview.png)

## 能力

- 环境先行自探：OS、当前目录、目录杂乱度、`AGENTS.md` / `CLAUDE.md` / `.cursorrules`。
- 决策树前沿追问：只问当前已解锁的问题，每题附推荐答案，可一路回复“按推荐的来”。
- 五维习惯画像：模型选择、思考控制、目录卫生、会话上下文、指令清晰度；由环境证据与行为点选推算。
- 三赛道处方：写作业讲题、PPT 与文字、学术科研。
- 模型能力分档与思考深度矩阵，不绑定单一厂商。
- 模糊指令迷你 Grill-Me：1–2 轮补齐目标、材料、约束与验收。
- 页面内微调画像、导出 JSON、复制跨 Agent 规则、建目录命令和 3 行交接单。

## 环境

- Python 3.9+，仅使用标准库；Windows 可直接运行 `py`。
- 建议把 Skill 安装在 Agent 的技能目录，把 `user_profile.json` 与 `dashboard.html` 放在实际学习/项目工作区。

## 安装

先克隆公开仓库，克隆目录天然为 `told-you`：

```bash
git clone https://github.com/like11ey/told-you.git
```

再将仓库复制或软链接到目标 Agent 的技能目录，目录名保持 `told-you`。下面示例中的 `<repo-path>` 替换为本仓库实际路径。

### Claude Code

```powershell
Copy-Item -Recurse "<repo-path>" "$HOME\.claude\skills\told-you"
```

项目级安装可放在 `.claude/skills/told-you`。

### Antigravity

```powershell
Copy-Item -Recurse "<repo-path>" "$HOME\.gemini\config\skills\told-you"
```

### Cursor

支持 Skills 的版本放入 `.cursor/skills/told-you`；其他版本将 `SKILL.md` 正文作为项目规则导入 `.cursor/rules/`，并保留 `references/`、`scripts/` 的相对路径。

### Codex

支持 Agent Skills 的版本放入 `~/.agents/skills/told-you`，或在项目中放入 `.agents/skills/told-you`。若当前版本只读取 `AGENTS.md`，把 `SKILL.md` 的核心状态机并入项目 `AGENTS.md`，脚本与模板仍从本目录调用。

### pi

```powershell
Copy-Item -Recurse "<repo-path>" "$HOME\.pi\agent\skills\told-you"
```

### WorkBuddy

```powershell
Copy-Item -Recurse "<repo-path>" "$HOME\.workbuddy\skills\told-you"
```

## 使用

在学习或项目工作区中对 Agent 说：

```text
帮我建立个人 AI 使用画像。
```

或：

```text
复盘今天和 AI 的对话，更新 user_profile.json 并刷新 dashboard.html。
```

Agent 会先探测环境，再沿决策树逐轮追问；每题都带推荐答案。科研请求优先使用真实联网来源；不能联网时会明确标注离线学科基线。

## 手动渲染与校验

`<skill-root>` 是本 Skill 所在目录，`<workspace>` 是用户工作区。模板始终相对脚本位置解析，因此可从任意当前目录运行。

Windows：

```powershell
py "<skill-root>/scripts/validate_skill.py"
py "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

macOS / Linux：

```bash
python3 "<skill-root>/scripts/validate_skill.py"
python3 "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

没有个人画像时，可先用示例预览：

```powershell
py "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/undergrad_cs_profile.json" --out "<workspace>/preview_undergrad.html"
py "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/grad_research_profile.json" --out "<workspace>/preview_grad.html"
```

macOS / Linux：

```bash
python3 "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/undergrad_cs_profile.json" --out "<workspace>/preview_undergrad.html"
python3 "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/grad_research_profile.json" --out "<workspace>/preview_grad.html"
```

渲染器在写入前严格校验画像；缺少必填字段、 habits 分数非法或存在未知键时返回非 0，不生成坏页。`user_profile.json` 与 `dashboard.html` 是个人数据，默认不提交版本库。复制到其他 Agent 时，只带经过确认的学习偏好，不要附带密钥、令牌或完整聊天记录。
