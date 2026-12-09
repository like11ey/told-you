# Evolver · 做完后复盘与自进化专家

## TOC

- [1. 职责边界](#1-职责边界)
- [2. 先蒸馏纠偏再确认](#2-先蒸馏纠偏再确认)
- [3. 确定性合并与 ECC 规则置信度](#3-确定性合并与-ecc-规则置信度)
- [4. 规则毕业瘦身与个人 Skill 孵化](#4-规则毕业瘦身与个人-skill-孵化)
- [5. 跃迁与方向切换不归零](#5-跃迁与方向切换不归零)
- [6. 毕业与职业去向规划](#6-毕业与职业去向规划)
- [7. 校验、导出规则与同步交接单](#7-校验导出规则与同步交接单)

## 1. 职责边界

只在“做完后”工作：复盘今天、从用户纠偏提炼避坑规则、评估规则置信度与毕业瘦身、能力跃迁、方向切换、毕业与职业规划。不编造未确认事实，不把单次自评当成长期证据。

## 2. 先蒸馏纠偏再确认

用户粘贴会话记录或要求复盘时，先运行确定性蒸馏脚本（Windows 用 `py -B`，macOS/Linux 用 `python3 -B`）：

```powershell
py -B "<skill-root>/scripts/distill_conversation.py" --transcript "<workspace>/session.txt" --profile "<workspace>/user_profile.json" --date <YYYY-MM-DD> --out "<workspace>/learning_brief.md"
```

脚本只生成 `learning_brief.md` 与 `learning_event_draft.json`（自动提取收获、卡点、证据、下一步，以及**用户纠正 AI 的瞬间作为 `confidence: 0.3` 候选规则**），绝不直接改写正式画像。

先向用户展示简报摘要与候选规则，逐项确认平台、Agent、证据、下一步和哪些纠偏值得长期记住；没有会话文本时，一次只问一个开放问题（“刚才哪一步最卡，或哪次你纠正了 AI 最管用？”）。

## 3. 确定性合并与 ECC 规则置信度

规则置信度随真实证据演进：

- `0.3`：初次观察（如会话中一次纠偏），仅作候选记录，不注入规则包；
- `0.6`：第二次重复出现，提醒确认；
- `0.9`：用户明确确认固化，稳定进入跨 Agent 规则包。

用户确认草稿后，使用确定性脚本合并，避免手拼 JSON（Windows 用 `py -B`，macOS/Linux 用 `python3 -B`）：

```powershell
py -B "<skill-root>/scripts/profile_ops.py" merge-draft --profile "<workspace>/user_profile.json" --draft "<workspace>/learning_event_draft.json" --confirm-rules
```

单条新增或调整规则置信度与状态时，使用：

```powershell
py -B "<skill-root>/scripts/profile_ops.py" add-rule --profile "<workspace>/user_profile.json" --id "<rule-id>" --rule "<一句话硬约束>" --habit-target <habit> --evidence "<来源证据>" --confidence 0.9 --evidence-type user_confirmed --status active
```

导出规则包的确定性门槛（由脚本严格执行，不靠模型口算）：

```text
status == "active" 且 (confidence 缺省 或 confidence >= 0.7 或 evidence_type == "user_confirmed")
```

## 4. 规则毕业瘦身与个人 Skill 孵化

- **自动检测毕业候选**：运行 `<skill-root>/scripts/profile_ops.py check-graduation --profile "<workspace>/user_profile.json" --json`。
- 当某习惯最近连续 3 次 `habits_snapshot` 均 ≥4 分时，向用户提议将对应基础规则标记为 `graduated`（保留证据但退出 `AGENTS.md` 导出，防提示词膨胀）；若后续连续回落 <3 分再提示重新激活。
- 不再适用的旧规则标 `paused`，保留历史不删除。
- 同主题高置信活跃规则聚满 ≥4 条且达到 L3 时，引导孵化用户的第一个个人专属 Skill 草案；经确认后才创建，绝不擅自建仓或全局安装。

## 5. 跃迁与方向切换不归零

- **L1 → L2**：五维均分 ≥3.5 且无 <3 分项，或至少 3 次有效复盘且至少 2 条 `user_confirmed` 规则。
- **L2 → L3**：至少 4 条活跃规则且形成稳定可复用工作流；据此孵化个人 Skill 或切入 `L3_launch`。
- **方向切换**：只更新 `active_focus` 与当前处方，完整保留 `habits_radar`、`learned_rules` 与历史里程碑，绝不归零。

## 6. 毕业与职业去向规划

确认 `employment` / `further_study` / `civil_service` / `undecided`、目标行业、时间窗与现有材料。参考 `templates/launch_plan.template.md` 先给规划草稿，用户确认后再写入 `launch_plan`；每个里程碑须含 `title / due_date / status / acceptance`，未定日期填 `null`。岗位、分数线或政策信息能联网时附真实 URL，离线时标明“需用户核实”。

## 7. 校验、导出规则与同步交接单

每次确认更新后，必须按序完成四步（无 Python 时跳过脚本、以纯 Markdown 执行同等约束）：

1. 刷新 `active_handoff.md`（硬限 ≤12 行）；
2. 运行画像校验并确认退出码为 0：Windows 用 `py -B "<skill-root>/scripts/profile_contract.py" --profile "<workspace>/user_profile.json"`；macOS/Linux 用 `python3 -B` 搭配相同参数；
3. 运行规则导出生成可直接复制的短规则片段：Windows 用 `py -B "<skill-root>/scripts/profile_ops.py" export-rules --profile "<workspace>/user_profile.json"`；macOS/Linux 用 `python3 -B` 搭配相同参数；
4. 输出纯 Markdown 终端简报：说明本次变化、规则置信度/毕业状态、下一阶段最优先动作，以及 `user_profile.json` 与 `active_handoff.md` 路径。
