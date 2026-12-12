#!/usr/bin/env python3
"""Deterministic profile initialization, draft merging, rule export, and graduation checks for Told You."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path
from typing import Any

try:
    from .profile_contract import default_profile_path, validate_profile
except ImportError:  # direct script execution
    from profile_contract import default_profile_path, validate_profile

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "profile.schema.json"

STAGES = ("undergrad", "master", "phd", "professional", "self_learner")
PRIMARY_TRACKS = (
    "homework",
    "ppt_writing",
    "research",
    "learning",
    "writing",
    "building",
    "career",
    "workflow",
)
HABITS = (
    "model_selection",
    "thinking_control",
    "workspace_hygiene",
    "session_context",
    "prompt_clarity",
)
TRACK_TO_PACK = {
    "homework": "problem-framing",
    "learning": "problem-framing",
    "ppt_writing": "prompt-sharpening",
    "writing": "prompt-sharpening",
    "research": "verification-and-truth",
    "building": "co-working-and-delegation",
    "career": "problem-framing",
    "workflow": "context-and-handoff",
}
NORMALIZED_TRACK = {
    "homework": "learning",
    "learning": "learning",
    "ppt_writing": "writing",
    "writing": "writing",
    "research": "research",
    "building": "building",
    "career": "career",
    "workflow": "workflow",
}


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def detect_os() -> str:
    system = platform.system().lower()
    if system == "windows":
        return "windows"
    if system == "darwin":
        return "macos"
    return "linux"


def now_iso() -> str:
    return datetime.now().astimezone().replace(microsecond=0).isoformat()


def atomic_write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def load_profile(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise ValueError(f"Profile must be a JSON object: {path}")
    return data


def save_validated_profile(path: Path, profile: dict[str, Any]) -> None:
    errors = validate_profile(profile, SCHEMA_PATH)
    if errors:
        raise ValueError("Profile validation failed: " + "; ".join(errors))
    atomic_write_text(path, json.dumps(profile, ensure_ascii=False, indent=2) + "\n")


def build_initial_handoff(goal: str, profile_path: Path, pack: str) -> str:
    timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %z")
    lines = [
        "# Active Handoff",
        f"目标与边界：{goal}；每次只推进一个可验收子目标，不越权改动无关文件",
        "当前路线与状态：轻量建档 → 实战护航；verified（首次建档已通过校验）",
        f"最后证据：{profile_path.name} 已通过 Schema 校验",
        "未决问题：无（可随时补充具体材料与验收标准）",
        "下一步：提出当前最想完成的一件真实任务，先复述对齐再执行",
        "负责人与截止：我；待确认",
        "禁止事项：不编造来源与数据；不跳过复述确认直接猜着开工",
        f"冷上下文：{profile_path}；能力包 references/packs/{pack}.md",
        "恢复检查：新会话先读本交接单与当前任务材料，核对目标与约束",
        "安全边界：不保存密码、令牌、私钥与完整隐私聊天记录",
        f"最近更新：{timestamp}",
    ]
    return "\n".join(lines) + "\n"


def is_exportable_rule(rule: dict[str, Any]) -> bool:
    if rule.get("status") != "active":
        return False
    confidence = rule.get("confidence")
    evidence_type = rule.get("evidence_type")
    return confidence is None or confidence >= 0.7 or evidence_type == "user_confirmed"


def resolve_profile_path(raw: str | None) -> Path:
    return Path(raw).expanduser() if raw else default_profile_path()


def cmd_init(args: argparse.Namespace) -> int:
    out_path = resolve_profile_path(args.out)
    if out_path.exists() and not args.force:
        print(
            f"profile_ops: target already exists: {out_path}. Re-run with --force to overwrite.",
            file=sys.stderr,
        )
        return 1

    primary_track = args.primary_track
    normalized_track = NORMALIZED_TRACK[primary_track]
    pack = args.pack or TRACK_TO_PACK[primary_track]
    agents = [item.strip() for item in args.agents.split(",") if item.strip()] or ["Claude Code"]
    seen: list[str] = []
    for agent in agents:
        if agent not in seen:
            seen.append(agent)
    os_name = args.os or detect_os()
    today = date.today().isoformat()
    goal_title = (args.focus or args.sub_direction or f"{args.major}日常 AI 协作").strip()[:120]

    profile: dict[str, Any] = {
        "schema_version": "2.0",
        "updated_at": now_iso(),
        "stage": args.stage,
        "major": args.major.strip(),
        "sub_direction": args.sub_direction.strip(),
        "os": os_name,
        "agents": seen,
        "focus_tracks": [normalized_track],
        "habits_radar": {
            "model_selection": args.model_selection,
            "thinking_control": args.thinking_control,
            "workspace_hygiene": args.workspace_hygiene,
            "session_context": args.session_context,
            "prompt_clarity": args.prompt_clarity,
        },
        "maturity_level": "L1_starter",
        "active_focus": {
            "title": goal_title,
            "custom_track": normalized_track,
            "horizon": args.horizon.strip(),
            "switch_reason": "首次轻量建档",
            "updated_at": now_iso(),
        },
        "learned_rules": [],
        "milestones": [],
        "env_findings": [
            {
                "id": f"os-{os_name}",
                "title": "运行环境已初始化",
                "detail": f"{os_name}；已通过 profile_ops.py 生成并校验 {out_path.name}。",
                "severity": "info",
            }
        ],
        "research_sources": [],
        "daily_reflections": [
            {
                "date": today,
                "summary": f"完成首次轻量建档，当前主攻方向：{goal_title}。",
                "changes": {"initialized": True},
                "next_step": "选一件当前最想做的具体任务，用目标/底线/验真三段式跑通第一仗。",
                "habits_snapshot": {
                    "model_selection": args.model_selection,
                    "thinking_control": args.thinking_control,
                    "workspace_hygiene": args.workspace_hygiene,
                    "session_context": args.session_context,
                    "prompt_clarity": args.prompt_clarity,
                },
            }
        ],
        "prescription": {
            "primary_track": normalized_track,
            "active_pack": pack,
            "focus_habits": ["prompt_clarity", "model_selection"],
            "next_actions": [
                "执行任何重要任务前，先让 AI 用 2–3 句复述目标、底线与验收方式再动手。",
                "简单整理用轻量档，日常主力用均衡档，复杂推导与关键决策再升深度推理档。",
            ],
            "directory_plan": [
                "00_inbox/：临时下载与未整理材料",
                "01_raw/：只读原始材料，不可覆盖",
                "03_work/：过程稿与中间产物",
                "04_outputs/：最终可交付成果",
            ],
            "session_plan": [
                "一会话一目标；换任务或跑偏时开新会话，只带 active_handoff.md（≤12 行）。"
            ],
            "prompt_templates": [
                "目标：帮我完成【具体交付物】给【受众】看。\n底线：只基于我提供的材料，不编造事实或引用。\n验真：交付前列出实测结果或核对清单，标注待确认项。"
            ],
            "model_policy": {
                "default_tier": "balanced",
                "default_depth": "medium",
                "upgrade_when": "遇到长链推理、复杂架构/调试、科研方法权衡或高风险决策时升级深度推理旗舰与高思考档。",
            },
        },
    }

    save_validated_profile(out_path, profile)
    print(f"OK: initialized validated profile -> {out_path}")

    if args.handoff:
        handoff_path = Path(args.handoff)
        if not handoff_path.exists() or args.force:
            atomic_write_text(handoff_path, build_initial_handoff(goal_title, out_path, pack))
            print(f"OK: initialized active handoff (<=12 lines) -> {handoff_path}")
        else:
            print(f"Preserved existing handoff: {handoff_path}")
    return 0


def cmd_add_rule(args: argparse.Namespace) -> int:
    profile_path = resolve_profile_path(args.profile)
    profile = load_profile(profile_path)
    rules = list(profile.get("learned_rules") or [])
    new_rule: dict[str, Any] = {
        "id": args.id.strip()[:40],
        "rule": args.rule.strip()[:200],
        "habit_target": args.habit_target,
        "source_evidence": args.evidence.strip()[:200],
        "evidence_type": args.evidence_type,
        "confidence": float(args.confidence),
        "status": args.status,
        "added_at": args.date or date.today().isoformat(),
    }

    updated = False
    for index, existing in enumerate(rules):
        if isinstance(existing, dict) and existing.get("id") == new_rule["id"]:
            rules[index] = new_rule
            updated = True
            break
    if not updated:
        if len(rules) >= 40:
            print("profile_ops: learned_rules already at maxItems (40); graduate or pause old rules first.", file=sys.stderr)
            return 1
        rules.append(new_rule)

    profile["learned_rules"] = rules
    profile["updated_at"] = now_iso()
    save_validated_profile(profile_path, profile)
    action = "updated" if updated else "added"
    print(f"OK: {action} rule '{new_rule['id']}' (confidence={new_rule['confidence']}, status={new_rule['status']})")
    return 0


def cmd_merge_draft(args: argparse.Namespace) -> int:
    profile_path = resolve_profile_path(args.profile)
    draft_path = Path(args.draft)
    profile = load_profile(profile_path)
    draft = json.loads(draft_path.read_text(encoding="utf-8-sig"))
    if not isinstance(draft, dict):
        raise ValueError(f"Draft must be a JSON object: {draft_path}")

    candidate_rules = draft.get("candidate_rules") if isinstance(draft.get("candidate_rules"), list) else []
    event_keys = ("date", "source", "platform", "agent", "notes", "takeaways", "blocks", "evidence", "next_step")
    event = {key: draft[key] for key in event_keys if key in draft}
    if args.platform:
        event["platform"] = args.platform
    if args.agent:
        event["agent"] = args.agent
    if isinstance(event.get("next_step"), dict) and args.due_date is not None:
        event["next_step"] = dict(event["next_step"])
        event["next_step"]["due_date"] = args.due_date or None

    events = list(profile.get("learning_events") or [])
    fingerprint = (event.get("date"), str(event.get("notes", ""))[:80])
    duplicate = any(
        isinstance(item, dict) and (item.get("date"), str(item.get("notes", ""))[:80]) == fingerprint
        for item in events
    )
    if not duplicate:
        if len(events) >= 200:
            events = events[-199:]
        events.append(event)
        profile["learning_events"] = events

    added_rules = 0
    if (args.include_rules or args.confirm_rules) and candidate_rules:
        rules = list(profile.get("learned_rules") or [])
        existing_ids = {item.get("id") for item in rules if isinstance(item, dict)}
        for candidate in candidate_rules:
            if not isinstance(candidate, dict) or len(rules) >= 40:
                continue
            rule_id = str(candidate.get("id", "")).strip()[:40]
            rule_text = str(candidate.get("rule", "")).strip()[:200]
            if not rule_id or not rule_text or rule_id in existing_ids:
                continue
            habit = str(candidate.get("habit_target", "prompt_clarity"))
            if habit not in HABITS:
                habit = "prompt_clarity"
            rules.append(
                {
                    "id": rule_id,
                    "rule": rule_text,
                    "habit_target": habit,
                    "source_evidence": str(candidate.get("source_evidence", "conversation correction"))[:200],
                    "evidence_type": "user_confirmed" if args.confirm_rules else "coach_inferred",
                    "confidence": 0.9 if args.confirm_rules else float(candidate.get("confidence", 0.3)),
                    "status": "active",
                    "added_at": str(event.get("date") or date.today().isoformat()),
                }
            )
            existing_ids.add(rule_id)
            added_rules += 1
        profile["learned_rules"] = rules

    profile["updated_at"] = now_iso()
    save_validated_profile(profile_path, profile)
    status = "duplicate skipped" if duplicate else "merged 1 event"
    print(f"OK: {status}; added_rules={added_rules}; total_events={len(profile.get('learning_events') or [])}")
    return 0


def cmd_export_rules(args: argparse.Namespace) -> int:
    profile = load_profile(resolve_profile_path(args.profile))
    rules = [item for item in (profile.get("learned_rules") or []) if isinstance(item, dict)]
    exported = [rule for rule in rules if is_exportable_rule(rule)]
    skipped = len(rules) - len(exported)

    focus = (profile.get("active_focus") or {}).get("title") or profile.get("sub_direction") or profile.get("major", "")
    policy = (profile.get("prescription") or {}).get("model_policy") or {}
    lines = [
        "## Told You 个人协作规则（仅高置信活跃项）",
        "",
        f"- 当前主攻：{focus}",
        f"- 默认档位：{policy.get('default_tier', 'balanced')} / 思考深度：{policy.get('default_depth', 'medium')}",
        f"- 升级条件：{policy.get('upgrade_when', '长链推理、复杂排错或高风险决策时升级')}",
        "- 复述门禁：执行重要任务前先用 2–3 句复述目标、底线与验真，确认后再动手。",
        "- 上下文交接：跨天或切换会话时只读取与刷新 `active_handoff.md`（≤12 行）。",
    ]
    if exported:
        lines.append("")
        lines.append("### 已验证个人规则")
        for rule in exported:
            conf = rule.get("confidence")
            tag = f"{conf:.2f}" if isinstance(conf, (int, float)) else "confirmed"
            lines.append(f"- [{rule['id']} | {tag}] {rule['rule']}")
    else:
        lines.append("")
        lines.append("- 暂无达到导出阈值（confidence >= 0.7 或已确认）的活跃规则。")

    output = "\n".join(lines) + "\n"
    if args.out:
        atomic_write_text(Path(args.out), output)
        print(f"OK: exported {len(exported)} rule(s) (skipped {skipped}) -> {args.out}")
    else:
        print(output, end="")
        print(f"<!-- exported={len(exported)} skipped={skipped} -->", file=sys.stderr)
    return 0


def cmd_check_graduation(args: argparse.Namespace) -> int:
    profile = load_profile(resolve_profile_path(args.profile))
    snapshots = [
        item["habits_snapshot"]
        for item in (profile.get("daily_reflections") or [])
        if isinstance(item, dict) and isinstance(item.get("habits_snapshot"), dict)
    ]
    recent = snapshots[-3:]
    rules = [item for item in (profile.get("learned_rules") or []) if isinstance(item, dict)]

    ready_to_graduate: list[dict[str, Any]] = []
    regression_warnings: list[dict[str, Any]] = []
    if len(recent) == 3:
        for rule in rules:
            target = rule.get("habit_target")
            if target not in HABITS:
                continue
            scores = [snap.get(target) for snap in recent]
            if not all(isinstance(s, int) for s in scores):
                continue
            if rule.get("status") == "active" and all(s >= 4 for s in scores):
                ready_to_graduate.append({"id": rule["id"], "habit_target": target, "recent_scores": scores, "rule": rule["rule"]})
            elif rule.get("status") == "graduated" and all(s < 3 for s in scores):
                regression_warnings.append({"id": rule["id"], "habit_target": target, "recent_scores": scores, "rule": rule["rule"]})

    report = {
        "snapshot_count": len(snapshots),
        "evaluated_window": len(recent),
        "ready_to_graduate": ready_to_graduate,
        "regression_warnings": regression_warnings,
    }
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Snapshots: {len(snapshots)} (evaluating last {len(recent)})")
        if ready_to_graduate:
            print("Ready to graduate (3 consecutive >=4):")
            for item in ready_to_graduate:
                print(f"- {item['id']} ({item['habit_target']} {item['recent_scores']}): {item['rule']}")
        else:
            print("Ready to graduate: none")
        if regression_warnings:
            print("Regression warnings (graduated rule dropped <3):")
            for item in regression_warnings:
                print(f"- {item['id']} ({item['habit_target']} {item['recent_scores']}): {item['rule']}")
    return 0


def cmd_record_reflection(args: argparse.Namespace) -> int:
    """Record an in-session semantic reflection and optional rule directly into the profile."""
    profile_path = resolve_profile_path(args.profile)
    profile = load_profile(profile_path)
    reflect_date = args.date or date.today().isoformat()

    reflection: dict[str, Any] = {
        "date": reflect_date,
        "summary": args.summary.strip()[:1000],
        "changes": {"in_session": True},
        "next_step": args.next_step.strip()[:500],
    }

    habit_overrides = {habit: getattr(args, habit) for habit in HABITS if getattr(args, habit) is not None}
    if habit_overrides or args.snapshot_current:
        base_radar = dict(profile.get("habits_radar") or {})
        snapshot = {habit: int(habit_overrides.get(habit, base_radar.get(habit, 3))) for habit in HABITS}
        reflection["habits_snapshot"] = snapshot
        profile["habits_radar"] = snapshot

    reflections = list(profile.get("daily_reflections") or [])
    if len(reflections) >= 200:
        reflections = reflections[-199:]
    reflections.append(reflection)
    profile["daily_reflections"] = reflections

    rule_status = "none"
    if args.rule_id and args.rule:
        rules = list(profile.get("learned_rules") or [])
        rule_id = args.rule_id.strip()[:40]
        new_rule: dict[str, Any] = {
            "id": rule_id,
            "rule": args.rule.strip()[:200],
            "habit_target": args.habit_target,
            "source_evidence": args.evidence.strip()[:200],
            "evidence_type": "user_confirmed" if args.confirm else "coach_inferred",
            "confidence": 0.9 if args.confirm else 0.3,
            "status": "active",
            "added_at": reflect_date,
        }
        updated = False
        for index, existing in enumerate(rules):
            if isinstance(existing, dict) and existing.get("id") == rule_id:
                rules[index] = new_rule
                updated = True
                break
        if not updated:
            if len(rules) >= 40:
                print("profile_ops: learned_rules already at maxItems (40); graduate or pause old rules first.", file=sys.stderr)
                return 1
            rules.append(new_rule)
        profile["learned_rules"] = rules
        rule_status = f"{'updated' if updated else 'added'}:{rule_id}(conf={new_rule['confidence']})"

    profile["updated_at"] = now_iso()
    save_validated_profile(profile_path, profile)
    snapshot_count = sum(
        1
        for item in (profile.get("daily_reflections") or [])
        if isinstance(item, dict) and isinstance(item.get("habits_snapshot"), dict)
    )
    print(f"OK: recorded reflection ({reflect_date}); rule={rule_status}; snapshots={snapshot_count}; profile={profile_path}")
    return 0


def cmd_set_rule_status(args: argparse.Namespace) -> int:
    """Update status/confidence of an existing rule without overwriting rule text or added_at."""
    profile_path = resolve_profile_path(args.profile)
    profile = load_profile(profile_path)
    rules = list(profile.get("learned_rules") or [])
    target_id = args.id.strip()
    matched = None
    for rule in rules:
        if isinstance(rule, dict) and rule.get("id") == target_id:
            matched = rule
            break
    if matched is None:
        print(f"profile_ops: rule not found: {target_id}", file=sys.stderr)
        return 1
    matched["status"] = args.status
    if args.confidence is not None:
        matched["confidence"] = float(args.confidence)
    if args.evidence_type:
        matched["evidence_type"] = args.evidence_type
    if args.evidence:
        matched["source_evidence"] = args.evidence.strip()[:200]
    profile["learned_rules"] = rules
    profile["updated_at"] = now_iso()
    save_validated_profile(profile_path, profile)
    print(f"OK: rule '{target_id}' -> status={matched['status']} (confidence={matched.get('confidence', 'default')})")
    return 0


def cmd_update_focus(args: argparse.Namespace) -> int:
    """Update active_focus, maturity_level, and/or model_policy while preserving history."""
    profile_path = resolve_profile_path(args.profile)
    profile = load_profile(profile_path)
    changed: list[str] = []
    today = date.today().isoformat()
    milestones = list(profile.get("milestones") or [])

    if any((args.title, args.track, args.horizon)):
        focus = dict(profile.get("active_focus") or {})
        prev_title = str(focus.get("title") or profile.get("sub_direction") or "未设置")
        new_title = (args.title.strip()[:120] if args.title else prev_title) or "当前主攻"
        if args.track:
            norm_track = NORMALIZED_TRACK[args.track]
            focus["custom_track"] = norm_track
            tracks = list(profile.get("focus_tracks") or [])
            if norm_track not in tracks and len(tracks) < 6:
                tracks.append(norm_track)
                profile["focus_tracks"] = tracks
            presc = dict(profile.get("prescription") or {})
            if presc:
                presc["primary_track"] = norm_track
                presc["active_pack"] = TRACK_TO_PACK[args.track]
                profile["prescription"] = presc
        elif not focus.get("custom_track"):
            focus["custom_track"] = (profile.get("focus_tracks") or ["learning"])[0]
        focus["title"] = new_title
        focus["horizon"] = (args.horizon.strip()[:60] if args.horizon else str(focus.get("horizon") or "本阶段"))
        if args.reason:
            focus["switch_reason"] = args.reason.strip()[:200]
        focus["updated_at"] = now_iso()
        profile["active_focus"] = focus
        changed.append(f"focus={new_title}")
        if args.title and new_title != prev_title:
            if len(milestones) >= 30:
                milestones = milestones[-29:]
            milestones.append(
                {
                    "date": today,
                    "event_type": "direction_pivot",
                    "title": f"方向切换：{new_title}"[:120],
                    "detail": (args.reason.strip() or f"由「{prev_title}」切换至「{new_title}」，保留历史习惯与规则。")[:240],
                    "status": "done",
                }
            )

    if args.maturity:
        prev_level = str(profile.get("maturity_level") or "L1_starter")
        profile["maturity_level"] = args.maturity
        changed.append(f"maturity={args.maturity}")
        if args.maturity != prev_level:
            if len(milestones) >= 30:
                milestones = milestones[-29:]
            milestones.append(
                {
                    "date": today,
                    "event_type": "level_up",
                    "title": f"阶段跃迁：{prev_level} -> {args.maturity}"[:120],
                    "detail": (args.reason.strip() or f"通过真实复盘与规则沉淀跃迁至 {args.maturity}。")[:240],
                    "status": "done",
                }
            )

    if any((args.default_tier, args.default_depth, args.upgrade_when)):
        presc = dict(profile.get("prescription") or {})
        policy = dict(presc.get("model_policy") or {})
        if args.default_tier:
            policy["default_tier"] = args.default_tier
        if args.default_depth:
            policy["default_depth"] = args.default_depth
        if args.upgrade_when:
            policy["upgrade_when"] = args.upgrade_when.strip()[:500]
        presc["model_policy"] = policy
        profile["prescription"] = presc
        changed.append(f"model_policy={policy.get('default_tier')}/{policy.get('default_depth')}")

    if not changed:
        print("profile_ops: update-focus requires at least one field to update.", file=sys.stderr)
        return 1

    profile["milestones"] = milestones
    profile["updated_at"] = now_iso()
    save_validated_profile(profile_path, profile)
    print(f"OK: updated ({', '.join(changed)}); profile={profile_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a valid minimal profile (defaults to ~/.told-you/profile.json)")
    p_init.add_argument("--out", default=None, help="Output profile JSON path (defaults to ~/.told-you/profile.json)")
    p_init.add_argument("--handoff", help="Optional active_handoff.md path to initialize (<=12 lines)")
    p_init.add_argument("--stage", choices=STAGES, default="self_learner")
    p_init.add_argument("--major", default="通用任务", help="Major, domain, or job role")
    p_init.add_argument("--sub-direction", default="", help="Specific topic or task focus")
    p_init.add_argument("--focus", default="", help="Current active_focus title")
    p_init.add_argument("--primary-track", choices=PRIMARY_TRACKS, default="learning")
    p_init.add_argument("--pack", default="", help="Optional capability pack slug")
    p_init.add_argument("--agents", default="Claude Code", help="Comma-separated agent names")
    p_init.add_argument("--os", choices=("windows", "macos", "linux"), default="")
    p_init.add_argument("--horizon", default="本阶段")
    for habit in HABITS:
        p_init.add_argument(f"--{habit.replace('_', '-')}", dest=habit, type=int, choices=(1, 2, 3, 4, 5), default=2)
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_rule = sub.add_parser("add-rule", help="Add or update a learned rule and validate")
    p_rule.add_argument("--profile", default=None, help="Profile JSON path (defaults to ~/.told-you/profile.json)")
    p_rule.add_argument("--id", required=True)
    p_rule.add_argument("--rule", required=True)
    p_rule.add_argument("--habit-target", choices=HABITS, required=True)
    p_rule.add_argument("--evidence", required=True)
    p_rule.add_argument("--confidence", type=float, default=0.3)
    p_rule.add_argument("--evidence-type", choices=("user_confirmed", "coach_inferred"), default="coach_inferred")
    p_rule.add_argument("--status", choices=("active", "paused", "graduated"), default="active")
    p_rule.add_argument("--date", default="")
    p_rule.set_defaults(func=cmd_add_rule)

    p_reflect = sub.add_parser("record-reflection", help="Record an in-session semantic reflection and optional rule")
    p_reflect.add_argument("--profile", default=None, help="Profile JSON path (defaults to ~/.told-you/profile.json)")
    p_reflect.add_argument("--summary", required=True, help="Concise takeaway/reflection summary")
    p_reflect.add_argument("--next-step", required=True, help="Next concrete action")
    p_reflect.add_argument("--date", default="", help="YYYY-MM-DD (defaults to today)")
    p_reflect.add_argument("--rule-id", default="", help="Optional rule ID to upsert")
    p_reflect.add_argument("--rule", default="", help="Optional rule text to upsert")
    p_reflect.add_argument("--habit-target", choices=HABITS, default="prompt_clarity")
    p_reflect.add_argument("--evidence", default="in-session reflection")
    p_reflect.add_argument("--confirm", action="store_true", help="Mark rule as user_confirmed (confidence 0.9)")
    p_reflect.add_argument("--snapshot-current", action="store_true", help="Record current habits_radar as habits_snapshot even when no per-habit score override is passed")
    for habit in HABITS:
        p_reflect.add_argument(f"--{habit.replace('_', '-')}", dest=habit, type=int, choices=(1, 2, 3, 4, 5), default=None)
    p_reflect.set_defaults(func=cmd_record_reflection)

    p_status = sub.add_parser("set-rule-status", help="Change an existing rule's status (active/paused/graduated) without overwriting text or added_at")
    p_status.add_argument("--profile", default=None, help="Profile JSON path (defaults to ~/.told-you/profile.json)")
    p_status.add_argument("--id", required=True)
    p_status.add_argument("--status", choices=("active", "paused", "graduated"), required=True)
    p_status.add_argument("--confidence", type=float, default=None)
    p_status.add_argument("--evidence-type", choices=("user_confirmed", "coach_inferred"), default="")
    p_status.add_argument("--evidence", default="")
    p_status.set_defaults(func=cmd_set_rule_status)

    p_focus = sub.add_parser("update-focus", help="Update active_focus, maturity_level, or model_policy while preserving history")
    p_focus.add_argument("--profile", default=None, help="Profile JSON path (defaults to ~/.told-you/profile.json)")
    p_focus.add_argument("--title", default="")
    p_focus.add_argument("--track", choices=PRIMARY_TRACKS, default="")
    p_focus.add_argument("--horizon", default="")
    p_focus.add_argument("--reason", default="")
    p_focus.add_argument("--maturity", choices=("L1_starter", "L2_builder", "L3_architect", "L3_launch"), default="")
    p_focus.add_argument("--default-tier", choices=("light", "balanced", "flagship"), default="")
    p_focus.add_argument("--default-depth", choices=("off", "low", "medium", "high"), default="")
    p_focus.add_argument("--upgrade-when", default="")
    p_focus.set_defaults(func=cmd_update_focus)

    p_merge = sub.add_parser("merge-draft", help="Merge an offline learning_event_draft.json into profile")
    p_merge.add_argument("--profile", default=None, help="Profile JSON path (defaults to ~/.told-you/profile.json)")
    p_merge.add_argument("--draft", required=True)
    p_merge.add_argument("--platform", default="")
    p_merge.add_argument("--agent", default="")
    p_merge.add_argument("--due-date", default=None)
    p_merge.add_argument("--include-rules", action="store_true", help="Import candidate correction rules at confidence 0.3")
    p_merge.add_argument("--confirm-rules", action="store_true", help="Import candidate correction rules as user_confirmed (0.9)")
    p_merge.set_defaults(func=cmd_merge_draft)

    p_export = sub.add_parser("export-rules", help="Export high-confidence active rules for AGENTS.md / CLAUDE.md")
    p_export.add_argument("--profile", default=None, help="Profile JSON path (defaults to ~/.told-you/profile.json)")
    p_export.add_argument("--out", help="Optional file path; defaults to stdout")
    p_export.set_defaults(func=cmd_export_rules)

    p_grad = sub.add_parser("check-graduation", help="Check active rules eligible for graduation (3 consecutive >=4 snapshots)")
    p_grad.add_argument("--profile", default=None, help="Profile JSON path (defaults to ~/.told-you/profile.json)")
    p_grad.add_argument("--json", action="store_true")
    p_grad.set_defaults(func=cmd_check_graduation)

    return parser


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"profile_ops: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
