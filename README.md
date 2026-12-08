# student-ai-coach

面向大学生与研究生的跨 Agent「AI 使用教练」Skill。首次通过 3–4 轮轻量点选建立 `user_profile.json`，日常对话后复盘更新，并生成无外部依赖的单文件 `dashboard.html`。

## 能力

- 五维习惯画像：模型选择、思考控制、目录卫生、会话上下文、指令清晰度。
- 三赛道处方：写作业讲题、PPT 与文字、学术科研。
- 模型能力分档与思考深度矩阵，不绑定单一厂商。
- 科研真实来源优先；离线时明确标记学科基线，不编造论文或 DOI。
- 页面内微调画像、导出 JSON、复制跨 Agent 规则、建目录命令和 3 行交接单。

## 环境

- Python 3.9+，仅使用标准库；Windows 可直接运行 `py`。
- 建议把 Skill 安装在 Agent 的技能目录，把 `user_profile.json` 与 `dashboard.html` 放在实际学习/项目工作区。

## 安装

先将本仓库复制或软链接到目标 Agent 的技能目录，目录名保持 `student-ai-coach`。

### Claude Code

```powershell
Copy-Item -Recurse "E:\个人项目\ai-coach-skill" "$HOME\.claude\skills\student-ai-coach"
```

项目级安装可放在 `.claude/skills/student-ai-coach`。

### Antigravity

```powershell
Copy-Item -Recurse "E:\个人项目\ai-coach-skill" "$HOME\.gemini\config\skills\student-ai-coach"
```

### Cursor

支持 Skills 的版本放入 `.cursor/skills/student-ai-coach`；其他版本将 `SKILL.md` 正文作为项目规则导入 `.cursor/rules/`，并保留 `references/`、`scripts/` 的相对路径。

### Codex

支持 Agent Skills 的版本放入 `~/.agents/skills/student-ai-coach`，或在项目中放入 `.agents/skills/student-ai-coach`。若当前版本只读取 `AGENTS.md`，把 `SKILL.md` 的核心状态机并入项目 `AGENTS.md`，脚本与模板仍从本目录调用。

### pi

```powershell
Copy-Item -Recurse "E:\个人项目\ai-coach-skill" "$HOME\.pi\agent\skills\student-ai-coach"
```

### WorkBuddy

```powershell
Copy-Item -Recurse "E:\个人项目\ai-coach-skill" "$HOME\.workbuddy\skills\student-ai-coach"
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

首次建档会一次问一组问题，通常 3–4 轮完成。科研请求会优先使用真实联网来源；不能联网时会明确标注离线学科基线。

## 手动渲染与校验

在本仓库根目录运行：

```powershell
py scripts/validate_skill.py
py scripts/render_dashboard.py --profile user_profile.json --out dashboard.html
```

没有个人画像时，可先用示例预览：

```powershell
py scripts/render_dashboard.py --profile examples/undergrad_cs_profile.json --out preview.html
py scripts/render_dashboard.py --profile examples/grad_research_profile.json --out preview_grad.html
```

`user_profile.json` 与 `dashboard.html` 是个人数据，默认不提交版本库。复制到其他 Agent 时，只带经过确认的学习偏好，不要附带密钥、令牌或完整聊天记录。
