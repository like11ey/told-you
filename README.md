<div align="center">

# Told You

### 面向 0 代码经验人群的智能 AI 使用教练

不用懂代码、不用背提示词公式。它帮你**选对模型、调对思考深度、整理目录、接上跨天会话、把模糊提问说清楚**，并随着你的使用不断生长。

[![MIT](https://img.shields.io/badge/License-MIT-18181b?style=flat-square)](#)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-2563eb?style=flat-square)](#)
[![Zero Dependencies](https://img.shields.io/badge/Zero-Dependencies-15803d?style=flat-square)](#)
[![Cross-Agent](https://img.shields.io/badge/Cross--Agent-d97757?style=flat-square)](#)
[![v0.4.0](https://img.shields.io/badge/v0.4.0-18181b?style=flat-square)](#)

**[🚀 打开在线交互 Demo](https://like11ey.github.io/told-you/)** · [GitHub 仓库](https://github.com/like11ey/told-you) · [安装说明](#-一键让你的-ai-agent-自动安装)

</div>

---

## 它解决什么？

刚装上 AI Agent 的前五天，大多数人都会遇到这 5 个翻车场景：

| 没有 Told You | 装上 Told You 后 |
|---|---|
| 不知道什么任务该用哪个模型，一律开最高档 | 按任务给出「轻量速答 / 均衡主力 / 深度推理」建议，并解释为什么 |
| 思考深度只会开或关，输出不是太浅就是太慢 | 把任务拆成问题复杂度、材料质量、验收标准，再映射思考深度 |
| PDF、代码、截图、成品全堆在桌面或同一目录 | 自动生成适合本科作业、PPT 写作或科研项目的目录规范 |
| 新开会话就失忆，旧会话又被无关内容污染 | 生成 3 行跨天交接单，明确已完成、待验证与下一步 |
| 只会说“帮我写一下”，然后反复返工 | 用轻量追问把模糊需求改成目标、材料、约束、验收齐全的指令 |


Told You 把日常复盘与规则沉淀放在同一条闭环里：先记录真实学习经历，再提炼可复用规则；模糊指令改写也只是补齐目标、材料、约束与验收，不要求你背模板。
Told You 不是替你写作业的枪手，而是一位站在旁边的教练：**先看真实环境，再一次只问一组问题，把方法逐步变成你的习惯。**

---

## ⚡ 一键让你的 AI Agent 自动安装

把下面这段口令直接复制给你正在使用的 Agent。它已经自带完整 GitHub 地址，不需要你懂代码，也不需要自己找安装目录：

```text
请帮我安装 Told You 技能（GitHub 地址：https://github.com/like11ey/told-you.git）。请先识别你当前运行的 Agent 类型与技能目录，将该仓库克隆到本地临时目录并进入该临时仓库；Windows 运行 py -B <temp-repo>/scripts/install_skill.py --target auto --mode copy（macOS/Linux 用 python3 -B）完成安装（若目标已存在请先问我是否加 --force 更新；若 auto 未识别请列出可选 Agent 让我选），最后运行 py -B <skill-root>/scripts/validate_skill.py（macOS/Linux 用 python3 -B）确认安装成功并提醒我新开对话输入 /told-you 开始使用。
```

已安装 Node.js 的用户，也可以直接用 Vercel Labs Skills CLI：

```bash
npx skills add like11ey/told-you
```

> 这条命令安装 Skill 本体，不会替你安装 Claude Code 的 `/told-you` 命令文件。若要在 Claude Code 使用斜杠命令，请再运行上面的 `install_skill.py`；其他 Agent 可直接用自然语言唤起。

命令文件安装完成后，**只需打 `/told-you`，剩下的交给它判断。**

---

## 30 秒开始用

### 1. 打开 Agent，输入 `/told-you`

- 没有画像：自动启动「环境自探 + 轻量首次建档」。
- 已有画像：先判断当前会话是否值得复盘、是否有规则可以毕业，再给出现状与推荐选项。
- 也兼容 `/told you`。
- 明确要求改指令、任务护航或复盘：即使没有画像，也直接进入 copilot / evolver；首次建档是可选后续，不阻塞当前请求。

### 2. 直接说一句大白话

你不需要记任何子命令。下面这些话都可以直接发：

```text
/told-you 我是零基础大学生，帮我看看该怎么用 AI 做作业
/told-you 这个模型适合我吗？我需要想深一点还是快点给我答案
/told-you 我的文件太乱了，帮我整理成能跨天继续的目录
/told-you 这句话帮我改清楚：帮我做个复杂网络韧性分析
/told-you 我准备就业，帮我做一个 90 天毕业去向规划
```

### 3. 让它长起来

每次真实学习会话后，输入 `/told-you` 让它复盘。Told You 会更新五维习惯、个人规则与里程碑；稳定掌握的基础规则会自动建议「毕业」，退出跨 Agent 规则包，避免规则越积越多。

---

## 高清演示

### 知识图谱：找到真正的卡点

![知识图谱高亮与 Pearson 相关性](assets/demo-graph-highlight.png)

点击任意习惯节点，查看它与模型选择、目录卫生、会话上下文和指令清晰度的一跳关联。复盘快照不足 3 次时显示先验结构传导；达到 3 次后展示实测 Pearson 相关性。

### 模糊指令：改前 vs 改后

![模糊指令红绿 Diff](assets/demo-prompt-diff.png)

不背提示词公式，也能看懂「目标、材料、约束、验收」四个关键缺口。

### 生长规则库：规则会毕业，画像不臃肿

![生长规则与里程碑](assets/demo-growth-rules.png)

规则卡、个人知识图谱与 `AGENTS.md` 导出实时联动；连续 3 次复盘稳定在 4 分以上的基础规则，会出现克制的「建议毕业」按钮。

规则默认带 `confidence`（0–1）。跨 Agent 规则包只导出 **active 且置信度未标注或 ≥0.7** 的规则；用户明确确认的低置信规则仍会导出，低置信且仅由教练推断的规则留在画像中、不进入 `AGENTS.md` / `CLAUDE.md` / `.cursorrules`。手动新增规则默认是 `user_confirmed + confidence: 0.9`，旧画像没有置信度时保持兼容并继续导出。

### 三专家 × 六能力包

Told You 把教练能力拆成三位互不越权的专家，每次只加载一位：

### 五层架构

```mermaid
flowchart LR
    A["/told-you 单入口"] --> B["意图路由"]
    B --> C["3 位正交专家"]
    C --> D["6 大场景能力包"]
    D --> E["脚本 / 画像 / Dashboard"]
```

### 目标驱动四心法

1. **终局目标**：先说清最终交付物、受众与成功样子。
2. **底线约束**：固定材料、权限、禁止事项与风格边界。
3. **证据验真**：用实跑输出、Diff、截图、测试或一手链接验收。
4. **冷启动盲测（Fresh-Eye）**：模拟空白新会话，检查缺失前提与最易猜错点。

- `experts/diagnoser.md`：开始前的环境自探、首次建档、模型与思考深度诊断。
- `experts/copilot.md`：做事中的改指令、术语点拨、跨天交接与任务护航。
- `experts/evolver.md`：做完后的复盘蒸馏、规则置信度与毕业、跃迁、方向切换和毕业规划。

当前专家按场景最多挂载一份 `references/packs/*.md`：学习掌握、写作演示、科研综合、编程构建、学业职业、知识工作流。扩展契约见 `references/packs/_PACK_SPEC.md`。

### 三赛道处方 × 模型与思考矩阵

![三赛道与模型矩阵](assets/demo-tracks-matrix.png)

本科作业讲题、PPT 与文字、学术科研各有处方；模型分档与思考深度按任务映射，不绑死单一厂商。

### 三阶进化：从新手到方向推进

![L1 到 L3 进化对比](assets/demo-evolution-compare.png)

本科 L1 先看先验结构，研一 L2 用真实复盘验证相关性，毕业规划 L3 把目标拆成 30 / 60 / 90 天里程碑。

![Dashboard 预览](assets/dashboard-preview.png)

---

## 进化闭环

```mermaid
flowchart LR
    A[环境自探 + 轻量建档] --> B[日常对话蒸馏与复盘]
    B --> C[证据分级 & 规则毕业]
    C --> D[量化跃迁 L1 → L2 → L3]
    D --> E[方向切换不归零]
    E --> B
    D --> F[孵化个人 Skill 或毕业去向规划]
    F --> B
```

- **L1 → L2**：五维均分 ≥ 3.5 且无低于 3 分项，或至少 3 次复盘且至少有 2 条 `user_confirmed` 规则。
- **L2 → L3**：至少 4 条活跃规则且出现重复工作流，开始孵化个人 Skill，或进入 `L3_launch` 毕业、求职、深造、考公规划。
- **规则毕业**：某习惯最近连续 3 次 `habits_snapshot` 均 ≥ 4 分时，建议把对应基础规则标为 `graduated`，退出 `AGENTS.md` 导出。

---

## 真实 3 轮 Grill-Me 长什么样？

<details>
<summary>展开看一段零基础首次建档对话</summary>

**第 1 轮：先看环境，再确认身份**

> **Told You**：我在 Windows 的 `E:\Projects\english-paper`，根目录有 18 个文件，混放了 6 份 PDF、3 张截图和 2 个 Word 文档，还没有发现 `AGENTS.md`。你是本科生还是研究生？
> A. 本科生（推荐）　B. 研一　C. 研二及以上

**你**：本科生。

**第 2 轮：只问当前最重要的一件事**

> **Told You**：你最近最想先解决哪一个？
> A. 写作业 / 讲题（推荐）　B. 做 PPT 与文字　C. 学术科研

**你**：写作业。

**第 3 轮：把模糊目标补成可验收任务**

> **Told You**：这次作业最终要交什么？
> A. 一份 1500 字课程论文（推荐）　B. 一次 10 分钟课堂展示　C. 其他

**你**：1500 字课程论文。

> **Told You**：已建立 L1 画像。下一步先按「原始材料 / 笔记 / 草稿 / 成品 / 导出」整理目录，并把你的题目、课程要求与已有材料补进一份结构化指令。需要我现在生成吗？

</details>

---

## 日常只需这 4 句

```text
told-you 建档
told-you 复盘
told-you 改指令
told-you 换方向
```

在 Claude Code 等支持斜杠命令的 Agent 中，统一入口是 `/told-you`（兼容 `/told you`）；其他 Agent 可以直接说上面 4 句话，或直接描述你的问题。

---

## 手动安装

### Windows PowerShell

```powershell
git clone https://github.com/like11ey/told-you.git
cd told-you
py -B scripts/install_skill.py --target auto --mode copy
py -B scripts/validate_skill.py
```

### macOS / Linux

```bash
git clone https://github.com/like11ey/told-you.git
cd told-you
python3 -B scripts/install_skill.py --target auto --mode copy
python3 -B scripts/validate_skill.py
```

如果 `--target auto` 没有识别到 Agent，安装器会列出可选目标。已经安装过时，请先确认是否加 `--force` 更新；安装器不会静默覆盖你的自定义命令文件。

支持的 Agent：Claude Code、Antigravity、Cursor、Codex、pi、WorkBuddy。

---

## 在线 Demo

无需安装，直接打开 **[Told You 在线体验](https://like11ey.github.io/told-you/)**：

- 本科 L1：`docs/demo/undergrad.html`
- 研一 L2：`docs/demo/grad.html`
- 毕业规划 L3：`docs/demo/career.html`

Demo 只包含公开示例数据，所有交互都在浏览器本地完成。

---

## 开发者与手动校验

画像使用标准 JSON Schema，渲染器与安装器均为 Python 3.9+ 纯标准库实现。

```powershell
# Windows
py -B "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

```bash
# macOS / Linux
python3 -B "<skill-root>/scripts/render_dashboard.py" --profile "<workspace>/user_profile.json" --out "<workspace>/dashboard.html"
```

关键文件（以下路径均相对仓库根目录；实际执行时使用 `<skill-root>/scripts/...`）：

- `schemas/profile.schema.json`：画像、规则、里程碑与毕业计划契约。
- `scripts/render_dashboard.py`：校验画像并生成零 CDN 单文件 Dashboard。
- `scripts/install_skill.py`：跨 Agent 安装，默认保留目标根目录用户数据。
- `scripts/distill_conversation.py`：把本地会话提取成待确认学习简报，不直接改写画像。
- `commands/told-you.md`：Claude Code `/told-you` 智能入口。
- `docs/told-you-command.md`：跨 Agent 使用说明。
- `scripts/scan_workspace.py`：只读扫描工作区顶层、跳过 `.git`，输出 OS、文件类型分布与画像/交接/规则文件状态。
- `templates/active_handoff.template.md`：不超过 15 行的冷热上下文交接单模板。
- `experts/` 与 `references/packs/`：三专家路由与六份可扩展能力包。
- `references/review_playbook.md`：学情会话复盘的提问边界与证据规范。
- `examples/career_launch_profile.json`：毕业规划 L3 的完整公开示例。

安装器默认排除 `.env*`、`*.pem`、`*.key`、`secrets*`、`credentials*`，避免把本地密钥复制进 Agent 技能目录。

---

<div align="center">

**让 AI 成为你的学习教练，而不是另一个需要学习的工具。**

[GitHub](https://github.com/like11ey/told-you) · [在线 Demo](https://like11ey.github.io/told-you/) · [MIT License](LICENSE)

</div>
