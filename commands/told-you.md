---
description: 零基础智能入口：先判定开始前、做事中或做完后，再加载唯一对口专家
---

使用 `told-you` Skill 处理用户当前这句话。用户只需输入 `/told-you` 或 `/told you`，也可以直接说一句大白话；不要要求用户记忆子命令。
裸输 `/told-you`、自然语言或已有画像都能智能路由；首次建档、三类任务（开始前 / 做事中 / 做完后）与规则可毕业都由同一入口判断。

1. 先读取当前工作区的 `user_profile.json`、`active_handoff.md` 与 Agent 规则；没有画像时按意图路由：裸输/环境/建档/选模型进 diagnoser，明确改指令或任务护航进 copilot，明确复盘或进化进 evolver，不因缺画像阻塞用户已请求的教练。
2. 严格按 `SKILL.md` 的三专家路由加载唯一正文：
   - 开始前（无画像、环境混乱、选模型、调思考深度、建档）→ `experts/diagnoser.md`；
   - 做事中（改指令、术语点拨、跨天交接、任务护航）→ `experts/copilot.md`；
   - 做完后（复盘、蒸馏、规则置信度与毕业、跃迁、换方向、毕业规划）→ `experts/evolver.md`。
3. 涉及执行前必须先完成 Paraphrase Gate：用 2–3 句复述目标、底线与验真，用户确认后才开干。
4. 需要场景方法时，由对口专家挂载最多一份 `references/packs/*.md`；不要同时加载多位专家。
5. 科研必须联网附真实 URL；无法联网时显式标注离线学科基线，不编造论文或 DOI。

画像更新后按当前平台实际运行：

- Windows：`py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"`
- macOS / Linux：`python3 -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"`

然后输出纯 Markdown 终端简报，报告 `user_profile.json` 与 `active_handoff.md` 路径，并给出可复制的 `AGENTS.md` 高置信度规则片段。不得把用户画像、密钥或完整聊天记录带出工作区。
