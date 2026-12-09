# Told You 生长与进化手册

## TOC

- [1. 生长总原则](#1-生长总原则)
- [2. 成长等级判据](#2-成长等级判据)
- [3. 复盘快照与规则沉淀](#3-复盘快照与规则沉淀)
- [4. 规则毕业瘦身（Rule Hygiene）](#4-规则毕业瘦身rule-hygiene)
- [5. 方向切换不归零](#5-方向切换不归零)
- [6. L3 个人 Skill 孵化骨架](#6-l3-个人-skill-孵化骨架)
- [7. 毕业与职业去向规划](#7-毕业与职业去向规划)
- [8. 反模式与护栏](#8-反模式与护栏)

## 1. 生长总原则

成长不是把五维分数刷高，而是让不会用 AI 的人逐步摆脱对教练的依赖、独立用 AI 做成自己的事。

- **证据优先**：晋级依据环境证据、复盘记录和可复用产物，不凭一次自评。
- **不归零**：方向切换只更新 `active_focus` 与当前处方，既有习惯和规则完整保留。
- **少唠叨**：已稳定掌握的规则通过毕业机制退出日常提醒，防提示词膨胀。
- **可迁移**：把踩坑纠偏提炼为高置信个人规则，跨项目、跨 Agent 复用。

## 2. 成长等级判据

### L1_starter：能安全开始并赢下第一仗

- **退出状态**：所有任务默认最强模型+最高思考档；文件混放桌面；一会话混多个目标；只会说“帮我做一下”。
- **解锁能力**：按任务轻重选模型与思考档；维护 ≤12 行 `active_handoff.md`；用“目标 / 底线 / 验真”三段式提问。
- **晋级到 L2 量化判据**：五维均分 ≥ 3.5 且无 < 3 分项，或至少 3 次有效复盘且至少 2 条 `user_confirmed` 规则。

### L2_builder：能稳定复用

- **退出状态**：每个新任务重新发明提示词与验收清单；复盘只记流水账不沉淀规则。
- **解锁能力**：从日常纠偏中持续沉淀 `learned_rules`（经 `confidence` 0.3 → 0.9 演化）；用里程碑记录跃迁与方向切换。
- **晋级到 L3 量化判据**：至少 4 条高置信活跃规则且出现重复工作流；据此孵化个人专属 Skill，或进入 `L3_launch` 规划毕业与职业跃迁。

### L3_architect：能设计个人系统

- **解锁能力**：把重复高价值流程打包为个人 Skill / 模板 / 确定性脚本；通过 `active / paused / graduated` 保持规则短小精悍。

## 3. 复盘快照与规则沉淀

会话复盘的五节点 SOP 与纠偏提取详见 `references/review_playbook.md`。每次复盘确认后，可在 `daily_reflections[]` 记录五维快照（值必须为 1–5 整数）：

```json
{
  "date": "2026-12-09",
  "summary": "先复述对齐再让 AI 出周报，一次过稿且无胡编数据。",
  "changes": {"prompt_clarity": 1},
  "next_step": "把周报核对清单固化为高置信规则。",
  "habits_snapshot": {
    "model_selection": 3,
    "thinking_control": 3,
    "workspace_hygiene": 4,
    "session_context": 4,
    "prompt_clarity": 4
  }
}
```

### 纠错优先级与规则成熟度（ECC 置信度）

重复犯过的错，先看能否靠目录结构（如只读原件放 `01_raw/`）或脚本检查防住；只有需要临场判断的偏好才写进文字规则，且只保留半年后依然成立、会改变下次 AI 行为的条目：

- `0.3`：初次观察（例如 `distill_conversation.py` 从一次会话纠偏中自动提取的候选规则）；仅记录，不导出。
- `0.6`：重复出现，向用户提醒确认。
- `0.9`：用户确认固化（`user_confirmed`），由 `<skill-root>/scripts/profile_ops.py export-rules` 确定性导出到 `AGENTS.md` / `CLAUDE.md` / `.cursorrules`。

## 4. 规则毕业瘦身（Rule Hygiene）

1. 只对 `active` 的基础习惯规则评估毕业；长期项目红线不因高分自动退役。
2. 运行 `<skill-root>/scripts/profile_ops.py check-graduation --profile "<workspace>/user_profile.json" --json` 自动检查：当规则对应的 `habit_target` 在最近连续 3 次 `habits_snapshot` 均 ≥ 4 分时，向用户提示将该规则标为 `graduated`。
3. 毕业规则保留历史证据，但退出跨 Agent 规则包导出，避免上下文被过时提醒挤占。
4. 若后续同习惯连续 3 次回落到 < 3 分，脚本会发出回退预警，经用户同意后再重新激活。

## 5. 方向切换不归零

方向切换不在原处推倒重来，而是在同一份画像上用两轮聚焦追问更新 `active_focus` 与处方：

1. **新方向与时间窗**：求职 / 考研 / 毕设 / 竞赛 / 科研 / 职场新项目 / 副业创作；目标时间窗（如 90 天 / 本季度）。
2. **保留与暂停**：保留 `habits_radar` 与通用 `learned_rules`，只把不再适用的旧场景规则标为 `paused`，并在 `milestones` 追加一条 `event_type: "direction_pivot"` 记录。

## 6. L3 个人 Skill 孵化骨架

仅在用户确认后创建个人专属 Skill，最小目录：

```text
personal-flow/
├── SKILL.md
├── references/
│   └── workflow.md
├── scripts/
│   └── run.py
└── evals/
    └── behavior_evals.json
```

`SKILL.md` 只留触发词、输入输出与护栏；步骤放 `references/workflow.md`；确定性逻辑放脚本；先写 4 条行为测试再实现。

## 7. 毕业与职业去向规划

目标是将“先就业还是继续读书 / 如何转岗”落成可验证、可调整的 30/60/90 天行动，而非空泛口号。

- 最小问题组：去向（`employment / civil_service / further_study / undecided`）、目标行业与岗位、时间窗、每周投入与已有材料。
- 未决定时先给两条路径的「进入条件 — 30 天低成本验证动作 — 退出条件」。
- 里程碑结构：`launch_plan.milestones[]` 必含 `title / due_date / status / acceptance`，未定日期填 `null`，不伪造截止日；岗位与政策信息能联网时附真实 URL，离线时标明“需用户核实”。
- 已达 L3 且生成毕业计划时使用 `maturity_level: "L3_launch"`；L2 不因生成计划自动跳级。

## 8. 反模式与护栏

- 不把等级当标签羞辱用户；不为凑快照编造历史；
- 方向切换绝不清空旧规则；不把规则沉淀变成空话口号墙；
- 未经用户确认不自动创建仓库或安装全局 Skill；
- 科研与求职建议始终遵守一手来源与离线显式降级边界。
