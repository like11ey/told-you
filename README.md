<div align="center">

# 🧭 Told You

**教普通人、学生、研究者与职场人真正用好 AI 解决问题的跨 Agent 元教练。**

[![License: MIT](https://img.shields.io/badge/License-MIT-18181B?style=flat-square)](LICENSE)
[![Python 3.9+ Optional](https://img.shields.io/badge/Python-3.9%2B%20Optional-2563EB?style=flat-square)](https://www.python.org/)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-v1.1.0-D97757?style=flat-square)](SKILL.md)
[![Works with 6 Agents](https://img.shields.io/badge/Agents-6%20Platforms-10B981?style=flat-square)](#quick-start)
[![GitHub Stars](https://img.shields.io/github/stars/like11ey/told-you?style=flat-square&label=Stars&color=F59E0B)](https://github.com/like11ey/told-you/stargazers)

</div>

## 📑 目录

- [🚀 快速开始](#quick-start)
- [🎯 为什么需要 Told You](#why-told-you)
- [🎛️ 五种协作与教学模式](#modes)
- [🎓 真实场景：Told You 怎么教你用好 AI](#scenarios)
- [🎬 一次完整的真实对话与产物示例](#walkthrough)
- [🏗️ 架构与六门通用元能力](#architecture)
- [🛡️ 职责边界与长任务防跑偏](#boundaries)
- [♻️ 纠偏自进化与双层本地存储](#evolution)
- [💬 日常开场白与急救句](#openers)
- [🔒 我们坚持的底线](#principles)
- [❓ 常见问题](#faq)
- [🛠️ 开发者与进阶参考](#dev-ref)

和 AI 聊了三十轮，它给的稿子还是像万能模板；昨天刚提醒过“缺数据就留空，别编增长率”，今天新开一个窗口它又照编不误；或者任务做到一半换了方向，聊着聊着最初的目标和约束全丢了。

多数时候问题不在模型不够强，而在三件事：需求里的隐含前提没说清，长任务里目标、计划和实际证据混在一起，以及每次纠偏在关掉窗口后没有留下来。**Told You** 是一个面向通用 AI 协作的跨 Agent 教练 Skill（Process-First），专注把“定问题、写承重提示词、管上下文、反幻觉验真、选模型档位、人机分工”这 6 项基本功教给用户。遇到科研、前端这类垂直深活，可以配合你已安装的专业 Skill 一起用；电脑上没装 Python 也能纯对话运行。

<p align="center">
  <img src="assets/told-you-hero.svg" alt="Told You 概览" width="100%">
</p>

---

<a id="quick-start"></a>

## 🚀 快速开始

### 🧩 支持哪些 AI 助手

| 平台 | 触发方式 | 后台脚本与特殊能力 |
|---|---|---|
| 🤖 **Claude Code** | `/told-you` 斜杠补全或自然语言 | 自动安装 `.claude/commands/told-you.md` + 原生插件清单 |
| ⚡ **Codex** | 直接自然语言提问 | 原生 `.codex-plugin/plugin.json` 发现 + 自动调用本地脚本 |
| 🖱️ **Cursor** | 直接自然语言提问 | 工作区规则联动 + 自动调用本地脚本 |
| 🛰️ **Antigravity** | 直接自然语言提问 | 跨端工作区体检 + 全局规则导出 |
| 🧪 **Pi / WorkBuddy** | 直接自然语言提问 | 全标准库脚本支持；无 Python 时自动降级纯对话 |

### 📦 方式 A：直接复制发给你的 AI 助手（推荐）

把下面整段话原封不动粘贴到你的 AI 助手聊天框里发送，等它回复安装路径即可：

```text
请安装 Told You Skill：

1. 将 https://github.com/like11ey/told-you.git 克隆到一个新的临时目录 <temp-repo>。
2. 先检查 <temp-repo>/scripts/install_skill.py 是否存在，并阅读 README.md 的安装说明。
3. 运行 <temp-repo>/scripts/install_skill.py --target auto --mode copy；若 auto 未找到目标，再根据当前 Agent 显式指定 claude、cursor、codex、antigravity、pi 或 workbuddy。
4. 安装完成后删除临时克隆目录，并告诉我安装到了哪个目录。
5. 不要读取或修改我其他目录中的画像、密钥或会话文件。
```

### ⚡ 方式 B：一条命令安装（适合已安装 Node.js 18+）

```bash
npx skills add like11ey/told-you
```

> [!TIP]
> 电脑上没装 Python 也不影响使用，Told You 会自动切换为纯对话模式；若需要 Claude Code 的 `/told-you` 斜杠命令自动补全，推荐用方式 A。

### 🔄 如何更新到最新版

更新时会自动保留你本机的 `~/.told-you/profile.json` 和工作区 `active_handoff.md`，不用担心规则丢失：

- **最省事（已装过 Told You）**：直接在新窗口对 AI 发一句 `更新 told-you`，它会自动拉取最新版本并汇报更新前后的版本号；如果旧版尚未内置这句口令，复制下面这句发给 AI 即可：

```text
请把 Told You 更新到最新版：克隆 https://github.com/like11ey/told-you.git 到新的临时目录 <temp-repo>，运行 <temp-repo>/scripts/install_skill.py --target auto --mode copy --force --skip-links，完成后删除临时目录并告诉我更新后的版本号（如检测到软链/Junction 安装则保留链接并提醒我去原仓库 git pull）。
```

- **用 `npx skills` 安装的用户**：重新执行一次 `npx skills add like11ey/told-you`。
- **本地留了仓库副本的用户**：在仓库目录用 `--mode junction`（Windows）或 `--mode symlink`（macOS / Linux）绑定一次，以后只需 `git pull` 即可同步全部 Agent 目录。

### ✅ 怎么确认已经生效

新开一个聊天窗口，发一句：

```text
怎么用 told-you？我第一次装，先别帮我干活。
```

如果它进入纯求助模式，简短告诉你用法并递给你一句可直接复制的开场白（且没有自作主张改动任何文件），说明已经安装成功。

### 💬 装好后直接试这 5 句

```text
我想做【某件事】，先别动手，逐题拷问我把盲区和取舍想透。
帮我改写这段提示词，让每个词都承重，只给改写版和 1 句理由。
开启随行教练，正常干活，每次结尾附 1 行教练笔记就行。
教我练手这次任务，你先搭 80% 骨架，最关键那 1 步留给我填。
我授权你只读扫描我最近 7 天的本地对话记录，出一份协作体检单。
```

---

<a id="why-told-you"></a>

## 🎯 为什么需要 Told You

| 😵 你遇到的困境 | 🧭 Told You 如何回应 |
|---|---|
| 需求还很模糊，AI 直接猜着写出一堆废稿 | 四阶段提问感知 + 逐题剥洋葱：探索期轻推不苛求，交付期每次只问最关键的 1 个分叉，并给出带代价的推荐 |
| 自己词穷，不知道业内行家怎么提问、怎么验收 | 承重词提示词：只给 1 段可直接复制的提示词，外加 1 句话说明改了哪里、为什么能少返工 |
| 平时忙着干活懒得开教练，用完就忘 | 随行微教练（Observe）+ 学徒交棒（Your Turn）：不打断干活，只在末尾附 1 行 `💡 教练笔记`，或留关键 1 步由你练手 |
| 聊太长跑偏、换个窗口就从零重新解释 | 当前任务用 ≤12 行 `active_handoff.md` 作**跨窗口/跨工具断点书签**直接续上；全局 `~/.told-you/profile.json` 仅作可选跨端规则源头（单端直接融入原生记忆） |
| 长任务改着改着忘了原目标，或光说“改好了”没证据 | 把目标、当前路线和下一步分开管理，产出区分 `proposed` / `executed` / `verified` 三态，连续两轮无新进展即止损 |
| 需求已经很清楚，却被反复追问拖慢节奏 | 清晰度 × 风险快车道：三要素齐备且低风险可逆时，1 句复述直接开工，不来回追问 |
| 不知道自己过去一周用 AI 卡在哪、总在重复纠正什么 | 授权 7 天回溯体检（Lookback）：经你明确同意后本机只读扫描历史会话，产出《7 天 AI 协作体检单》，聚焦下周最该改的 1 个习惯 |

### 🌱 我们珍视什么

- 🥇 **先赢第一仗，不先逼人填表。** 第一次用不需要先做问卷画像（Quick-Win First）。你带着具体任务来，先帮你拿到直接能用的结果，做完再轻问一句要不要记下管用的习惯。
- 🪞 **坦诚高于顺从。** 如果你的前提自相矛盾，或者用高推理档去改标点，Told You 会直接说“不”并讲明代价，不顺着错误前提硬润色。
- 🧱 **结构防错胜过堆文字。** 能靠只读 `01_raw/` 目录或校验脚本挡住的错误，不靠堆几十行文字规则去祈祷 AI 记住。
- 📌 **目标与证据可追溯。** 计划了、执行了、实测验真了是三件不同的事；没拿真实文件或命令输出验过，就不算交付完成。
- 🎓 **把能力留在你身上。** AI 不只替你把活干完，还会在一次次协作里让你学会自己定标准、辨真假、控上下文。

---

<a id="modes"></a>

## 🎛️ 五种协作与教学模式

![五种协作与教学模式](assets/told-you-modes.svg)

下面这张决策图展示你发来一句话后，Told You 内部怎么经过三道门禁、选择快车道或拷问，并最终交卷与沉淀：

![Told You 完整工作逻辑决策图](assets/told-you-logic-flow.svg)

Told You 会按你当前的**提问阶段（探索 / 交付 / 验真 / 沉淀）**、**需求清晰度**和**学习意愿**切换协作方式：

| 模式 | 什么时候触发 | AI 会怎么做 | 最适合谁 |
|---|---|---|---|
| 🆘 **纯求助模式** | 问“怎么用 / 装好没 / 选哪个” | 简短答用法，并给 1 句可复制提问，不擅自开工 | 初次安装确认、找急救句 |
| ⚡ **清晰度 × 风险快车道** | 目标/底线/验收齐备且低风险可逆 | 1 句简短复述后直接开工，不再反复确认 | 已经想清楚的高熟练度用户 |
| 🧅 **逐题剥洋葱拷问** | 需求含糊、前提矛盾或高风险改动 | 每次只问最关键的 1 题，给出带代价推荐再进复述门禁 | 重要汇报、复杂方案、架构改造 |
| 💡 **随行微教练（Observe）** | 说“开启随行教练” | 不打断主任务交付，仅在最终回复末尾附 1 行 `💡 教练笔记` | 忙着干活又想顺手改习惯的人 |
| ✍️ **学徒交棒（Your Turn）** | 说“教我练手 / 别全包圆” | AI 先搭 80% 骨架，留最关键 1 个判断空位让你填完再点评 | 想摆脱依赖、真正学会用 AI 的人 |

### 💡 随行微教练（Observe）长什么样

> **你**：帮我把 `raw/sales.csv` 按华东和华南汇总成一张对比表，缺的月份直接写待补。
>
> **AI**：*（正常完成读取与汇总表交付，末尾只附 1 行：）*
>
> `💡 教练笔记：你这句同时给了原文件路径和“缺值写待补”的底线，直接省掉两轮返工；下次再补一句“输出不超过 10 行结论”会更精准。`

### ✍️ 学徒交棒（Your Turn）长什么样

> **你**：教我练手写一个自动清理下载目录旧安装包的 Python 脚本，别全包圆。
>
> **AI**：我已经搭好只读扫描和打印待删清单的骨架，现在把最关键的安全闸门留给你定：
>
> **`[Your Turn]`**：在真正执行删除前，你打算用哪 1 条硬条件防止误删刚下载的工作文件？（提示：按扩展名、天数还是先干跑确认？写 1 句话就行）
>
> **你**：只匹配 `.exe` 和 `.msi`，且必须超过 30 天未修改，先打印清单等我确认再删。
>
> **AI**：`✓ 点评：条件很扎实——白名单扩展名 + 时间窗口 + 干跑确认三层保险，直接补进脚本并实测给你看。`

---

<a id="scenarios"></a>

## 🎓 真实场景：Told You 怎么教你用好 AI

Told You 尽量把**行家的提问思路、防编造底线和验收方法**放在你每次真实干活的过程中演示，而不是让你先去背提示词模板：

### 📊 场景 1 · 职场汇报与方案（别让 AI 写万能套话和假数字）
- **常见原问法**：“帮我把这份周报改得专业一点，突出亮点。”
- **Told You 怎么教你**：先追问“老板看完最需要拍板的唯一决定是什么”，把流水账改成决策摘要；遇到缺失的环比基线，强制标成“待补基线”，不让 AI 顺手编数字。
- **你带走的能力**：学会用「唯一决策 + 一手材料 + 不编缺失项」下指令，而不只是喊“写专业点”。

![真实场景 1：职场周报改稿对比](assets/told-you-scene-workplace.svg)

### 🔬 场景 2 · 科研读论文与写综述（绝不编文献和 DOI）
- **常见原问法**：“总结一下这个领域的最新进展，列 10 篇顶会论文和对比。”
- **Told You 怎么教你**：先提醒你“能联网时必须回真实一手 URL / DOI，无法联网直接标明离线学科基线”；同时把模型切换到深度推理档 + 高思考深度来做机制对比矩阵，避免用轻量档凭记忆编造引用。
- **你带走的能力**：分清什么时候该切深度模型、什么时候必须给一手原文，避免出现虚假引用。

### 📚 场景 3 · 大学生与自学啃难题（把 AI 当私教，而不是抄答案机器）
- **常见原问法**：“直接把这道算法题 / 推导题的完整答案写给我。”
- **Told You 怎么教你**：不直接代交成品，先让你用两句话复述自己卡在哪一步，只给最小提示和检查点；如果你觉得术语太绕，回一句“说人话”，它会立刻换成大白话重讲。
- **你带走的能力**：把 AI 当成追问提示的教练，自己把解法走通，而不是只管复制粘贴。

![真实场景 2 & 3：科研防编文献与学徒交棒](assets/told-you-scene-research-study.svg)

### 🗂️ 场景 4 · 零代码做小工具与多文件处理（防止越改越乱、误覆盖原文件）
- **常见原问法**：“帮我写个脚本整理桌面上的 50 份表格，改了 30 轮怎么越改越坏？”
- **Told You 怎么教你**：先只读扫描目录，建议把原始表放进只读 `01_raw/` 防覆盖；每次只推一个最小可验收动作并要求拿到真实运行输出（`verified`）；聊长了立刻刷新 ≤12 行的 `active_handoff.md` 换新窗口续接。
- **你带走的能力**：学会用目录结构防错、用小步实测验收和短交接单管住长任务，不在一个已经跑偏的窗口里死磕。

### ⚙️ 场景 5 · 高阶用户日常提效（有约束时直通，纠偏跨项目复用）
- **常见原问法**：“目标文件、底线和验收命令我都写全了，别每次改个小地方还反问我两轮。”
- **Told You 怎么教你**：触发清晰度 × 风险快车道。三要素齐备且低风险可逆时，1 句极简复述后直接开工；你在对话中随口纠正的习惯，会通过 `record-reflection` 存入全局 `~/.told-you/profile.json`，换到下一个项目继续生效。
- **你带走的能力**：既不拖慢日常节奏，也能把改过的习惯跨项目留下来。

![真实场景 4 & 5：随行笔记、12 行交接与 7 天体检](assets/told-you-scene-longtask-lookback.svg)

---

<a id="walkthrough"></a>

## 🎬 一次完整的真实对话与产物示例

![一次完整协作的 6 步闭环](assets/told-you-workflow.svg)

下面用最常见的“把一份很水的周报改好”演示从第 1 分钟到第 2 周的完整用法。你不需要背任何命令，按正常聊天的节奏回它就行。

### 第 1 幕：直接丢任务，它会先逐题拷问关键分叉

> **你**：AI 帮我写的周报太水了，老板看完总说没重点。帮我按这份原始数据重做一版，顺便教我以后怎么问。
>
> **Told You**：我看过你的材料了，动手前先对齐最关键的一个问题。你这份周报里既写了 6 项常规进度，又想让老板批准下周加人——**老板看完最需要拍板的唯一决定到底是哪个？**
> 我建议把整篇改成围绕“为什么必须加人”的一页决策摘要，常规进度折成底部 3 行附表。代价是工作量看起来没那么满，但通过率高得多。如果老板更看重过程留痕，再选全量流水版。你选哪个？
>
> **你**：按推荐的来。
>
> **Told You**：第二个分叉：原始表里缺了上周的转化率基线。如果硬写环比增长，AI 只能编数字。你是补发原表，还是把这一项显式标成“待补基线”？建议先标待补，绝不编数据。
>
> **你**：标待补，开干吧。

### 第 2 幕：拿到结果的同时，顺手学会怎么问得更深

它会先用 2–3 句复述“最终交付物 / 不能碰的底线 / 怎么验真”，交付成稿后给出真实核对清单（明确标注哪些已 `verified` 核验、哪些待补），并附带一段**提深后的三段式提问模板**和 **1 句话点破改了哪里**。如果它哪句话太抽象，回一句 **“说人话”**，它会立刻去掉术语重说一遍。

### 第 3 幕：聊太长跑偏了，或明天换窗口继续（真实产物示例 A）

> **你**：今天先到这，帮我整理一份交接单，明天我在新窗口继续写月度复盘。

Told You 会在当前文件夹里写一份不超过 12 行的 `active_handoff.md`：

```text
# Active Handoff
目标与边界：完成 Q4 增员决策版周报；只用 01_raw/ 原表，绝不编造缺失环比
当前路线与状态：已对齐唯一决策并出初稿；executed（待补上周转化率基线后终验）
最后证据：04_outputs/2026-12-09_weekly_v02.md 已写入，3 项数字已回原表核对
未决问题：缺少上周转化率基线（已标待补）
下一步：拿到转化率原表后替换待补项并做最终核验
负责人与截止：我；2026-12-10 10:00
禁止事项：不得覆盖 01_raw/ 原表；不得擅自删除过程稿
冷上下文：~/.told-you/profile.json；能力模块 references/packs/prompt-sharpening.md
恢复检查：新窗口先读本文件与 04_outputs/2026-12-09_weekly_v02.md，确认基线是否到齐
安全边界：不含公司内部凭证与客户隐私明细
最近更新：2026-12-09 18:10 +0800
```

第二天新开窗口，只要说 **“读一下 active_handoff.md，接着昨天做”**，就能直接续上。

### 第 4 幕：做完后复盘，或授权做一次 7 天体检（真实产物示例 B）

> **你**：我授权你只读扫描我最近 7 天的本地 AI 对话，给我出一份协作体检单。

授权后，`lookback_sessions.py --auto --consent --days 7` 只在你的电脑本地读取并脱敏密钥，输出一份《7 天 AI 协作体检单》：

```markdown
# Told You 最近 7 天 AI 协作体检单

- 扫描会话文件：14 份（有效用户对话 14 份）
- 分析用户提问：68 条（仅本地读取与脱敏，零上传）
- 阶段分布：探索 19 · 交付 36 · 验真 9 · 沉淀 4
- 纠偏/返工信号：11 次（纠偏率 16.2%）

## 最常卡住的 2 个习惯
- **提示词清晰度与验收标准**（`prompt_clarity`）：命中 7 次
- **上下文隔离与交接习惯**（`session_context`）：命中 4 次

## 下周最值得先改掉的 1 个习惯
- **提示词清晰度与验收标准**（`prompt_clarity`）：发任务前先写清「最终给谁看 + 不能编哪项数据 + 拿什么验真」。
```

确认其中管用的约束后，通过 `record-reflection` 写入全局 `~/.told-you/profile.json`，下次换任何项目都自动生效。

---

<a id="architecture"></a>

## 🏗️ 架构与六门通用元能力

![Told You 五层正交架构](assets/told-you-architecture.svg)

Told You 把一个笨重的大提示词拆成五层，每次对话只加载当前真正需要的那一块：

| 层 | 组成 | 职责 |
|---|---|---|
| 🚦 入口与路由 | `SKILL.md`（`<105` 行） | Process-First 元教练路由、四阶段感知、随行/学徒开关与快车道 |
| 🧠 三位正交专家 | Diagnoser · Copilot · Evolver | 开始前体检建档、做事中伴学护航与防跑偏、做完后 7 天回溯与规则进化 |
| 🧰 六门通用元能力 | 问题界定、承重提示词、上下文交接、反幻觉验真、模型与快车道、人机分工 | 跨行业通用 AI 协作基本功，每次最多挂载一份；深水区配合外部垂直 Skill |
| ⚙️ 确定性脚本 | `scan_workspace.py`、`profile_ops.py`、`profile_contract.py`、`lookback_sessions.py` | 承担目录体检、全局建档与 `record-reflection`、Schema v2.0 校验与授权 7 天历史体检，仅用 Python 标准库 |
| 💾 双层本地存储 | 可选全局 `~/.told-you/profile.json` + 项目级断点书签 `active_handoff.md`（≤12 行） | 单端用户可直接用原生记忆；跨端用户按需启用全局档案，项目热书签专管眼前任务断点 |

> [!NOTE]
> **Process-First 元技能定位**：Told You 专注把“怎么问、怎么拆、怎么管上下文、怎么验真”讲透；遇到科研精读、前端设计等深水区垂直活时，会配合你已安装的专业 Skill 协同完成。

### 🧰 六门通用 AI 协作元能力模块

![六门通用 AI 协作元能力模块](assets/told-you-catalog.svg)

| 模块 | 核心基本功 | 解决什么痛点 |
|---|---|---|
| 🎯 [problem-framing.md](references/packs/problem-framing.md) | 问题界定与拆解 | 解决“改好一点 / 目标打架”，剥出唯一决策并切出最小可验收切片 |
| ✍️ [prompt-sharpening.md](references/packs/prompt-sharpening.md) | 承重词提示词 | 解决“词穷 / 废话多返工”，用四问提深并交付“改写版 + 1 句点破理由” |
| 🗂️ [context-and-handoff.md](references/packs/context-and-handoff.md) | 上下文与冷热交接 | 解决“聊长跑偏 / 换窗失忆”，落实 12 行书签、只读 `01_raw/` 与双层存储 |
| 🔍 [verification-and-truth.md](references/packs/verification-and-truth.md) | 反幻觉与三态验真 | 解决“编文献 / 光喊改好了”，强制三态验真并内置五大门类离线学科基线 |
| ⚖️ [model-and-budget.md](references/packs/model-and-budget.md) | 模型档位与快车道 | 解决“盲开高思考 / 仪式拖慢”，按错误成本选档并支持三要素直通 |
| 🤝 [co-working-and-delegation.md](references/packs/co-working-and-delegation.md) | 人机分工与外接 Skill | 解决“越用越依赖 / 领域太浅”，提供随行笔记、学徒交棒与垂直 Skill 协同 |

---

<a id="boundaries"></a>

## 🛡️ 职责边界与长任务防跑偏

![清晰的职责与协作边界](assets/told-you-boundaries.svg)

长任务最容易偏离目标或把“写进计划”当成“已经做成”。Told You 在 `Copilot` 中将目标（用户明示才改）、当前路线（随新证据可调）与下一步最小动作分离，交付严格区分 `proposed` / `executed` / `verified`，连续两轮无实质推进即止损。同时执行**最小完整改动（删比加好）**：动手前盘点波及面，按「真的需要吗 → 复用已有/标准库 → 最小实现」做减法，不削减边界校验与防丢错保护；新增非平凡逻辑必带最小自检，临时捷径标 `shortcut: <边界>, <何时升级>`，末尾 1–2 行直说**跳过了什么与已知风险**。

---

<a id="evolution"></a>

## ♻️ 纠偏自进化与双层本地存储

![纠偏自进化与结构防错阶梯](assets/told-you-evolution.svg)

规则进化遵守两条克制原则：第一，**结构防错优先于文字规则**（能用只读目录或校验脚本挡住的错误，不靠堆提示词祈祷 AI 记住）；第二，**半年有效期与自动毕业**（只沉淀半年后依然管用的高置信规则，写入全局 `~/.told-you/profile.json` 跨项目复用；连续 3 次复盘稳定 ≥4 分的基础规则自动毕业退出导出）。

---

<a id="openers"></a>

## 💬 日常开场白与急救句

### 📋 复制即用的高频开场白

| 你遇到的情况 | 直接发这一句 |
|---|---|
| 🌫️ 需求还很模糊，怕 AI 猜偏返工 | `我想做【一件事】，先别动手，逐题深度拷问我，帮我把盲区和取舍想透。` |
| 📈 觉得自己的提问太浅，想拉高上限 | `帮我提深这段需求：如果业内顶尖的人来做，会多看什么一手材料、多做哪一步、怎么验收？先只改写提示词。` |
| 🧩 词穷，说不清自己要做的东西叫什么 | `我形容不清我要的东西，这是我的草稿和文件：帮我判断它属于什么问题，教我 5 个最管用的行话再重写需求。` |
| ⚖️ 选不好模型和思考深度 | `我要做【具体任务】，帮我判断该用轻量、均衡还是深度推理档，思考深度开到哪一档合适。` |
| 🗂️ 文件夹太乱或换窗口断片 | `先只读扫描我的目录，别动任何文件，给一套整理建议和一份 active_handoff.md 交接单。` |
| 🔬 科研查资料或毕业求职规划 | `我在做【方向/求职目标】，请联网核对真实一手来源后做差距矩阵，离线就直说，别编链接。` |
| 💡 开启随行伴学（不打断干活） | `开启随行教练，正常干活，每次结尾附 1 行教练笔记就行。` |
| ✍️ 练手防依赖 / 7 天习惯体检 | `教我练手这次任务，关键那 1 步留给我填；或我授权你扫描我最近 7 天的本地对话做体检。` |

### 🛟 写好一句话的三个习惯（以及四个急救句）

- ✅ **要写进去**：你真正想达成的结果、能判对错的验收标准（不是“改好一点”）、以及手头已有的原始材料或硬底线。
- 🚫 **别写进去**：不要一上来把你猜的“原因”或一长串微管理步骤塞给 AI（先让它用自己的话复述问题，更容易暴露理解偏差）。
- 🪢 **AI 跑偏时一句话拽回来**：
  - 没对齐就乱改文件：`我只让你先复述和诊断，没让你动手改。`
  - 光说“改好了”没证据：`拿真实输出或核对清单证明，别只说已经完成。`
  - 满屏术语看不懂：`说人话。`
  - 同一个窗口聊新事：`换新任务了，前面那些不延续。`

---

<a id="principles"></a>

## 🔒 我们坚持的底线

> [!IMPORTANT]
> **本地隐私与只读授权**：7 天历史回溯（`lookback_sessions.py --auto --consent`）默认**只扫描当前工作区关联会话**（自动支持 Claude Code / Codex / pi，显式加 `--all-projects` 才跨项目；Cursor / Antigravity / WorkBuddy 走会话内复盘或 `--transcript` 导入），全程自动脱敏常见 API Key、Token 与 JWT，零数据上传。

- 🚫 **不编造事实、数字、论文或链接**；缺失数据标“待补”，无法联网时明确说明“离线学科基线”。
- 💻 **所有画像、交接单与 7 天回溯均只在本机处理**，不上传到任何服务器。
- 🛡️ **不擅自删除或静默覆盖已有正本文件**；生成或校验失败时保留上一个可用版本。
- 🧹 **普通问答不制造冗余过程文件**，改动优先做减法（删比加好），交付末尾 1–2 行诚实说明跳过了什么与已知风险。
- 🔓 **随时可以喊停、退回纯对话模式或删除本地档案**，没有任何隐形锁定。

---

<a id="faq"></a>

## ❓ 常见问题

**1. 下面折叠区里的 Python 命令需要我自己敲吗？**
不需要。那些命令是写给你的 AI 助手在后台自动调用的。你电脑没装 Python 也不影响使用，Told You 会自动切换为纯对话模式。

**2. 我用的不是 Claude Code，打 `/told-you` 没弹出菜单怎么办？**
只有 Claude Code 读取 `.claude/commands/told-you.md` 提供斜杠补全。在 Cursor、Codex、Antigravity、Pi 和 WorkBuddy 里，直接用自然语言提问或手动打 `/told-you ...`，路由效果完全一样。

**3. 为什么它有时候不直接给成品，反而先反问我或说“不”？**
因为需求含糊或前提矛盾时直接开工，90% 会产出看似完整实则不能用的废稿。花 1–2 分钟对齐关键分叉，比事后返工 5 轮省得多。赶时间时随时回复“按推荐的直接开干”即可跳过。

**4. 我电脑里的 `~/.told-you/profile.json` 和工作区 `active_handoff.md` 是什么？能删吗？**
`~/.told-you/profile.json` 是你的跨项目个人习惯与规则档案，`active_handoff.md` 是不超过 12 行的当前项目换窗口书签。它们都只保存在你自己的电脑上，随时可以编辑或删除。

**5. 规则越攒越多，会不会把提示词塞满？**
不会。同一类错能靠目录结构或脚本防住的，不写进文字规则；某个习惯连续 3 次复盘稳定达到 4 分以上时，对应基础规则会自动标记毕业并退出规则包导出。

**6. 我用的 Agent 已经自带记忆功能了，Told You 会不会冗余？**
不会打架。`active_handoff.md`（≤12 行）管的是“当前这件活的断点、状态和禁碰底线”，用来解决长窗口污染、黑盒压缩丢约束和跨工具续接，和各家长期记忆分工不同；而 `~/.told-you/profile.json` 是可选的跨 Agent 规则过滤层——如果你只固定用一个 Agent 且已有 `CLAUDE.md` / `AGENTS.md` 或原生记忆，完全不用建 `profile.json`，只让 Told You 帮你提炼高价值纠偏并定期给旧规则瘦身即可。

---

<a id="dev-ref"></a>

<details>
<summary><strong>🛠️ 开发者与进阶参考：手动安装、后台脚本命令与仓库文件清单（普通用户无需阅读）</strong></summary>

### 手动安装

克隆仓库到 `<temp-repo>`，按目标 Agent 执行（Windows 用 `py -B`，macOS / Linux 用 `python3 -B`）：

| Agent | 命令 |
|---|---|
| 自动探测 | `python3 -B "<temp-repo>/scripts/install_skill.py" --target auto --mode copy` |
| Claude Code | `python3 -B "<temp-repo>/scripts/install_skill.py" --target claude --mode copy` |
| Cursor | `python3 -B "<temp-repo>/scripts/install_skill.py" --target cursor --mode copy` |
| Codex | `python3 -B "<temp-repo>/scripts/install_skill.py" --target codex --mode copy` |
| Antigravity | `python3 -B "<temp-repo>/scripts/install_skill.py" --target antigravity --mode copy` |
| Pi | `python3 -B "<temp-repo>/scripts/install_skill.py" --target pi --mode copy` |
| WorkBuddy | `python3 -B "<temp-repo>/scripts/install_skill.py" --target workbuddy --mode copy` |

更新已有安装加 `--force`（推荐加 `--skip-links` 保留本地软链/Junction；支持 `--mode copy | junction | symlink`；Cursor 默认安装到用户级 `~/.cursor/skills/told-you`，需项目级隔离时加 `--cursor-scope project`）。安装器仅拷贝运行必需目录（不含宣传图、插件清单与开发维护工具，总载荷 <200 KB），采用临时目录原子换入并保留已有用户数据。

### 后台确定性脚本与仓库维护命令

所有运行期命令请将 `<skill-root>` 与 `<workspace>` 替换为绝对路径（macOS / Linux 将 `py -B` 换为 `python3 -B`）：

```powershell
# 1. 只读扫描工作区与全局画像状态（不递归、跳过 .git）
py -B "<skill-root>/scripts/scan_workspace.py" --workspace "<workspace>" --json

# 2. 初始化全局画像（默认 ~/.told-you/profile.json）与 <=12 行项目交接单
py -B "<skill-root>/scripts/profile_ops.py" init --handoff "<workspace>/active_handoff.md" --stage professional --major "产品运营" --primary-track writing

# 3. 授权后只读扫描最近 7 天当前工作区关联的对话（加 --all-projects 可跨项目），生成协作体检单
py -B "<skill-root>/scripts/lookback_sessions.py" --auto --consent --days 7 --workspace "<workspace>" --out "<workspace>/lookback_report.md"

# 4. 会话内语义复盘直接落盘（零导出摩擦；传入五维分或 --snapshot-current 驱动规则毕业，加 --confirm 升为 0.9）
py -B "<skill-root>/scripts/profile_ops.py" record-reflection --summary "对齐唯一决策与一手基线" --next-step "核对下周数据表" --rule-id "no-fabricated-metrics" --rule "缺基线标待补，绝不编造环比数字。" --habit-target prompt_clarity --evidence "周报复盘确认" --prompt-clarity 4 --confirm

# 5. 检测毕业规则、切换规则状态、更新主攻方向/模型策略、导出高置信规则并校验全局画像
py -B "<skill-root>/scripts/profile_ops.py" check-graduation --json
py -B "<skill-root>/scripts/profile_ops.py" set-rule-status --id "no-fabricated-metrics" --status graduated
py -B "<skill-root>/scripts/profile_ops.py" update-focus --title "论文方法与实验验证" --track research --default-tier flagship --default-depth high
py -B "<skill-root>/scripts/profile_ops.py" export-rules
py -B "<skill-root>/scripts/profile_contract.py"

# （可选）导入单份离线历史日志：
# py -B "<skill-root>/scripts/lookback_sessions.py" --transcript "<workspace>/session.txt" --date 2026-12-09 --out "<workspace>/learning_brief.md"
```

在仓库根目录进行维护（重新生成 SVG 配图与全仓端到端自检）：

```powershell
py -B tools/build_diagrams.py
py -B tools/validate_skill.py
```

### 仓库结构与关键文件

```text
told-you/
├── .claude-plugin/plugin.json  # Claude Code 原生插件清单
├── .codex-plugin/plugin.json   # Codex 原生插件清单
├── SKILL.md                    # Process-First 总控路由、四阶段感知、随行/学徒开关
├── commands/told-you.md        # Claude Code /told-you 斜杠命令入口
├── experts/                    # 三位正交专家（diagnoser / copilot / evolver）
├── references/                 # 模型思考指南与六门通用 AI 协作元能力模块
├── schemas/profile.schema.json # Schema v2.0（向后兼容 v1.0）
├── scripts/                    # 运行期确定性脚本（仅 Python 标准库）
├── templates/                  # active_handoff / learning_brief / launch_plan 模板
├── assets/                     # 11 张轻量 SVG 矢量图
└── tools/                      # build_diagrams.py 与 validate_skill.py（不随运行态安装）
```

### 隐私与边界

- 所有脚本仅用 Python 标准库在本机运行，不上传画像、会话或目录内容。
- `lookback_sessions.py --auto` 必须显式传入 `--consent` 才读取本机历史，并自动脱敏常见 API Key / Token；安装器默认排除 `.git`、缓存、密钥与个人运行期产物（`user_profile.json`、`active_handoff.md`、`learning_brief.md`、`launch_plan.md`、`learning_event_draft.json`、`.env*`、`*.pem`、`*.key`、`secrets*`、`credentials*`）。
- 不编造论文、DOI、业务指标或岗位要求；离线时显式标注离线基线或待核实。

</details>

---

[MIT License](LICENSE) · Copyright (c) 2026 like11ey
