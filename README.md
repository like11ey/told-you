<div align="center">

# Told You · 你的随身 AI 使用教练

**面向大学生、研究者与创作者的纯跨 Agent Skill。零代码、零前端依赖，一个 `/told-you` 入口，解决盲选模型、盲调思考、目录混乱、会话污染与模糊指令五大痛点。**

[![License: MIT](https://img.shields.io/badge/License-MIT-18181B.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-2563EB.svg)](https://www.python.org/)
[![Skill](https://img.shields.io/badge/Agent%20Skill-v0.5.0-D97757.svg)](SKILL.md)

</div>

![Told You 你的随身 AI 使用教练](assets/hero-banner.png)

---

## 一键安装

### 方式 A：一条命令安装 Skill 本体

需要 Node.js 18+：

```bash
npx skills add like11ey/told-you
```

`npx skills` 安装 Skill 文件；Claude Code 的 `/told-you` 斜杠命令仍需通过方式 B 的安装器写入 `commands/`。

### 方式 B：直接复制给任意 AI Agent

把下面整段发给 Claude Code、Cursor、Codex、Antigravity、Pi 或 WorkBuddy。它会自动克隆到临时目录、探测并安装到当前 Agent，不要求你手动记路径：

```text
请安装 Told You Skill：

1. 将 https://github.com/like11ey/told-you.git 克隆到一个新的临时目录 <temp-repo>。
2. 先检查 <temp-repo>/scripts/install_skill.py 是否存在，并阅读 README.md 的安装说明。
3. 运行 <temp-repo>/scripts/install_skill.py --target auto --mode copy；若 auto 未找到目标，再根据当前 Agent 显式指定 claude、cursor、codex、antigravity、pi 或 workbuddy。
4. 安装完成后删除临时克隆目录，并告诉我安装到了哪个目录。
5. 不要读取或修改我其他目录中的画像、密钥或会话文件。
```

Windows 使用 `py -B "<temp-repo>/scripts/install_skill.py" ...`；macOS / Linux 使用 `python3 -B "<temp-repo>/scripts/install_skill.py" ...`。安装器默认保留目标目录里的用户数据，不会覆盖 `user_profile.json`、`active_handoff.md` 等个人产物。

---

## 五层正交架构

![Told You 五层正交架构](assets/arch-three-experts.png)

| 层 | 组成 | 职责 |
|---|---|---|
| 总控 | `/told-you` | 判断意图、控制上下文、只加载当前需要的部分 |
| 三位正交专家 | Diagnoser · Copilot · Evolver | 开始前诊断、做事中护航、做完后复盘进化 |
| 六大能力包 | 求职决策、知识工作流、复杂问题、学术写作、科研方法、创作表达 | 按任务挂载，每次最多一份 |
| 确定性脚本 | `profile_contract.py`、`scan_workspace.py`、`distill_conversation.py`、`validate_skill.py`、`install_skill.py` | 校验、扫描、蒸馏、验收与安装，全部纯 Python 标准库 |
| 冷热上下文 | `user_profile.json`、`active_handoff.md`、`learning_brief.md`、`launch_plan.md` | 热上下文快速恢复，冷档案持续积累 |

你不需要理解这套分层。只要说目标，它会自己判断该请哪位专家、读哪份能力包、运行哪个脚本。

---

## 目标驱动与自进化引擎

![Told You 自进化闭环](assets/evolution-loop.png)

### 目标驱动四心法

1. **先复述**：先确认它理解你的目标，再动手。
2. **教专业词**：把行业黑话翻译成可执行的判断标准。
3. **重目标**：每轮回到你的终局目标，不被局部任务带偏。
4. **拿证据**：结论必须能由文件、链接、测量或可复核事实证明。

每次正式交付前再做一次 **Fresh-Eye Check**：假设自己第一次看到这份产物，能否只看它就判断目标、证据、缺口与下一步？

### 规则不是鸡汤，是逐步毕业的执行约束

`learned_rules` 用 ECC 置信度记录规则成熟度：

- `0.3`：观察中，只作为候选建议；
- `0.7`：高置信，可进入跨会话规则包；
- `0.9`：已固化，稳定进入 `AGENTS.md` / `CLAUDE.md`；
- 用户明确确认的规则可直接导出；`status: graduated` 表示已毕业，不再重复提示。

只有 `active` 且置信度未标注、达到 `0.7` 或经用户确认的规则，才会进入跨 Agent 规则包。低置信候选不会悄悄变成长期约束。

### 从 L1 到 L3，长出你自己的 Skill

- **L1 Starter**：建立画像与第一份交接单；
- **L2 Builder**：用复盘快照验证规则，形成稳定工作流；
- **L3 Architect**：把重复且高价值的方法蒸馏成个人专属 Skill。

方向可以切换，习惯与规则不会归零。系统会保留历史，只调整当前处方与下一步。

---

## 日常高频用法

直接输入 `/told-you`，或粘贴对应的一句话：

```text
/told-you 帮我建立学习画像，先问我最重要的问题
/told-you 把“帮我看看这个作业”改写成能直接交给 AI 的结构化指令
/told-you 复盘今天的对话，提炼规则并更新 user_profile.json 与 active_handoff.md
/told-you 我从科研转向就业，目标工业软件，帮我做 90 天方向切换
/told-you 我准备毕业了，结合求职目标帮我做毕业与能力补齐规划
```

它每次只问一组聚焦问题；没有画像也不会阻塞你明确的改指令、任务护航或复盘请求。

---

## 手动安装

把仓库克隆到 `<temp-repo>`，然后按当前 Agent 选择目标：

| Agent | 命令 |
|---|---|
| 自动探测 | `python3 -B "<temp-repo>/scripts/install_skill.py" --target auto --mode copy` |
| Claude Code | `python3 -B "<temp-repo>/scripts/install_skill.py" --target claude --mode copy` |
| Cursor | `python3 -B "<temp-repo>/scripts/install_skill.py" --target cursor --mode copy` |
| Codex | `python3 -B "<temp-repo>/scripts/install_skill.py" --target codex --mode copy` |
| Antigravity | `python3 -B "<temp-repo>/scripts/install_skill.py" --target antigravity --mode copy` |
| Pi | `python3 -B "<temp-repo>/scripts/install_skill.py" --target pi --mode copy` |
| WorkBuddy | `python3 -B "<temp-repo>/scripts/install_skill.py" --target workbuddy --mode copy` |

Windows 将 `python3` 换成 `py`。也可用 `--mode junction` 或 `--mode symlink` 建立链接；更新已有安装时使用 `--force`，安装器会先重建链接，避免写回源码。

---

## 纯终端工作流

所有命令都把 `<skill-root>` 与 `<workspace>` 替换为绝对路径；脚本只处理本机文件，不上传会话。

### 校验画像

Windows：

```powershell
py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"
```

合法画像输出 `OK`；非法画像把错误写到 `stderr` 并返回非零退出码。

### 扫描工作区

Windows：

```powershell
py -B "<skill-root>/scripts/scan_workspace.py" --workspace "<workspace>" --json
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/scan_workspace.py" --workspace "<workspace>" --json
```

只读扫描顶层文件、扩展名、画像与交接单是否存在，不递归、不跟随符号链接。

### 蒸馏会话

Windows：

```powershell
py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"
```

它只生成简报与待确认事件，不直接改写画像；经用户核对后，再由宿主 Agent 合并。

### 校验整个 Skill

Windows：

```powershell
py -B "<skill-root>/scripts/validate_skill.py"
```

macOS / Linux：

```bash
python3 -B "<skill-root>/scripts/validate_skill.py"
```

---

## 关键文件

| 文件 | 作用 |
|---|---|
| `SKILL.md` | 总控路由、状态机与硬性护栏 |
| `experts/` | 三位正交专家正文 |
| `references/packs/` | 六大场景能力包 |
| `schemas/profile.schema.json` | 画像、规则、里程碑与毕业计划契约 |
| `scripts/profile_contract.py` | 画像 Schema 确定性校验 |
| `scripts/scan_workspace.py` | 工作区只读自探 |
| `scripts/distill_conversation.py` | 本地会话提取 |
| `scripts/install_skill.py` | 跨 Agent 安全安装 |
| `commands/told-you.md` | Claude Code `/told-you` 入口 |
| `templates/active_handoff.template.md` | 不超过 12 行的冷热上下文交接模板 |

## 隐私与边界

- 只导入你愿意保存的会话片段；导入前删除密码、令牌、私钥与个人信息。
- 所有脚本都在本机运行；不会上传画像、会话或工作区内容。
- 安装器默认排除 `.git`、缓存、环境变量、密钥与个人运行期产物：`.env*`、`*.pem`、`*.key`、`secrets*`、`credentials*`、`user_profile.json`、`active_handoff.md`、`*.local.json`；复制安装不会把这些文件带进 Agent 技能目录。
- 不编造论文、DOI、数据或引用；联网不可用时会明确标注离线基线。

## License

[MIT](LICENSE) · Copyright (c) 2026 like11ey
