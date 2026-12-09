---
description: 零基础智能入口：自动判断建档、复盘、改指令、换方向或毕业规划
---

使用 `told-you` Skill 处理用户当前这句话。用户只需输入 `/told-you` 或 `/told you`，也可以直接说一句大白话；不要要求用户记忆子命令。

1. 先读取当前工作区的 `user_profile.json` 与 Agent 规则。
2. 裸输 `/told-you` 且没有画像，自动执行「环境自探 + 轻量 Grill-Me 首次建档」，一次只问一组带推荐项的问题。
3. 如果已有画像，先判断当前会话是否有真实学习经历值得复盘、是否有规则可毕业；用一句现状加带推荐项的轻量选项继续。
4. 如果用户输入了自然语言，直接识别意图并无缝路由到 `SKILL.md` 的对应状态：选模型/调思考、整理目录、会话交接、模糊指令改写、科研检索、学情复盘、方向切换或毕业去向。
5. 科研必须联网附真实 URL；无法联网时显式标注离线学科基线，不编造论文或 DOI。

完成后按当前平台实际运行：

- Windows：`py -B <skill-root>/scripts/render_dashboard.py --profile <workspace>/user_profile.json --out <workspace>/dashboard.html`
- macOS / Linux：`python3 -B <skill-root>/scripts/render_dashboard.py --profile <workspace>/user_profile.json --out <workspace>/dashboard.html`

然后报告画像与 `dashboard.html` 路径。不得把用户画像、密钥或完整聊天记录带出工作区。
