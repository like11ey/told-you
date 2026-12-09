<div align="center">

# Told You · 你的随身 AI 使用教练

**让不会用 AI 的人越用越会用、越用越好，靠 AI 做成自己想做的事情和工作。**
**纯跨 Agent Skill，零前端依赖，涵盖大学生、研究者、职场新人与自学者。**

[![License: MIT](https://img.shields.io/badge/License-MIT-18181B.svg)](LICENSE)
[![Python 3.9+ Optional](https://img.shields.io/badge/Python-3.9%2B%20Optional-2563EB.svg)](https://www.python.org/)
[![Skill](https://img.shields.io/badge/Agent%20Skill-v0.6.0-D97757.svg)](SKILL.md)

</div>

![Told You 你的随身 AI 使用教练](assets/hero-banner.png)

---

## 一键安装

### 方式 A：一条命令安装 Skill 本体

需要 Node.js 18+：

```bash
npx skills add like11ey/told-you
```

`npx skills` 安装 Skill 本体；若需要在 Claude Code 中启用 `/told-you` 斜杠补全，请使用方式 B。

### 方式 B：直接复制给任意 AI Agent

把下面整段发给 Claude Code、Cursor、Codex、Antigravity、Pi 或 WorkBuddy。它会自动克隆到临时目录、仅安装轻量运行态文件（<200 KB，原子替换防半安装）并自动清理临时目录：

```text
请安装 Told You Skill：

1. 将 https://github.com/like11ey/told-you.git 克隆到一个新的临时目录 <temp-repo>。
2. 先检查 <temp-repo>/scripts/install_skill.py 是否存在，并阅读 README.md 的安装说明。
3. 运行 <temp-repo>/scripts/install_skill.py --target auto --mode copy；若 auto 未找到目标，再根据当前 Agent 显式指定 claude、cursor、codex、antigravity、pi 或 workbuddy。
4. 安装完成后删除临时克隆目录，并告诉我安装到了哪个目录。
5. 不要读取或修改我其他目录中的画像、密钥或会话文件。
```

Windows 使用 `py -B "<temp-repo>/scripts/install_skill.py" ...`；macOS / Linux 使用 `python3 -B "<temp-repo>/scripts/install_skill.py" ...`。

> **零门槛提示**：
> - 只有 Claude Code 使用 `/told-you` 斜杠补全；在 Cursor / Codex / Antigravity / Pi / WorkBuddy 中，**直接用大白话描述你的问题或输入 `/told-you ...` 效果完全一样**。
> - 本机没有安装 Python 也没关系——Skill 会自动降级为纯 Markdown 对话引导与手工交接单，绝不报错阻塞。

---

## 第一次用？先赢第一仗（Quick-Win First）

不用先填一大堆问卷表！直接把你眼前最头疼的一件事丢给它：

```text
AI 帮我写的周报太水了，还老自己编数字，教我怎么把要求说清楚再重写一版
我零代码想用 AI 做一个整理 Excel 报表的自动化小工具，不知道怎么开始
为什么我开最高思考档做这道题还是很慢又容易错？帮我选对模型和思考深度
聊了 20 轮已经跑偏了，帮我冻结现状并整理成跨天交接单，换新窗口继续
复盘一下今天，把我刚才纠正 AI 的坑提炼成以后自动生效的规则
```

Told You 会先用 2–3 句人话复述对齐目标，帮你把眼前这件事真正做好、亲眼看到“改前 vs 改后”的差距，最后才轻问一句“要不要顺手把最管用的 1–2 条偏好记进本地档案”。

---

## 五层正交架构

![Told You 五层正交架构](assets/arch-three-experts.png)

| 层 | 组成 | 职责 |
|---|---|---|
| 统一入口 | `/told-you` 或大白话 | 判断当前阶段，按需懒加载，不塞爆上下文窗口 |
| 三位正交专家 | Diagnoser · Copilot · Evolver | 开始前轻量诊断、做事中先赢第一仗与护航、做完后纠偏复盘与进化 |
| 六大能力包 | 认知建构、结构表达、学术调研、零代码构建、生涯跃迁、知识工作流 | 覆盖学习、写作汇报、科研、零代码构建、求职转行与知识整理，每次最多挂载一份 |
| 确定性脚本 | `scan_workspace.py`、`profile_ops.py`、`distill_conversation.py`、`profile_contract.py`、`install_skill.py` | 扫描、建档、纠偏蒸馏、合并校验、规则导出与安装，纯 Python 标准库零第三方依赖 |
| 冷热上下文 | `active_handoff.md`（≤12 行）+ `user_profile.json` / `learning_brief.md` / `launch_plan.md` | 10 秒跨窗口续接不断片，个人档案全程留存本地 |

---

## 目标驱动与自进化引擎

![Told You 自进化闭环](assets/evolution-loop.png)

### 目标驱动四心法 + Fresh-Eye Check

1. **先复述**：动手前先确认 AI 真的懂了你的终局目标，再开工。
2. **教专业词**：词穷说“再专业点”时，把行话翻译成人话选项让你点选。
3. **重目标**：钉死结果与底线，把执行路径放手给 AI，不写冗长微管理步骤。
4. **拿证据**：交付前做陌生人视角自检（Fresh-Eye Check），所有结论拿文件、命令输出或一手链接验真。

### 从每一次纠偏里长出你的个人规则

复盘时，`distill_conversation.py` 会自动扫描你纠正 AI 的瞬间（如“太水了 / 别编数字 / 别改原文件 / 跑偏了”），生成 `confidence: 0.3` 候选规则：

- `0.3`：初次观察，先记草稿，不打扰日常提示词；
- `0.6`：第二次重复出现，提醒确认；
- `0.9`：你明确确认固化，由 `profile_ops.py export-rules` 确定性导出到 `AGENTS.md` / `CLAUDE.md` / `.cursorrules`；
- `graduated`：某习惯连续 3 次复盘稳定 ≥4 分时，由 `profile_ops.py check-graduation` 提示自动毕业，退出日常提醒防臃肿。

### 从 L1 到 L3，长出你自己的专属 Skill

- **L1 Starter**：用三段式指令与合理模型档位赢下真实任务；
- **L2 Builder**：把反复有效的避坑经验沉淀为高置信个人规则；
- **L3 Architect**：把高频工作流孵化成只属于你的个人 Skill；换方向（作业 → 科研 → 求职 → 职场）时习惯与规则绝不归零。

---

## 手动安装

克隆仓库到 `<temp-repo>`，按当前 Agent 执行（Windows 用 `py -B`，macOS / Linux 用 `python3 -B`）：

| Agent | 命令 |
|---|---|
| 自动探测 | `python3 -B "<temp-repo>/scripts/install_skill.py" --target auto --mode copy` |
| Claude Code | `python3 -B "<temp-repo>/scripts/install_skill.py" --target claude --mode copy` |
| Cursor | `python3 -B "<temp-repo>/scripts/install_skill.py" --target cursor --mode copy` |
| Codex | `python3 -B "<temp-repo>/scripts/install_skill.py" --target codex --mode copy` |
| Antigravity | `python3 -B "<temp-repo>/scripts/install_skill.py" --target antigravity --mode copy` |
| Pi | `python3 -B "<temp-repo>/scripts/install_skill.py" --target pi --mode copy` |
| WorkBuddy | `python3 -B "<temp-repo>/scripts/install_skill.py" --target workbuddy --mode copy` |

更新已有安装加 `--force`（支持 `--mode copy | junction | symlink`）；安装器仅拷贝运行必需目录（不把宣传图与测试集塞进 Agent 目录），采用临时目录原子换入并保留用户个人数据。

---

## 确定性终端工作流

所有命令均将 `<skill-root>` 与 `<workspace>` 替换为绝对路径（macOS / Linux 将 `py -B` 换为 `python3 -B`）：

```powershell
# 1. 只读扫描工作区（不递归、不扫 .git）
py -B "<skill-root>/scripts/scan_workspace.py" --workspace "<workspace>" --json

# 2. 一键初始化合法画像与 ≤12 行交接单（支持 undergrad/master/phd/professional/self_learner）
py -B "<skill-root>/scripts/profile_ops.py" init --out "<workspace>/user_profile.json" --handoff "<workspace>/active_handoff.md" --stage professional --major "产品运营" --primary-track writing

# 3. 蒸馏会话记录与用户纠偏瞬间（只产草稿，不静默改画像）
py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"

# 4. 用户确认后确定性合并草稿、检测可毕业规则、导出高置信规则并校验画像
py -B "<skill-root>/scripts/profile_ops.py" merge-draft --profile "<workspace>/user_profile.json" --draft "<workspace>/learning_event_draft.json" --confirm-rules
py -B "<skill-root>/scripts/profile_ops.py" check-graduation --profile "<workspace>/user_profile.json" --json
py -B "<skill-root>/scripts/profile_ops.py" export-rules --profile "<workspace>/user_profile.json"
py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"

# 5. 全仓端到端自检
py -B "<skill-root>/scripts/validate_skill.py"
```

---

## 关键文件

| 路径 | 作用 |
|---|---|
| `SKILL.md` | 总控路由、Quick-Win 原则、Paraphrase Gate 与无 Python 降级护栏 |
| `experts/` | 三位正交专家（`diagnoser.md` / `copilot.md` / `evolver.md`） |
| `references/packs/` | 六大场景能力包与 `_PACK_SPEC.md` 开放扩展契约 |
| `schemas/profile.schema.json` | 兼容高校与职场/自学全阶段的画像与规则契约 |
| `<skill-root>/scripts/profile_ops.py` | 确定性建档、草稿合并、规则导出与毕业检测引擎 |
| `<skill-root>/scripts/profile_contract.py` | 画像 Schema 确定性校验器 |
| `<skill-root>/scripts/scan_workspace.py` | 工作区只读自探 |
| `<skill-root>/scripts/distill_conversation.py` | 会话复盘简报与用户纠偏瞬间提取 |
| `<skill-root>/scripts/install_skill.py` | 轻量运行态原子安装器 |
| `commands/told-you.md` | Claude Code `/told-you` 斜杠命令入口 |
| `templates/active_handoff.template.md` | 唯一冷热上下文交接模板（硬限 ≤12 行） |

## 隐私与边界

- 所有脚本仅使用 Python 标准库在本机运行，不上传任何画像、会话或目录内容。
- 导入会话前请删除密码、令牌、私钥与个人身份信息；画像仅记录脱敏后的学习与工作事实。
- 安装器默认排除 `.git`、缓存、密钥与所有个人运行期产物（`user_profile.json`、`active_handoff.md`、`learning_brief.md`、`launch_plan.md`、`learning_event_draft.json`、`.env*`、`*.pem`、`*.key`、`secrets*`、`credentials*`）。
- 绝不编造论文、DOI、业务指标或岗位要求；离线时显式标注离线基线或待核实。

## License

[MIT](LICENSE) · Copyright (c) 2026 like11ey
