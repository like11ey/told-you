<div align="center">

# Told You

**帮你把模糊想法说透、把每次纠偏留下来，用 AI 把真实的事情和工作做成。**

[![License: MIT](https://img.shields.io/badge/License-MIT-18181B.svg)](LICENSE)
[![Python 3.9+ Optional](https://img.shields.io/badge/Python-3.9%2B%20Optional-2563EB.svg)](https://www.python.org/)
[![Skill](https://img.shields.io/badge/Agent%20Skill-v0.7.0-D97757.svg)](SKILL.md)

</div>

![Told You 你的随身 AI 使用教练](assets/hero-banner.png)

大多数人觉得 AI 写得水、爱编造、换个窗口就失忆，问题往往不在模型不够强，而在三件事：需求里的隐性前提没说清、把模型档位和上下文混用、以及每次纠正完 AI 关掉窗口就全忘了。

Told You 是一个跨 Agent Skill，运行在 Claude Code、Cursor、Codex、Antigravity、Pi 和 WorkBuddy 上。平时你只需要正常打字聊天，后台的扫描、校验和规则导出脚本由 AI 自动调用；电脑上没装 Python 也能纯对话运行。

---

## Told You 有什么不同

| 对比维度 | 直接问普通 AI | 只用 `/grill-me` | 工程师工具包（如 `pstack`） | Told You |
|---|---|---|---|---|
| 需求不清时 | 猜着写一版平庸初稿 | 多轮追问对齐方案 | 偏代码原型与工程规范 | **逐题剥洋葱拷问 + 专业提深（`sharpen` / `reframe`）**，敢反驳错误前提 |
| 关掉窗口之后 | 下次从零重新解释 | 聊完即止，不沉淀偏好 | 面向代码库做 lint 与 CI 约束 | **自动抓取纠偏瞬间**，按结构优先原则沉淀本地规则，熟练后自动毕业 |
| 覆盖范围 | 单次问答 | 单次方案访谈 | 软件工程与 PR 流水线 | **学习、写作汇报、科研、零代码工具、求职与知识管理全链路** |
| 使用门槛 | 零门槛但产出不稳定 | 需主动发起访谈 | 需要熟悉 Git、测试与子 Agent | **自然语言即可触发，支持无 Python 降级，普通人不用敲命令** |

核心特点可以概括为四条：

1. **逐题深挖，而不是甩一页问卷。** 需求含糊时每次只问最致命的 1 个问题，顺着你的回答追问隐性假设、内部矛盾和边界反例，并给出带代价的明确立场。你急着出活时走 1–2 题快手模式，重要任务走 3–6 轮深度拷问，随时可以喊停。
2. **帮你想深，也帮你命名。** 融合了 `pstack` 的 `sharpen` 与 `reframe` 思路：在重写提示词前，先挑出业内行家会多做的那一步、最原始的一手材料和外部客观验收标准；词穷时直接把行话翻成人话供你点选。
3. **纠偏自动长成记忆，熟练后自动退场。** 你在对话里纠正 AI 的话（比如“别编数字”“别改原文件”）会被蒸馏成 `confidence: 0.3` 候选规则，经你确认升到 `0.9` 后自动导出到 `AGENTS.md` / `CLAUDE.md`。某个习惯连续 3 次复盘稳定达标，对应规则自动毕业，不再占提示词空间。
4. **先帮你把眼前的事做成，再谈建档。** 第一次用不需要先填画像表单（Quick-Win First）。你带着具体任务来，Told You 先帮你拿结果，做完后才轻问一句要不要把管用的 1–2 条习惯记下来。

---

## 第一步：安装与确认生效

### 方式 A：直接复制发给你的 AI 助手（推荐）

把下面整段话原封不动粘贴到 Claude Code、Cursor、Codex、Antigravity、Pi 或 WorkBuddy 的聊天框里发送，等它回复安装路径即可：

```text
请安装 Told You Skill：

1. 将 https://github.com/like11ey/told-you.git 克隆到一个新的临时目录 <temp-repo>。
2. 先检查 <temp-repo>/scripts/install_skill.py 是否存在，并阅读 README.md 的安装说明。
3. 运行 <temp-repo>/scripts/install_skill.py --target auto --mode copy；若 auto 未找到目标，再根据当前 Agent 显式指定 claude、cursor、codex、antigravity、pi 或 workbuddy。
4. 安装完成后删除临时克隆目录，并告诉我安装到了哪个目录。
5. 不要读取或修改我其他目录中的画像、密钥或会话文件。
```

### 方式 B：一条命令安装（适合已安装 Node.js 18+）

```bash
npx skills add like11ey/told-you
```

`npx skills` 会安装 Skill 本体；若需要在 Claude Code 里使用 `/told-you` 斜杠补全，建议用方式 A，它会自动写入 `.claude/commands/told-you.md`。

### 怎么确认已经生效

新开一个聊天窗口，发一句：

```text
怎么用 told-you？我第一次装，先别帮我干活。
```

如果它进入纯求助模式，简短告诉你用法并递给你一句可直接复制的开场白（且没有自作主张改动文件），说明已经安装成功。

---

## 第二步：装好之后怎么用（一次完整的真实对话）

下面用最常见的“把一份很水的汇报改好”演示从第 1 分钟到第 2 周的完整用法。你不需要背任何命令，按正常聊天的节奏回它就行。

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

如果需求更复杂，你可以说 **“深度拷问我，把盲区都问透再动”**；赶时间时随时回复 **“够了，按推荐的直接开干”**。

### 第 2 幕：拿到结果的同时，顺手学会怎么问得更深

它会先用 2–3 句复述“最终交付物 / 不能碰的底线 / 怎么验真”，交付成稿后附带展示一段**提深后的三段式提问模板**（标出业内行家会看的一手材料与客观检查点），让你下次直接复用。如果它哪句话太抽象，回一句 **“说人话”**，它会立刻去掉术语重说一遍。

### 第 3 幕：聊太长跑偏了，或明天换窗口继续

> **你**：今天先到这，帮我整理一份交接单，明天我在新窗口继续写月度复盘。

Told You 会在当前文件夹里写一份不超过 12 行的 `active_handoff.md`，只留目标、已确认事实、未决问题和相关文件路径。第二天新开聊天窗口，说一句 **“读一下 active_handoff.md，接着昨天做”**，就能直接续上，不会把昨天跑偏的废话带进新窗口。

### 第 4 幕：做完后复盘，把踩过的坑变成长期习惯

> **你**：复盘一下今天，把我刚才纠正你的地方沉淀下来。

它会自动捞出你对话里纠正过它的瞬间（比如“别编缺失指标”“先给结论再给数据”），先给你核对；确认后写入本地 `user_profile.json` 并生成可直接贴进 `AGENTS.md` / `CLAUDE.md` 的短规则。同一个坑如果靠目录结构或模板就能根治（比如把原始报表单独放进只读的 `01_raw/`），它会优先建议改目录而不是堆更多文字规则。

---

## 第三步：日常最管用的提问方式与急救句

### 6 句直接复制就能用的开场白

| 你遇到的情况 | 直接发这一句 |
|---|---|
| 需求还很模糊，怕 AI 猜偏返工 | `我想做【一件事】，先别动手，逐题深度拷问我，帮我把盲区和取舍想透。` |
| 觉得自己的提问太浅，想拉高上限 | `帮我提深这段需求：如果业内顶尖的人来做，会多看什么一手材料、多做哪一步、怎么验收？先只改写提示词。` |
| 词穷，说不清自己要做的东西叫什么 | `我形容不清我要的东西，这是我的草稿和文件：帮我判断它属于什么问题，教我 5 个最管用的行话再重写需求。` |
| 选不好模型和思考深度 | `我要做【具体任务】，帮我判断该用轻量、均衡还是深度推理档，思考深度开到哪一档合适。` |
| 文件夹太乱或换窗口断片 | `先只读扫描我的目录，别动任何文件，给一套整理建议和一份 active_handoff.md 交接单。` |
| 科研查资料或毕业求职规划 | `我在做【方向/求职目标】，请联网核对真实一手来源后做差距矩阵和 90 天计划，离线就直说，别编链接。` |

### 写好一句话的三个习惯（以及三个坑）

- **要写进去**：你真正想达成的结果、能判对错的验收标准（不是“改好一点”）、以及手头已有的原始材料或硬底线。
- **别写进去**：不要一上来把你猜的“原因”或一长串微管理步骤塞给 AI（先让它用自己的话复述问题，更容易暴露理解偏差）。
- **AI 跑偏时一句话拽回来**：
  - 它没对齐就乱改文件：`我只让你先复述和诊断，没让你动手改。`
  - 它光说“改好了”没给证据：`拿真实输出或核对清单证明，别只说已经完成。`
  - 它满屏术语看不懂：`说人话。`
  - 同一个窗口聊新事：`换新任务了，前面那些不延续。`

---

## 常见问题

**1. 下面折叠区里的 Python 命令需要我自己敲吗？**
不需要。那些命令是写给你的 AI 助手在后台自动调用的。你电脑没装 Python 也不影响使用，Told You 会自动切换为纯对话模式。

**2. 我用的不是 Claude Code，打 `/told-you` 没弹出菜单怎么办？**
只有 Claude Code 读取 `.claude/commands/told-you.md` 提供斜杠补全。在 Cursor、Codex、Antigravity、Pi 和 WorkBuddy 里，直接用自然语言提问或手动打 `/told-you ...`，路由效果完全一样。

**3. 为什么它有时候不直接给成品，反而先反问我或说“不”？**
因为需求含糊或前提矛盾时直接开工，90% 会产出看似完整实则不能用的废稿。花 1–2 分钟对齐关键分叉，比事后返工 5 轮省得多。赶时间时随时回复“按推荐的直接开干”即可跳过。

**4. 我工作文件夹里多出来的 `user_profile.json` 和 `active_handoff.md` 是什么？能删吗？**
`user_profile.json` 是你的个人习惯与规则档案，`active_handoff.md` 是不超过 12 行的换窗口书签。它们都只保存在你自己的电脑上，不会上传到任何服务器，随时可以编辑或删除。

**5. 更详细的各工具入口与排查在哪里看？**
见 [docs/told-you-command.md](docs/told-you-command.md)。

---

## 工作原理

![Told You 五层正交架构](assets/arch-three-experts.png)

Told You 把一个笨重的大提示词拆成五层，每次对话只加载当前真正需要的那一块：

| 层 | 组成 | 职责 |
|---|---|---|
| 入口与路由 | `SKILL.md`（约 90 行） | 识别意图、区分纯求助与真实任务、控制上下文体量 |
| 三位正交专家 | Diagnoser · Copilot · Evolver | 开始前体检诊断、做事中深度拷问与提深交付、做完后纠偏防复发与规则进化 |
| 六大能力包 | 认知建构、结构表达、学术调研、零代码构建、生涯跃迁、知识工作流 | 覆盖学习、写作汇报、科研、零代码工具、求职与知识整理，每次最多挂载一份 |
| 确定性脚本 | `scan_workspace.py`、`profile_ops.py`、`distill_conversation.py`、`profile_contract.py`、`install_skill.py` | 承担扫描、建档、纠偏提取、校验与规则过滤，仅用 Python 标准库 |
| 冷热上下文 | `active_handoff.md`（≤12 行）+ `user_profile.json` / `learning_brief.md` / `launch_plan.md` | 热书签快速续接，冷档案按需读取 |

![Told You 自进化闭环](assets/evolution-loop.png)

规则进化遵守两条克制原则：第一，**结构防错优先于文字规则**（能用只读目录或校验脚本挡住的错误，不靠堆提示词祈祷 AI 记住）；第二，**半年有效期与自动毕业**（只沉淀半年后依然管用的高置信规则，连续 3 次复盘稳定 ≥4 分的基础规则自动毕业退出导出）。

---

<details>
<summary><strong>开发者与进阶参考：手动安装、后台脚本命令与仓库文件清单（普通用户无需阅读）</strong></summary>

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

更新已有安装加 `--force`（支持 `--mode copy | junction | symlink`）。安装器仅拷贝运行必需目录（不含宣传图与测试集，总载荷 <200 KB），采用临时目录原子换入并保留已有用户数据。

### 后台确定性脚本命令

所有命令将 `<skill-root>` 与 `<workspace>` 替换为绝对路径（macOS / Linux 将 `py -B` 换为 `python3 -B`）：

```powershell
# 1. 只读扫描工作区（不递归、跳过 .git）
py -B "<skill-root>/scripts/scan_workspace.py" --workspace "<workspace>" --json

# 2. 初始化合法画像与 <=12 行交接单（支持 undergrad/master/phd/professional/self_learner）
py -B "<skill-root>/scripts/profile_ops.py" init --out "<workspace>/user_profile.json" --handoff "<workspace>/active_handoff.md" --stage professional --major "产品运营" --primary-track writing

# 3. 蒸馏会话记录与用户纠偏瞬间（只产草稿，不修改画像）
py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date 2026-12-09 --out "<workspace>/learning_brief.md"

# 4. 确认后合并草稿、检测毕业规则、导出高置信规则并校验画像
py -B "<skill-root>/scripts/profile_ops.py" merge-draft --profile "<workspace>/user_profile.json" --draft "<workspace>/learning_event_draft.json" --confirm-rules
py -B "<skill-root>/scripts/profile_ops.py" check-graduation --profile "<workspace>/user_profile.json" --json
py -B "<skill-root>/scripts/profile_ops.py" export-rules --profile "<workspace>/user_profile.json"
py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"

# 5. 全仓端到端自检
py -B "<skill-root>/scripts/validate_skill.py"
```

### 关键文件

| 路径 | 作用 |
|---|---|
| `SKILL.md` | 总控路由、纯求助模式、四条对话原则与无 Python 降级护栏 |
| `experts/` | 三位正交专家（`diagnoser.md` / `copilot.md` / `evolver.md`） |
| `references/packs/` | 六大场景能力包与 `_PACK_SPEC.md` 扩展契约 |
| `schemas/profile.schema.json` | 兼容高校与职场/自学全阶段的画像与规则契约 |
| `<skill-root>/scripts/profile_ops.py` | 确定性建档、草稿合并、规则导出与毕业检测 |
| `<skill-root>/scripts/profile_contract.py` | 画像 Schema 校验器 |
| `<skill-root>/scripts/scan_workspace.py` | 工作区只读体检 |
| `<skill-root>/scripts/distill_conversation.py` | 会话简报与用户纠偏瞬间提取 |
| `<skill-root>/scripts/install_skill.py` | 轻量运行态原子安装器 |
| `commands/told-you.md` | Claude Code `/told-you` 斜杠命令入口 |
| `templates/active_handoff.template.md` | 唯一冷热上下文交接模板（硬限 ≤12 行） |

### 隐私与边界

- 所有脚本仅用 Python 标准库在本机运行，不上传画像、会话或目录内容。
- 导入会话前删除密码、令牌、私钥与个人身份信息；安装器默认排除 `.git`、缓存、密钥与个人运行期产物（`user_profile.json`、`active_handoff.md`、`learning_brief.md`、`launch_plan.md`、`learning_event_draft.json`、`.env*`、`*.pem`、`*.key`、`secrets*`、`credentials*`）。
- 不编造论文、DOI、业务指标或岗位要求；离线时显式标注离线基线或待核实。

</details>

---

[MIT License](LICENSE) · Copyright (c) 2026 like11ey
