#!/usr/bin/env python3
"""Validate the Told You skill, examples, evals, and XSS hardening."""

from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
import struct
import sys
import tempfile
from pathlib import Path
from typing import Any

try:
    from .profile_contract import is_type, validate_profile, validate_value
except ImportError:  # direct script execution
    from profile_contract import is_type, validate_profile, validate_value
ROOT = Path(__file__).resolve().parent.parent
ERRORS: list[str] = []
CHECKS = 0


def check(condition: bool, message: str) -> None:
    global CHECKS
    CHECKS += 1
    if not condition:
        ERRORS.append(message)


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        ERRORS.append(f"Cannot read valid JSON from {path}: {exc}")
        return None


def parse_frontmatter(text: str) -> dict[str, str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}
    result: dict[str, str] = {}
    for line in lines[1:end]:
        if ":" not in line or line.startswith(" "):
            continue
        key, value = line.split(":", 1)
        result[key.strip()] = value.strip().strip('"').strip("'")
    return result



def validate_skill_md() -> None:
    path = ROOT / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    check(len(text.splitlines()) < 120, "SKILL.md must be fewer than 120 lines")
    check("\ufffd" not in text, "SKILL.md contains U+FFFD")
    meta = parse_frontmatter(text)
    check(meta.get("name") == "told-you", "SKILL.md name must be told-you")
    check(
        bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta.get("name", "")))
        and len(meta.get("name", "")) <= 64,
        "SKILL.md name must be lowercase hyphenated and at most 64 characters",
    )
    description = meta.get("description", "")
    check(bool(description), "SKILL.md description is required")
    check(len(description) <= 1024, "SKILL.md description exceeds 1024 characters")
    check(not re.search(r"<[^>]+>", description), "SKILL.md description must not contain XML/HTML tags")
    check("Use when" in description, "SKILL.md description must include 'Use when'")
    check("触发词" in description, "SKILL.md description must include Chinese trigger words")
    check("AI usage coach" in description, "SKILL.md description must include English triggers")
    check(meta.get("license") == "MIT", "SKILL.md license must be MIT")
    compatibility = meta.get("compatibility", "")
    check(bool(compatibility), "SKILL.md compatibility is required")
    check(len(compatibility) <= 500, "SKILL.md compatibility exceeds 500 characters")
    check("metadata" in meta, "SKILL.md metadata is required")
    check(bool(re.search(r"(?m)^metadata:\s*\n\s+version:\s*[\"']?0\.4\.0[\"']?\s*$", text)), "SKILL.md metadata.version must be 0.4.0")
    for phrase in [
        "CRITICAL", "Paraphrase Gate", "experts/diagnoser.md", "experts/copilot.md", "experts/evolver.md",
        "一次只加载一位专家", "最多挂载一份", "active_handoff.md", "≤15 行", "scripts/scan_workspace.py",
        "Evidence & Boundary Protocol", "冷热上下文", "真实 URL", "离线学科基线", "scripts/render_dashboard.py",
        "dashboard.html", "told-you 建档", "told-you 复盘", "told-you 改指令", "told-you 换方向",
    ]:
        check(phrase in text, f"SKILL.md missing required v0.4 marker: {phrase}")


def validate_references() -> None:
    for name in ["tracks_student.md", "model_thinking_guide.md", "growth_playbook.md", "review_playbook.md"]:
        path = ROOT / "references" / name
        check(path.is_file(), f"Missing reference: {path}")
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        check("## TOC" in "\n".join(text.splitlines()[:8]), f"{name} must start with a TOC")
        check("\ufffd" not in text, f"{name} contains U+FFFD")
    tracks = (ROOT / "references" / "tracks_student.md").read_text(encoding="utf-8")
    for phrase in [
        "本科生 × 三赛道",
        "研究生 × 三赛道",
        "目录规范",
        "会话切分法则",
        "工学",
        "理学",
        "医学与农学",
        "经管法",
        "人文社科",
        "模糊指令改写示例",
    ]:
        check(phrase in tracks, f"tracks_student.md missing section: {phrase}")

    growth = (ROOT / "references" / "growth_playbook.md").read_text(encoding="utf-8")
    for phrase in ["L1", "L2", "L3", "L3_launch", "方向切换", "learned_rules", "个人 Skill", "Pearson", "学情会话复盘", "毕业去向规划", "30/60/90", "晋级到 L2", "晋级到 L3", "Rule Hygiene", "连续 3 次", "graduated"]:
        check(phrase in growth, f"growth_playbook.md missing section: {phrase}")

def validate_schema_and_examples() -> None:
    schema_path = ROOT / "schemas" / "profile.schema.json"
    schema = load_json(schema_path)
    check(isinstance(schema, dict), "profile.schema.json must be an object")
    if not isinstance(schema, dict):
        return
    check(schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema", "Schema draft must be 2020-12")
    check(schema.get("type") == "object", "Profile schema root must be object")
    habits_schema = schema.get("properties", {}).get("habits_radar", {})
    check(habits_schema.get("additionalProperties") is False, "habits_radar must reject unknown keys")
    expected_habits = {
        "model_selection", "thinking_control", "workspace_hygiene", "session_context", "prompt_clarity"
    }
    check(expected_habits <= set(habits_schema.get("properties", {})), "habits_radar must define all five dimensions")
    required = set(schema.get("required", []))
    expected_required = {
        "schema_version", "stage", "major", "sub_direction", "os", "agents", "track_weights",
        "habits_radar", "research_sources", "daily_reflections", "prescription",
    }
    check(expected_required <= required, "Profile schema is missing core required fields")
    for optional in ["maturity_level", "active_focus", "learned_rules", "milestones", "learning_events", "launch_plan"]:
        check(optional in schema.get("properties", {}), f"Profile schema missing growth field: {optional}")
        check(optional not in required, f"Growth field must remain optional for v0.1 compatibility: {optional}")
    reflection_props = schema.get("properties", {}).get("daily_reflections", {}).get("items", {}).get("properties", {})
    check("habits_snapshot" in reflection_props, "daily_reflections must support habits_snapshot")
    launch = schema.get("properties", {}).get("launch_plan", {})
    launch_milestone = launch.get("properties", {}).get("milestones", {}).get("items", {})
    check("acceptance" in launch_milestone.get("required", []), "launch_plan milestones must require acceptance")
    check("acceptance" in launch_milestone.get("properties", {}), "launch_plan milestones must define acceptance")
    check({"string", "null"} <= {item.get("type") for item in launch_milestone.get("properties", {}).get("due_date", {}).get("anyOf", [])}, "launch_plan due_date must allow null")
    rule_props = schema.get("properties", {}).get("learned_rules", {}).get("items", {}).get("properties", {})
    confidence_schema = rule_props.get("confidence", {})
    check(confidence_schema.get("type") == "number", "learned_rules.confidence must be numeric")
    check(confidence_schema.get("minimum") == 0 and confidence_schema.get("maximum") == 1, "learned_rules.confidence must be between 0 and 1")
    grad_l2 = load_json(ROOT / "examples" / "grad_l2_profile.json")
    confidence_base = copy.deepcopy(grad_l2) if isinstance(grad_l2, dict) else copy.deepcopy(profile)
    confidence_base["learned_rules"] = [{
        "id": "confidence-test", "rule": "先附材料再提问", "habit_target": "prompt_clarity",
        "source_evidence": "validator confidence regression", "status": "active", "added_at": "2026-12-09"
    }]
    check(not validate_profile(confidence_base, schema_path), "Legacy rule without confidence must remain valid")
    for value in [0, 0.7, 1]:
        candidate = copy.deepcopy(confidence_base)
        candidate["learned_rules"][0]["confidence"] = value
        check(not validate_profile(candidate, schema_path), f"Rule confidence {value!r} must be valid")
    for value in [-0.01, 1.01, "0.9", True]:
        candidate = copy.deepcopy(confidence_base)
        candidate["learned_rules"][0]["confidence"] = value
        check(bool(validate_profile(candidate, schema_path)), f"Rule confidence {value!r} must be rejected")
    for name in ["undergrad_cs_profile.json", "grad_l2_profile.json", "grad_research_profile.json", "career_launch_profile.json"]:
        path = ROOT / "examples" / name
        profile = load_json(path)
        check(isinstance(profile, dict), f"{name} must contain an object")
        if isinstance(profile, dict):
            errors = validate_value(profile, schema, name)
            check(not errors, f"{name} schema errors: {'; '.join(errors)}")
            weights = profile.get("track_weights", {})
            if all(isinstance(weights.get(key), (int, float)) for key in ["homework", "ppt_writing", "research"]):
                total = sum(weights[key] for key in ["homework", "ppt_writing", "research"])
                check(abs(total - 1.0) < 1e-9, f"{name} track_weights must sum to 1.0")

    undergrad = load_json(ROOT / "examples" / "undergrad_cs_profile.json")
    grad = load_json(ROOT / "examples" / "grad_research_profile.json")
    grad_l2 = load_json(ROOT / "examples" / "grad_l2_profile.json")
    check(isinstance(grad_l2, dict) and grad_l2.get("maturity_level") == "L2_builder", "Grad L2 demo example must demonstrate L2_builder growth")
    check(isinstance(grad_l2, dict) and "launch_plan" not in grad_l2, "Grad L2 demo example must not contain a launch plan")
    check(isinstance(undergrad, dict) and "maturity_level" not in undergrad, "Undergrad example must remain a v0.1.0 profile")
    check(isinstance(grad, dict) and grad.get("maturity_level") == "L3_launch", "Grad example must demonstrate L3_launch growth")
    if isinstance(grad, dict):
        check(len(grad.get("learned_rules", [])) >= 3, "Grad example needs at least 3 learned rules")
        check(len(grad.get("milestones", [])) >= 2, "Grad example needs at least 2 milestones")
        check(sum("habits_snapshot" in item for item in grad.get("daily_reflections", [])) >= 4, "Grad example needs at least 4 habit snapshots")

        check(len(grad.get("learning_events", [])) >= 3, "Grad example needs at least 3 learning events")
        check(bool(grad.get("launch_plan")), "Grad example needs a launch plan")
    career = load_json(ROOT / "examples" / "career_launch_profile.json")
    check(isinstance(career, dict) and career.get("maturity_level") == "L3_launch", "Career example must demonstrate L3_launch growth")
    for example in [grad_l2, grad, career]:
        if isinstance(example, dict):
            check(all(isinstance(rule.get("confidence"), (int, float)) for rule in example.get("learned_rules", [])), "v0.4 examples must demonstrate rule confidence")
    check(isinstance(career, dict) and len(career.get("launch_plan", {}).get("milestones", [])) >= 6, "Career example needs 30/60/90 day milestones")
def validate_evals() -> None:
    trigger = load_json(ROOT / "evals" / "trigger_evals.json")
    check(isinstance(trigger, dict), "trigger_evals.json must be an object")
    if isinstance(trigger, dict):
        check(trigger.get("skill_name") == "told-you", "trigger_evals.json skill_name must be told-you")
        evals = trigger.get("evals", [])
        check(isinstance(evals, list) and len(evals) >= 12, "Need at least 12 trigger evals")
        check(any(item.get("should_trigger") is True for item in evals if isinstance(item, dict)), "Trigger evals need positive cases")
        check(any(item.get("should_trigger") is False for item in evals if isinstance(item, dict)), "Trigger evals need negative cases")
        ids = [item.get("id") for item in evals if isinstance(item, dict)]
        check(len(ids) == len(set(ids)), "Trigger eval IDs must be unique")
        for item in evals:
            check(isinstance(item, dict) and bool(item.get("id")) and bool(item.get("prompt")) and isinstance(item.get("should_trigger"), bool), "Each trigger eval needs id, prompt, and boolean should_trigger")
    behavior = load_json(ROOT / "evals" / "behavior_evals.json")
    check(isinstance(behavior, dict), "behavior_evals.json must be an object")
    if isinstance(behavior, dict):
        check(behavior.get("skill_name") == "told-you", "behavior_evals.json skill_name must be told-you")
        evals = behavior.get("evals", [])
        eval_ids = {item.get("id") for item in evals if isinstance(item, dict)}
        for required_id in [
            "behavior-undergrad-homework",
            "behavior-undergrad-ppt-writing",
            "behavior-grad-research",
            "behavior-daily-reflection",
            "behavior-vague-prompt-grill",
            "behavior-session-repair",
            "behavior-direction-pivot",
            "behavior-growth-rule-distillation",
            "behavior-no-forced-coaching",
            "behavior-offline-research-refusal",
            "behavior-study-reflection",
            "behavior-graduation-planning",
            "behavior-expert-diagnoser",
            "behavior-expert-copilot",
            "behavior-expert-evolver",
        ]:
            check(required_id in eval_ids, f"behavior_evals.json missing scenario: {required_id}")
        check(isinstance(evals, list) and len(evals) >= 4, "Need at least 4 behavior evals")
        check(len(eval_ids) == len(evals), "Behavior eval IDs must be unique")
        for item in evals:
            check(isinstance(item, dict) and bool(item.get("id")) and bool(item.get("prompt")), "Each behavior eval needs id and prompt")
            assertions = item.get("assertions", []) if isinstance(item, dict) else []
            check(isinstance(assertions, list) and bool(assertions), "Each behavior eval needs assertions")
            for assertion in assertions:
                check(isinstance(assertion, dict) and bool(assertion.get("id")) and bool(assertion.get("text")), "Each assertion needs id and text")

def validate_template() -> None:
    path = ROOT / "templates" / "dashboard.template.html"
    text = path.read_text(encoding="utf-8")
    check(text.count("__PROFILE_JSON__") == 1, "Template must contain one profile marker")
    check(not re.search(r"(?:src|href)\s*=\s*['\"]https?://", text, re.I), "Template must not load external HTTP resources")
    check("@import" not in text.lower(), "Template must not use CSS @import")
    check("\ufffd" not in text, "Template contains U+FFFD")
    for marker in [
        'id="knowledge-graph"', 'id="correlation-panel"', 'id="maturity-pill"', 'id="focus-pill"',
        'id="view-growth"', 'id="add-rule-form"', 'id="rule-list"', 'id="milestone-timeline"',
        'id="export-profile"', 'data-copy="agents"',
        'data-copy="claude"', 'data-copy="cursorrules"', 'data-copy="handoff"',
        'data-copy="win"', 'data-copy="mac"', 'id="habit-editors"',
        'id="review-form"', 'id="review-events"',
        'id="future-form"', 'id="future-status"', 'id="future-milestones"',
    ]:
        check(marker in text, f"Template missing interaction marker: {marker}")
    make_svg = re.search(r"function makeSvg\([^)]*\)\s*\{(.*?)\n\}", text, re.S)
    check(bool(make_svg), "Could not locate makeSvg function")
    if make_svg:
        body = make_svg.group(1)
        check('if (key === "textContent") node.textContent = String(value ?? "");' in body, "makeSvg must assign textContent inside the function")
        check('else if (value !== null && value !== undefined) node.setAttribute(key, String(value));' in body, "makeSvg must use setAttribute for ordinary attributes")
    check('py "<skill-root>/scripts/render_dashboard.py"' in text and 'python3 "<skill-root>/scripts/render_dashboard.py"' in text, "Exported rules must use cross-platform skill-root paths")
    check('"- 修改画像后运行 scripts/render_dashboard.py' not in text, "Exported rules must not use a bare render script path")

    check(not re.search(r"\b(?:innerHTML|outerHTML|insertAdjacentHTML)\b", text), "Dashboard must not use unsafe HTML insertion APIs")
    check('inferHabitSnapshot' not in text, "Review form must not infer habit-score changes without explicit evidence")
    check('const snapshot = {...state.habits_radar};' in text, "Review form must keep habit scores unchanged")
    check('evidence_type:"user_confirmed"' in text, "Manual rules must use a schema-valid evidence_type")
    check('confidence:0.9' in text, "Manual rules must default to confidence 0.9")
    check('置信度未标注' in text and 'confidenceLabel' in text and '已固化' in text and '观察中' in text, "Rule cards must show confidence badges")
    check('rule.confidence === undefined || rule.confidence >= 0.7 || rule.evidence_type === "user_confirmed"' in text, "Rule exports must apply the confidence policy")
    handoff_template = ROOT / "templates" / "active_handoff.template.md"
    check(handoff_template.is_file(), "Missing templates/active_handoff.template.md")
    if handoff_template.is_file():
        check(len(handoff_template.read_text(encoding="utf-8").splitlines()) <= 15, "active_handoff.template.md must be at most 15 lines")
    check('if (state.maturity_level === "L3_architect") state.maturity_level = "L3_launch";' in text, "Launch planning must not promote L2 users automatically")
    for marker in ["实测相关性", "先验结构传导", "pearson", "learned_rules", "habits_snapshot", "learning_events", "launch_plan", "L3_launch", "launchDraft", "confirm-future", "日期已留待确认", "复盘记录或里程碑已达上限", "state.milestones.length < 30", "habitReadyToGraduate", "建议毕业", "规则已毕业并移出跨 Agent 规则包"]:
        check(marker in text, f"Dashboard missing growth/correlation marker: {marker}")
    check('class="graph-mobile-hint"' in text and "窄屏可左右滑动查看完整图谱" in text, "Dashboard must include the narrow-screen graph hint")

def validate_branding() -> None:
    legacy_terms = ["student" + "-ai-coach", "端" + "砚", "书" + "生", "墨" + "砚"]
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8"
    )
    check(result.returncode == 0, "Could not list tracked files for branding scan")
    files = [item for item in result.stdout.split("\0") if item]
    check(bool(files), "Branding scan found no tracked files")
    for relative in files:
        path = ROOT / relative
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for term in legacy_terms:
            check(term not in text, f"Legacy brand residue {term!r} remains in {relative}")
    check("name: told-you" in (ROOT / "SKILL.md").read_text(encoding="utf-8"), "SKILL.md must use the told-you name")
    check("Told You" in (ROOT / "README.md").read_text(encoding="utf-8"), "README.md must use the Told You display name")
    check("Told You" in (ROOT / "templates" / "dashboard.template.html").read_text(encoding="utf-8"), "Dashboard must use the Told You display name")
    ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for pattern in ["*.pem", "*.key", "secrets*", "credentials*"]:
        check(pattern in ignore, f".gitignore missing sensitive-file pattern: {pattern}")


def validate_invalid_profile() -> None:
    profile = load_json(ROOT / "examples" / "undergrad_cs_profile.json")
    if not isinstance(profile, dict):
        return
    invalid_cases: list[tuple[str, dict[str, Any]]] = []
    missing_version = copy.deepcopy(profile)
    missing_version.pop("schema_version", None)
    invalid_cases.append(("missing schema_version", missing_version))
    bad_habits = copy.deepcopy(profile)
    bad_habits["habits_radar"]["<script>alert(1)</script>"] = 5
    bad_habits["habits_radar"]["thinking_control"] = 6
    invalid_cases.append(("malicious habit key and out-of-range score", bad_habits))
    bad_habit_value = copy.deepcopy(profile)
    bad_habit_value["habits_radar"]["model_selection"] = "<script>alert(1)</script>"
    invalid_cases.append(("malicious habit value", bad_habit_value))
    bad_datetime = copy.deepcopy(profile)
    bad_datetime["updated_at"] = "not-a-dateTbad"
    datetime_errors = validate_profile(bad_datetime, ROOT / "schemas" / "profile.schema.json")
    check(any("updated_at" in error and "invalid date-time" in error for error in datetime_errors), "Invalid updated_at must be rejected by validate_profile")
    invalid_cases.append(("invalid updated_at", bad_datetime))
    compact_date = copy.deepcopy(profile)
    compact_date["daily_reflections"][0]["date"] = "20261208"
    invalid_cases.append(("compact non-ISO date", compact_date))
    naive_datetime = copy.deepcopy(profile)
    naive_datetime["updated_at"] = "2026-12-08T00:00"
    invalid_cases.append(("date-time without timezone", naive_datetime))
    too_many_rules = copy.deepcopy(profile)
    too_many_rules["learned_rules"] = [{
        "id": f"rule-{index}", "rule": "先附材料再提问", "habit_target": "prompt_clarity",
        "source_evidence": "validator maxItems regression", "status": "active", "added_at": "2026-12-08"
    } for index in range(41)]
    max_items_errors = validate_profile(too_many_rules, ROOT / "schemas" / "profile.schema.json")
    check(any("learned_rules" in error and "too many items" in error for error in max_items_errors), "learned_rules maxItems must be enforced")
    invalid_cases.append(("learned_rules exceeds maxItems", too_many_rules))
    for value in [-0.01, 1.01, "0.9", True]:
        bad_confidence = copy.deepcopy(profile)
        bad_confidence["learned_rules"] = [{
            "id": "bad-confidence", "rule": "先附材料再提问", "habit_target": "prompt_clarity",
            "source_evidence": "validator invalid confidence", "status": "active", "added_at": "2026-12-09",
            "confidence": value,
        }]
        invalid_cases.append((f"invalid rule confidence {value!r}", bad_confidence))

    for label, invalid in invalid_cases:
        with tempfile.TemporaryDirectory(prefix="told-you-invalid-") as temp:
            temp_path = Path(temp)
            profile_path = temp_path / "invalid.json"
            out_path = temp_path / "dashboard.html"
            profile_path.write_text(json.dumps(invalid, ensure_ascii=False), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "render_dashboard.py"), "--profile", str(profile_path), "--out", str(out_path)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            check(result.returncode != 0, f"Invalid profile was accepted: {label}")
            check(not out_path.exists(), f"Invalid profile produced dashboard.html: {label}")
            check("Profile validation failed" in result.stderr, f"Invalid profile error was not explicit: {label}")



def validate_xss() -> None:
    profile = load_json(ROOT / "examples" / "undergrad_cs_profile.json")
    if not isinstance(profile, dict):
        return
    malicious = copy.deepcopy(profile)
    payloads = [
        "<script>alert(1)</script>",
        '</script><script>alert(2)</script>',
        '\"><img src=x onerror=alert(3)>',
    ]
    malicious["major"] = payloads[0]
    malicious["sub_direction"] = payloads[1]
    malicious["agents"] = [payloads[2]]
    malicious["research_sources"] = [{
        "title": payloads[0],
        "url": "https://example.com/?q=" + payloads[1],
        "accessed_at": "2026-12-08",
        "is_offline_baseline": False,
        "notes": payloads[2],
    }]
    malicious["active_focus"] = {
        "title": payloads[0], "custom_track": "research", "horizon": payloads[1],
        "switch_reason": payloads[2], "updated_at": "2026-12-08T00:00:00Z"
    }
    malicious["learned_rules"] = [{
        "id": "rule-xss", "rule": payloads[0], "habit_target": "prompt_clarity",
        "source_evidence": payloads[1], "status": "active", "added_at": "2026-12-08"
    }]
    malicious["milestones"] = [{
        "date": "2026-12-08", "event_type": "rule_milestone", "title": payloads[0], "detail": payloads[1]
    }]
    malicious["learning_events"] = [{
        "date": "2026-12-08", "source": "conversation", "platform": payloads[0], "agent": payloads[1],
        "notes": payloads[2], "takeaways": [payloads[0]], "blocks": [payloads[1]],
        "evidence": [payloads[2]], "next_step": {"action": payloads[0], "owner": "我", "due_date": "2026-12-09", "status": "pending"}
    }]
    malicious["launch_plan"] = {
        "grad_track": "employment", "employment": True, "current_offer": False,
        "current_internship": False, "current_project": True, "target_industry": payloads[0],
        "weekly_hours": 8, "horizon_days": 90,
        "milestones": [{"title": payloads[0], "due_date": None, "status": "pending", "acceptance": payloads[1]}],
        "gap_analysis": [payloads[1]],
        "direction_options": [{"title": payloads[0], "fit": payloads[1], "next_step": payloads[2]}]
    }
    with tempfile.TemporaryDirectory(prefix="told-you-") as temp:
        temp_path = Path(temp)
        profile_path = temp_path / "malicious.json"
        out_path = temp_path / "dashboard.html"
        profile_path.write_text(json.dumps(malicious, ensure_ascii=False), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "render_dashboard.py"), "--profile", str(profile_path), "--out", str(out_path)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        check(result.returncode == 0, f"Malicious profile render failed: {result.stderr.strip()}")
        if result.returncode != 0 or not out_path.is_file():
            return
        html = out_path.read_text(encoding="utf-8")
        for payload in payloads:
            check(payload not in html, f"Raw XSS payload leaked into HTML: {payload}")
        check("\\u003cscript\\u003e" in html, "Inline JSON did not escape opening script tag")
        check("\\u003c/script\\u003e" in html, "Inline JSON did not escape closing script tag")
        check("\ufffd" not in html, "Rendered malicious dashboard contains U+FFFD")
        match = re.search(r"const PROFILE = (.*?);\nconst state", html, re.S)
        check(bool(match), "Could not locate inline profile JSON")
        if match:
            try:
                restored = json.loads(match.group(1))
                check(restored == malicious, "Escaped inline JSON did not round-trip correctly")
            except json.JSONDecodeError as exc:
                check(False, f"Inline profile JSON is invalid after escaping: {exc}")



def validate_readme() -> None:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    for phrase in ["一键让你的 AI Agent 自动安装", "install_skill.py", "首次建档", "日常复盘与规则沉淀", "方向切换", "模糊指令改写", "学情会话复盘", "毕业去向规划", "dashboard.html", "L1", "L3_launch", "知识图谱", "commands/told-you.md", "/told-you", "distill_conversation.py", "review_playbook.md", "career_launch_profile.json", "0 代码经验", "只需打 `/told-you`", "https://github.com/like11ey/told-you.git", "npx skills add like11ey/told-you", "五层架构", "目标驱动四心法", "Fresh-Eye"]:
        check(phrase in text, f"README.md missing required usage content: {phrase}")
    check(not re.search(r"变更历史|修订记录|Changelog", text, re.I), "README.md must not contain a change history")
    check('python3 -B scripts/install_skill.py' in text, "README must include macOS/Linux installer commands")
    for pattern in [".env*", "*.pem", "*.key", "secrets*", "credentials*"]:
        check(pattern in text, f"README missing sensitive exclusion: {pattern}")


def validate_install_skill() -> None:
    script = ROOT / "scripts" / "install_skill.py"
    check(script.is_file(), "Missing scripts/install_skill.py")
    if not script.is_file():
        return
    source_text = script.read_text(encoding="utf-8")
    targets_match = re.search(r"INSTALL_TARGETS\s*=\s*\(([^)]*)\)", source_text)
    check(bool(targets_match), "install_skill.py must define INSTALL_TARGETS")
    if targets_match:
        declared = re.findall(r"[\"']([a-z]+)[\"']", targets_match.group(1))
        check(declared == ["claude", "antigravity", "cursor", "codex", "pi", "workbuddy"], "INSTALL_TARGETS must contain exactly six installable targets")
    for pattern in [".env*", "*.pem", "*.key", "secrets*", "credentials*"]:
        check(pattern in source_text, f"install_skill.py missing sensitive exclusion: {pattern}")

    with tempfile.TemporaryDirectory(prefix="told-you-install-") as temp:
        temp_path = Path(temp)
        home = temp_path / "home"
        workspace = temp_path / "workspace"
        workspace.mkdir()
        base = [sys.executable, "-B", str(script), "--home", str(home), "--workspace", str(workspace)]

        def run(*args: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(base + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace")

        auto_empty = run("--target", "auto")
        check(auto_empty.returncode == 2, "--target auto must fail clearly when no Agent root exists")
        check("KeyError" not in auto_empty.stderr, "--target auto must not raise KeyError")
        for target in ["claude", "antigravity", "cursor", "codex", "pi", "workbuddy"]:
            check(target in auto_empty.stderr, f"--target auto error must list target: {target}")

        (home / ".claude").mkdir(parents=True)
        auto_detected = run("--target", "auto")
        check(auto_detected.returncode == 0, f"--target auto did not select claude: {auto_detected.stderr.strip()}")
        installed = home / ".claude" / "skills" / "told-you"
        check((installed / "SKILL.md").is_file(), "--target auto did not install claude")

        all_dry = run("--target", "all", "--dry-run")
        check(all_dry.returncode == 0, f"--target all --dry-run failed: {all_dry.stderr.strip()}")
        check("KeyError" not in all_dry.stderr, "--target all must not raise KeyError")
        for target in ["claude", "antigravity", "cursor", "codex", "pi", "workbuddy"]:
            check(target in all_dry.stdout, f"--target all --dry-run missing target: {target}")

        repeated = run("--target", "claude")
        check(repeated.returncode != 0, "Repeated install without --force must fail")
        check("--force" in repeated.stderr + repeated.stdout, "Repeated install error must mention --force")
        forced = run("--target", "claude", "--force")
        check(forced.returncode == 0, f"Forced reinstall failed: {forced.stderr.strip()}")
        check(not list(installed.rglob("__pycache__")), "Installed skill must not contain __pycache__")
        check((installed / "docs" / "told-you-command.md").is_file(), "Installed skill must include command documentation")
        check(not (installed / "docs" / "demo").exists(), "Installer must exclude docs/demo showcase HTML")
        check(not (installed / "docs" / "index.html").exists(), "Installer must exclude docs/index.html landing page")
        check((installed / "templates" / "learning_brief.template.md").is_file(), "Installed skill must include the learning brief template")
        check((installed / "templates" / "launch_plan.template.md").is_file(), "Installed skill must include the launch plan template")
        check((installed / "references" / "review_playbook.md").is_file(), "Installed skill must include the review playbook")
        for expert in ["diagnoser.md", "copilot.md", "evolver.md"]:
            check((installed / "experts" / expert).is_file(), f"Installed skill must include experts/{expert}")
        for pack in ["learning-and-mastery.md", "writing-and-presentation.md", "research-and-synthesis.md", "coding-and-building.md", "career-and-decisions.md", "knowledge-and-workflow.md"]:
            check((installed / "references" / "packs" / pack).is_file(), f"Installed skill must include references/packs/{pack}")
        check((installed / "scripts" / "scan_workspace.py").is_file(), "Installed skill must include the workspace scanner")
        check((installed / "templates" / "active_handoff.template.md").is_file(), "Installed skill must include the handoff template")
        command_file = home / ".claude" / "commands" / "told-you.md"
        check(command_file.is_file(), "Claude install must copy the /told-you command entry")
        shutil.rmtree(installed)
        command_file.write_text("USER CUSTOM COMMAND\n", encoding="utf-8")
        preserved = run("--target", "claude")
        check(preserved.returncode == 0, f"Install with existing custom command failed: {preserved.stderr.strip()}")
        check(command_file.read_text(encoding="utf-8") == "USER CUSTOM COMMAND\n", "Installer must preserve an existing /told-you command without --force")
        replaced = run("--target", "claude", "--force")
        check(replaced.returncode == 0 and command_file.read_text(encoding="utf-8") != "USER CUSTOM COMMAND\n", "--force must replace an existing /told-you command")

        sensitive_source = temp_path / "sensitive-source"
        (sensitive_source / "scripts").mkdir(parents=True)
        shutil.copy2(script, sensitive_source / "scripts" / "install_skill.py")
        (sensitive_source / "SKILL.md").write_text("# Told You\n", encoding="utf-8")
        (sensitive_source / ".env").write_text("SECRET=1", encoding="utf-8")
        (sensitive_source / "scripts" / ".env.local").write_text("SECRET=2", encoding="utf-8")
        (sensitive_source / "scripts" / "private.key").write_text("PRIVATE", encoding="utf-8")
        sensitive_home = temp_path / "sensitive-home"
        sensitive = subprocess.run(
            [sys.executable, "-B", str(sensitive_source / "scripts" / "install_skill.py"), "--home", str(sensitive_home), "--workspace", str(workspace), "--target", "claude"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(sensitive.returncode == 0, f"Sensitive-source install failed: {sensitive.stderr.strip()}")
        sensitive_target = sensitive_home / ".claude" / "skills" / "told-you"
        for relative in [".env", "scripts/.env.local", "scripts/private.key"]:
            check(not (sensitive_target / relative).exists(), f"Sensitive file leaked into install: {relative}")

        nested_home = temp_path / "nested-home"
        nested_destination = nested_home / ".claude" / "skills" / "told-you"
        nested_source = nested_destination / "source"
        (nested_source / "scripts").mkdir(parents=True)
        shutil.copy2(script, nested_source / "scripts" / "install_skill.py")
        (nested_source / "SKILL.md").write_text("# Nested source\n", encoding="utf-8")
        nested = subprocess.run(
            [sys.executable, "-B", str(nested_source / "scripts" / "install_skill.py"), "--home", str(nested_home), "--workspace", str(workspace), "--target", "claude", "--force"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(nested.returncode != 0, "Installer must reject a source inside the destination")
        check("overlapping" in nested.stderr, "Nested-source rejection must explain the path overlap")
        check((nested_source / "SKILL.md").is_file(), "Nested source must survive rejected --force install")

        outer_source = temp_path / "outer-source"
        (outer_source / "scripts").mkdir(parents=True)
        shutil.copy2(script, outer_source / "scripts" / "install_skill.py")
        (outer_source / "SKILL.md").write_text("# Outer source\n", encoding="utf-8")
        outer = subprocess.run(
            [sys.executable, "-B", str(outer_source / "scripts" / "install_skill.py"), "--home", str(outer_source / "fake-home"), "--workspace", str(workspace), "--target", "claude", "--force"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(outer.returncode != 0, "Installer must reject a destination inside the source")
        check("overlapping" in outer.stderr, "Inner-destination rejection must explain the path overlap")
        check((outer_source / "SKILL.md").is_file(), "Outer source must survive rejected --force install")

        link_mode = "junction" if sys.platform == "win32" else "symlink"
        link_home = temp_path / "link-home"
        link_first = subprocess.run(
            [sys.executable, "-B", str(script), "--home", str(link_home), "--workspace", str(workspace), "--target", "claude", "--mode", link_mode],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(link_first.returncode == 0, f"Initial {link_mode} install failed: {link_first.stderr.strip()}")
        link_rebuild = subprocess.run(
            [sys.executable, "-B", str(script), "--home", str(link_home), "--workspace", str(workspace), "--target", "claude", "--mode", link_mode, "--force"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(link_rebuild.returncode == 0, f"Forced {link_mode} rebuild failed: {link_rebuild.stderr.strip()}")
        link_to_copy = subprocess.run(
            [sys.executable, "-B", str(script), "--home", str(link_home), "--workspace", str(workspace), "--target", "claude", "--mode", "copy", "--force"],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(link_to_copy.returncode == 0, f"Forced {link_mode}-to-copy reinstall failed: {link_to_copy.stderr.strip()}")
        check((ROOT / "SKILL.md").is_file(), "Source repository must survive forced link rebuild")
def validate_review_assets() -> None:
    required = [
        ROOT / "commands" / "told-you.md",
        ROOT / "references" / "review_playbook.md",
        ROOT / "docs" / "told-you-command.md",
        ROOT / "templates" / "learning_brief.template.md",
        ROOT / "templates" / "launch_plan.template.md",
        ROOT / "scripts" / "distill_conversation.py",
    ]
    for path in required:
        check(path.is_file(), f"Missing v0.3 review asset: {path}")
    command = (ROOT / "commands" / "told-you.md").read_text(encoding="utf-8")
    command_doc = (ROOT / "docs" / "told-you-command.md").read_text(encoding="utf-8")
    for phrase in ["/told you", "裸输 `/told-you`", "自然语言", "首次建档", "规则可毕业"]:
        check(phrase in command, f"commands/told-you.md missing smart-route phrase: {phrase}")
        check(phrase in command_doc, f"docs/told-you-command.md missing smart-route phrase: {phrase}")
    if all(path.is_file() for path in required[1:3]):
        for path in required[1:3]:
            text = path.read_text(encoding="utf-8")
            check("## TOC" in "\n".join(text.splitlines()[:8]), f"{path.name} must start with a TOC")
            check("\ufffd" not in text, f"{path.name} contains U+FFFD")
        playbook = required[1].read_text(encoding="utf-8")
        for phrase in ["收获", "卡点", "证据", "下一步", "复盘", "追问禁区", "无内容兜底", "脱敏", "learning_events"]:
            check(phrase in playbook, f"review_playbook.md missing section: {phrase}")
    script = ROOT / "scripts" / "distill_conversation.py"
    if not script.is_file():
        return
    check("due_date = date_from_text(action)" in script.read_text(encoding="utf-8") and "date_from_text(transcript)" not in script.read_text(encoding="utf-8"), "Importer must only derive due dates from the next action")
    with tempfile.TemporaryDirectory(prefix="told-you-distill-") as temp:
        temp_path = Path(temp)
        profile_path = temp_path / "user_profile.json"
        profile = load_json(ROOT / "examples" / "undergrad_cs_profile.json")
        if not isinstance(profile, dict):
            return
        profile_path.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
        profile_before = profile_path.read_bytes()
        transcript = temp_path / "session.txt"
        transcript.write_text(
            "user: 今天学会了先拆问题再复现，完成了实验日志。\n"
            "assistant: 已记录。\n"
            "user: 卡在第二组参数，下一步是补齐对照实验。课程作业截止日期：2026-12-01。\n",
            encoding="utf-8",
        )
        brief = temp_path / "learning_brief.md"
        command = [sys.executable, "-B", str(script), "--transcript", str(transcript), "--profile", str(profile_path), "--date", "2026-12-09", "--out", str(brief)]
        first = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
        check(first.returncode == 0, f"distill_conversation.py failed: {first.stderr.strip()}")
        check(brief.is_file(), "distill_conversation.py must write a learning brief")
        check(profile_path.read_bytes() == profile_before, "distill_conversation.py must not persist an unconfirmed event")
        draft_path = temp_path / "learning_event_draft.json"
        check(draft_path.is_file(), "distill_conversation.py must write a pending event draft")
        if draft_path.is_file():
            draft = load_json(draft_path)
            check(isinstance(draft, dict) and draft.get("pending_confirmation") is True, "Event draft must be marked pending_confirmation")
            check(isinstance(draft, dict) and draft.get("platform") == "待确认" and draft.get("agent") == "待确认", "Importer must not fabricate platform or agent metadata")
            check(isinstance(draft, dict) and draft.get("next_step", {}).get("due_date") is None, "Importer must not fabricate a due date")
        second = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
        check(second.returncode == 0, f"distill_conversation.py repeat failed: {second.stderr.strip()}")
        check(profile_path.read_bytes() == profile_before, "Repeated import must leave the profile unchanged")
        jsonl = temp_path / "session.jsonl"
        jsonl.write_text(
            json.dumps({"role": "user", "content": "今天完成了复现实验。"}, ensure_ascii=False) + "\n" +
            json.dumps({"role": "assistant", "content": "已记录。"}, ensure_ascii=False) + "\n" +
            json.dumps({"role": "user", "content": "下一步是补充消融实验。"}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        jsonl_brief = temp_path / "learning_brief_jsonl.md"
        imported = subprocess.run(
            [sys.executable, "-B", str(script), "--transcript", str(jsonl), "--profile", str(profile_path), "--date", "2026-12-09", "--out", str(jsonl_brief)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(imported.returncode == 0, f"JSONL import failed: {imported.stderr.strip()}")
        check(jsonl_brief.is_file() and "今天完成了复现实验" in jsonl_brief.read_text(encoding="utf-8"), "JSONL user messages must be extracted")
        check(profile_path.read_bytes() == profile_before, "JSONL import must also leave the profile unchanged")
        nested = temp_path / "nested.jsonl"
        nested.write_text(
            json.dumps({"message":{"role":"user","content":[{"type":"text","text":"今天完成嵌套会话复盘。"}]}}, ensure_ascii=False) + "\n" +
            json.dumps({"message":{"role":"assistant","content":[{"type":"text","text":"已记录。"}]}}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        nested_brief = temp_path / "nested_brief.md"
        nested_run = subprocess.run(
            [sys.executable, "-B", str(script), "--transcript", str(nested), "--profile", str(profile_path), "--date", "2026-12-09", "--out", str(nested_brief)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        check(nested_run.returncode == 0 and nested_brief.is_file() and "今天完成嵌套会话复盘" in nested_brief.read_text(encoding="utf-8"), "Nested Claude JSONL message/content blocks must be supported")



def validate_docs_demo() -> None:
    index = ROOT / "docs" / "index.html"
    demos = [ROOT / "docs" / "demo" / f"{name}.html" for name in ["undergrad", "grad", "career"]]
    check(index.is_file(), "Missing docs/index.html")
    for path in demos:
        check(path.is_file(), f"Missing Pages demo: {path}")
    for path in [index, *demos]:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        check("\ufffd" not in text, f"{path.name} contains U+FFFD")
        check(not re.search(r"(?:src|href)\s*=\s*['\"]https?://(?!github\.com/like11ey/told-you)", text, re.I), f"{path.name} must not load external CDN resources")
        check("@import" not in text.lower(), f"{path.name} must not use CSS @import")
        check("__PROFILE_JSON__" not in text, f"{path.name} must be fully rendered")
    if index.is_file():
        text = index.read_text(encoding="utf-8")
        for phrase in ["0 代码经验", "./demo/undergrad.html", "./demo/grad.html", "./demo/career.html", "https://github.com/like11ey/told-you"]:
            check(phrase in text, f"docs/index.html missing: {phrase}")
    for path in demos:
        if path.is_file():
            check("const PROFILE =" in path.read_text(encoding="utf-8"), f"{path.name} must embed its public example profile")

def validate_gallery_assets() -> None:
    expected = {
        "dashboard-preview.png": (1440, 900),
        "demo-graph-highlight.png": (1488, 948),
        "demo-prompt-diff.png": (1488, 948),
        "demo-growth-rules.png": (1488, 948),
        "demo-tracks-matrix.png": (1488, 948),
        "demo-evolution-compare.png": (1488, 948),
    }
    for name, size in expected.items():
        path = ROOT / "assets" / name
        check(path.is_file(), f"Missing gallery asset: {name}")
        if not path.is_file():
            continue
        data = path.read_bytes()
        check(data.startswith(b"\x89PNG\r\n\x1a\n"), f"{name} must be a valid PNG")
        check(len(data) >= 24 and struct.unpack(">II", data[16:24]) == size, f"{name} must be {size[0]}x{size[1]}")
        check(len(data) > 100_000, f"{name} must be a full-quality screenshot")

def validate_experts_and_packs() -> None:
    experts = {
        "diagnoser.md": ["开始前", "Paraphrase Gate", "不代做"],
        "copilot.md": ["做事中", "术语点拨", "不静默改"],
        "evolver.md": ["做完后", "confidence", "不伪造"],
    }
    for name, markers in experts.items():
        path = ROOT / "experts" / name
        check(path.is_file(), f"Missing expert: {name}")
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        check("## TOC" in "\n".join(text.splitlines()[:8]), f"{name} must start with a TOC")
        check("\ufffd" not in text, f"{name} contains U+FFFD")
        for marker in markers:
            check(marker in text, f"{name} missing boundary marker: {marker}")
    expected_packs = {
        "learning-and-mastery.md", "writing-and-presentation.md", "research-and-synthesis.md",
        "coding-and-building.md", "career-and-decisions.md", "knowledge-and-workflow.md",
    }
    pack_dir = ROOT / "references" / "packs"
    actual_packs = {path.name for path in pack_dir.glob("*.md") if not path.name.startswith("_")} if pack_dir.is_dir() else set()
    check(actual_packs == expected_packs, "references/packs must contain exactly the six declared capability packs")
    for name in sorted(expected_packs):
        path = pack_dir / name
        check(path.is_file(), f"Missing capability pack: {name}")
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        check("## TOC" in "\n".join(text.splitlines()[:8]), f"{name} must start with a TOC")
        check("\ufffd" not in text, f"{name} contains U+FFFD")
        for marker in ["适用场景", "专属工作流", "模型与思考建议", "可信证据与验真", "常见反模式", "Atomic Patterns", "目标：", "底线：", "验真："]:
            check(marker in text, f"{name} missing required section: {marker}")
    spec = pack_dir / "_PACK_SPEC.md"
    check(spec.is_file(), "Missing references/packs/_PACK_SPEC.md")
    if spec.is_file():
        text = spec.read_text(encoding="utf-8")
        check("## TOC" in text and "自动发现" in text and "Atomic Patterns" in text, "Pack spec must define discovery and atomic pattern contract")



def validate_script_path_contract() -> None:
    bare_script = re.compile(r"(?<![<a-zA-Z0-9_.-]/)scripts/[A-Za-z0-9_.-]+\.py")
    allowed_prefixes = ("<skill-root>/", "<temp-repo>/", "<repo-path>/")
    targets = [
        (ROOT / "SKILL.md", None),
        (ROOT / "experts" / "diagnoser.md", None),
        (ROOT / "experts" / "copilot.md", None),
        (ROOT / "experts" / "evolver.md", None),
        (ROOT / "commands" / "told-you.md", None),
        (ROOT / "references" / "packs" / "_PACK_SPEC.md", None),
        (ROOT / "README.md", "一键让你的 AI Agent 自动安装"),
    ]
    for path, section in targets:
        relative = path.relative_to(ROOT).as_posix()
        check(path.is_file(), f"Missing script-path contract target: {relative}")
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        if section:
            text = text.split(f"## ⚡ {section}", 1)[1].split("\n## ", 1)[0]
        violations: list[str] = []
        in_fence = False
        cd_seen = False
        for lineno, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                cd_seen = False
                continue
            if in_fence and re.search(r"\bcd\s+", line):
                cd_seen = True
            for match in bare_script.finditer(line):
                if line[:match.start()].endswith(allowed_prefixes):
                    continue
                if in_fence and cd_seen:
                    continue
                violations.append(f"{lineno}:{match.group(0)}")
        check(not violations, f"{relative} contains bare script paths: {', '.join(violations)}")


def validate_workspace_scanner() -> None:
    script = ROOT / "scripts" / "scan_workspace.py"
    check(script.is_file(), "Missing scripts/scan_workspace.py")
    if not script.is_file():
        return
    help_result = subprocess.run([sys.executable, "-B", str(script), "--help"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    check(help_result.returncode == 0, "scan_workspace.py --help must succeed")
    with tempfile.TemporaryDirectory(prefix="told-you-scan-") as temp:
        root = Path(temp)
        workspace = root / "workspace"
        workspace.mkdir()
        (workspace / "notes.md").write_text("note", encoding="utf-8")
        (workspace / "data.csv").write_text("a,b\n1,2\n", encoding="utf-8")
        (workspace / ".git").mkdir()
        (workspace / ".git" / "secret").write_text("do not scan", encoding="utf-8")

        def snapshot() -> dict[str, tuple[int, int]]:
            return {str(path.relative_to(workspace)): (path.stat().st_size, path.stat().st_mtime_ns) for path in workspace.rglob("*") if path.is_file()}

        before = snapshot()
        result = subprocess.run([sys.executable, "-B", str(script), "--workspace", str(workspace), "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        check(result.returncode == 0, f"Workspace scan failed: {result.stderr.strip()}")
        check(snapshot() == before, "Workspace scanner must not modify files or mtimes")
        try:
            report = json.loads(result.stdout)
        except json.JSONDecodeError:
            report = {}
        check(isinstance(report, dict) and report.get("scan_policy", {}).get("read_only") is True, "Scanner JSON must declare read-only policy")
        expected_keys = {"os", "workspace_name", "is_default_like_dir", "top_level_file_count", "extension_mix", "has_profile", "has_active_handoff", "existing_rule_files", "suggested_findings"}
        check(isinstance(report, dict) and expected_keys <= set(report), "Scanner JSON must expose the documented compact top-level keys")
        check(isinstance(report, dict) and report.get("top_level_file_count") == 2, "Scanner must count only top-level files")
        check(isinstance(report, dict) and report.get("workspace_name") == "workspace" and report.get("is_default_like_dir") is False, "Scanner must identify the workspace name and default-like directories")
        check(isinstance(report, dict) and report.get("scan_policy", {}).get("skipped") == [".git"], "Scanner must skip .git")
        check(isinstance(report, dict) and report.get("has_profile") is False, "Scanner must report missing profile")
        (workspace / "user_profile.json").write_text("{}", encoding="utf-8")
        (workspace / "active_handoff.md").write_text("handoff", encoding="utf-8")
        (workspace / "AGENTS.md").write_text("rules", encoding="utf-8")
        second = subprocess.run([sys.executable, "-B", str(script), "--workspace", str(workspace), "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        check(second.returncode == 0, "Scanner must succeed after artifacts are added")
        second_report = json.loads(second.stdout)
        check(second_report.get("has_profile") is True, "Scanner must detect user_profile.json")
        check(second_report.get("has_active_handoff") is True, "Scanner must detect active_handoff.md")
        check("AGENTS.md" in second_report.get("existing_rule_files", []), "Scanner must detect rule files")
        missing = subprocess.run([sys.executable, "-B", str(script), "--workspace", str(root / "missing"), "--json"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        check(missing.returncode != 0 and "Workspace scan failed" in missing.stderr, "Scanner must fail explicitly for a missing workspace")



def main() -> int:
    validate_skill_md()
    validate_references()
    validate_schema_and_examples()
    validate_evals()
    validate_template()
    validate_branding()
    validate_invalid_profile()
    validate_xss()
    validate_readme()
    validate_install_skill()
    validate_review_assets()
    validate_docs_demo()
    validate_gallery_assets()
    validate_experts_and_packs()
    validate_script_path_contract()
    validate_workspace_scanner()
    if ERRORS:
        print(f"FAILED: {len(ERRORS)} issue(s) across {CHECKS} checks")
        for error in ERRORS:
            print(f"- {error}")
        return 1
    print(f"OK: {CHECKS} checks passed")
    print("- SKILL.md frontmatter, line limit, and guardrails")
    print("- references TOC and required sections")
    print("- profile schema and all public examples")
    print("- trigger/behavior eval structure")
    print("- dashboard template interactions and no external CDN")
    print("- Told You naming and no legacy brand residue")
    print("- invalid profile rejection and malicious habit-key rejection")
    print("- malicious profile XSS escaping and JSON round-trip")

    print("- v0.1 backward compatibility, v0.2 growth, and v0.3 launch examples")
    print("- knowledge graph, review, graduation planning, and safe DOM rendering")
    print("- README one-click install and isolated installer safety tests")
    print("- review playbook, command docs, templates, and deterministic conversation import")
    print("- Pages landing/demos and five validated gallery assets")
    print("- three orthogonal experts and six capability packs")
    print("- read-only workspace scanner and <=15-line handoff template")
if __name__ == "__main__":
    raise SystemExit(main())
