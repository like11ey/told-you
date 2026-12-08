# Told You

面向大学生与研究生的跨 Agent「AI 使用教练」Skill。先探测真实环境，再用带推荐答案的动态前沿追问建立 `user_profile.json`；日常复盘沉淀个人规则，生成无外部依赖的浅色现代编辑部风格 `dashboard.html`。

![Told You 工作台预览](assets/dashboard-preview.png)

**L1 → L2 → L3 可生长进化**：从入门跑通一个小闭环，到熟练复用方法，再到把高频流程孵化成个人 Skill。`L3_launch` 面向毕业准备；方向切换不归零，既有习惯与规则继续保留。

**个人 AI 知识图谱**：把方向、五维习惯、个人规则、常用 Agent 与环境卡点连成可点击的诊断图。积累至少 3 次带 `habits_snapshot` 的复盘后，自动实算五维 Pearson 相关系数；不足时明确标注「先验结构传导」，先找到最高杠杆根因。

## ⚡ 一键让你的 AI Agent 自动安装

把下面这段直接发给任意支持 Skill 的 AI Agent：

```text
请安装 Told You Skill。先确认我当前使用的 Agent 和技能目录，再运行本机仓库中的 py scripts/install_skill.py --target auto --mode copy。若 auto 无法识别，请列出可安装目标让我选择。安装完成后，新开一个会话，并提醒我说“帮我建立个人 AI 使用画像”开始首次建档。
```

如果 Agent 无法访问本机仓库，先把它放到一个本地目录，再让 Agent 运行该目录下的安装脚本。目标已存在且非空时，安装器会拒绝覆盖；确认需要更新后再加 `--force`。

仓库同时提供 `commands/tell-you.md`。Claude Code 安装后会复制为 `~/.claude/commands/tell-you.md`，可直接使用 `/tell-you`；其他 Agent 可按自身命令文件约定映射同一入口。
### 命令行快捷安装

在本仓库根目录运行：

```powershell
py -B scripts/install_skill.py --target auto --mode copy
py -B scripts/install_skill.py --target claude --mode copy
py -B scripts/install_skill.py --target antigravity --mode copy
py -B scripts/install_skill.py --target cursor --mode copy --workspace "<workspace>"
py -B scripts/install_skill.py --target codex --mode copy
py -B scripts/install_skill.py --target pi --mode copy
py -B scripts/install_skill.py --target workbuddy --mode copy
```

`--target all` 可安装到所有支持的目标。复制模式会排除 `.git`、`__pycache__`、`user_profile.json`、`dashboard.html`、`*.pyc`、`*.local.json`、`.env*`、`*.pem`、`*.key`、`secrets*` 与 `credentials*`，不会把个人数据或密钥带进技能目录。

Windows 需要安装后实时同步源码，可使用 Junction：

```powershell
py -B scripts/install_skill.py --target codex --mode junction
```

macOS / Linux 可使用符号链接：

```bash
python3 -B scripts/install_skill.py --target codex --mode symlink
```

macOS / Linux 快捷安装：

```bash
python3 -B "<repo-path>/scripts/install_skill.py" --target auto --mode copy
python3 -B "<repo-path>/scripts/install_skill.py" --target claude --mode copy
python3 -B "<repo-path>/scripts/install_skill.py" --target antigravity --mode copy
python3 -B "<repo-path>/scripts/install_skill.py" --target cursor --mode copy --workspace "<workspace>"
python3 -B "<repo-path>/scripts/install_skill.py" --target codex --mode copy
python3 -B "<repo-path>/scripts/install_skill.py" --target pi --mode copy
python3 -B "<repo-path>/scripts/install_skill.py" --target workbuddy --mode copy
```

## 怎么在 Agent 里使用

安装完成后新开会话，让 Agent 重新加载 Skill。以下 6 句可直接复制。

### 1. 首次建档

```text
帮我建立个人 AI 使用画像。先探测当前环境，再沿决策树一次只问一组问题，每题附推荐答案。
```

### 2. 日常复盘与规则沉淀

```text
复盘今天和 AI 的对话，更新 user_profile.json 与 dashboard.html；把反复出现的偏好或踩坑提炼成 learned_rules，并写入 habits_snapshot。达到晋级判据时评估 L1→L2→L3。
```

### 3. 方向切换

```text
我接下来要从课程作业转向求职/考研/毕设/科研，请用 1–2 轮 Grill-Me 更新 active_focus 和 milestones。保留既有 habits_radar 与 learned_rules，不要归零。
```

### 4. 模糊指令改写

```text
帮我把这句模糊指令改写成可直接执行的结构化指令：〔粘贴原句〕。先补齐目标、材料、约束与验收，不替我编造事实。
```

### 5. 学情会话复盘

```text
复盘我刚才这段学习经历：先让我复述，再追问发生平台、所用 Agent、发生时间、卡点和下一步 owner。只按明确证据更新五维习惯，并把 learning_events、daily_reflections 与 milestones 写入画像。
```

### 6. 毕业去向规划

```text
帮我做毕业去向规划。先问我就业 / 考研考公 / 未定、目标行业、时间窗和现有材料；再生成 30/60/90 天里程碑，每项写清产出物、截止日与验收标准。不要替我做决定。
```

科研请求会优先检索真实来源并附 URL；不能联网时明确标注离线学科基线，不编造论文或 DOI。


Claude Code 中也可直接输入 `/tell-you`，命令入口会按当前意图加载对应状态机。
## dashboard.html 双向玩法

渲染后的页面不是静态报告：

- **知识图谱**：点击或悬停方向、五维习惯、个人规则、Agent 与环境卡点，查看一跳关联路径和高杠杆建议。
- **相关性分析**：至少 3 次复盘快照后显示实测 Pearson 相关系数与样本数；不足时显示先验结构传导。
- **生长面板**：新增个人规则、切换 `active` / `paused` / `graduated` 状态，图谱与规则包实时更新。
- **画像编辑**：微调专业、方向、常用 Agent 与五维习惯自评。
- **导出与复制**：下载 `user_profile.json`，复制 `AGENTS.md` / `CLAUDE.md` / `.cursorrules`、Win/Mac 建目录命令与 3 行跨天交接单。
- **安全复制降级**：剪贴板不可用时会尝试离屏文本框，仍失败则展开文本供手动 Ctrl+C。
- **学情会话复盘**：一次记录一段真实经历，自动沉淀 `learning_events`、复盘快照与里程碑；不替用户编经历。
- **毕业去向规划**：确认就业/考研考公/未定与材料后，生成 30/60/90 天里程碑模板；时间与优先级保持待确认。
- **Claude 斜杠入口**：安装后使用 `/tell-you`；其他 Agent 可映射 `commands/tell-you.md`。
- **本地会话导入**：`scripts/distill_conversation.py` 从 txt/json/jsonl 提取用户消息，生成学情简报与待确认事件；不会上传记录。

## 环境

- Python 3.9+，仅使用标准库；Windows 可直接运行 `py`。
- 建议把 Skill 安装在 Agent 的技能目录，把 `user_profile.json` 与 `dashboard.html` 放在实际学习或项目工作区。
- 个人画像与页面是用户数据，默认不提交版本库；跨 Agent 只分享经过确认的学习偏好，不附带密钥、令牌或完整聊天记录。

## 手动渲染与校验

`<skill-root>` 是本 Skill 所在目录，`<workspace>` 是用户工作区。模板始终相对脚本位置解析，因此可从任意当前目录运行。

Windows：

```powershell
py -B "<skill-root>/scripts/validate_skill.py"
py -B "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/validate_skill.py"
python3 -B "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

没有个人画像时，可先用示例预览：

```powershell
py -B "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/undergrad_cs_profile.json" --out "<workspace>/preview_undergrad.html"
py -B "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/grad_research_profile.json" --out "<workspace>/preview_grad.html"
py -B "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/career_launch_profile.json" --out "<workspace>/preview_career.html"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/undergrad_cs_profile.json" --out "<workspace>/preview_undergrad.html"
python3 -B "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/grad_research_profile.json" --out "<workspace>/preview_grad.html"
python3 -B "<skill-root>/scripts/render_dashboard.py" --profile "<skill-root>/examples/career_launch_profile.json" --out "<workspace>/preview_career.html"
```

渲染器在写入前严格校验画像；缺少必填字段、habits 分数非法或存在未知键时返回非 0，不生成坏页。安装器测试只使用临时 `--home` 与 `--workspace`，不会污染真实用户目录。

导入本地会话并生成简报：

```powershell
py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"
```

macOS / Linux 将 `py` 换成 `python3`。脚本生成 `learning_brief.md` 与 `learning_event_draft.json`，不会修改画像；用户确认平台、Agent、截止日与证据后，再由宿主 Agent 合并。正式写入前请核对 `docs/tell-you-command.md` 与 `references/review_playbook.md` 的隐私和证据边界。
