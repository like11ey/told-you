#!/usr/bin/env python3
"""Validate the Told You skill, examples, evals, and XSS hardening."""

from __future__ import annotations

import copy
import json
import re
import subprocess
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
    check(len(text.splitlines()) < 300, "SKILL.md must be fewer than 300 lines")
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
    for phrase in [
        "一次只问一组聚焦问题",
        "未确认学历",
        "真实 URL",
        "离线学科基线",
        "scripts/render_dashboard.py",
        "dashboard.html",
    ]:
        check(phrase in text, f"SKILL.md missing required guardrail: {phrase}")


def validate_references() -> None:
    for name in ["tracks_student.md", "model_thinking_guide.md"]:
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
    for name in ["undergrad_cs_profile.json", "grad_research_profile.json"]:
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
        'id="radar"', 'id="export-profile"', 'data-copy="agents"',
        'data-copy="claude"', 'data-copy="cursorrules"', 'data-copy="handoff"',
        'data-copy="win"', 'data-copy="mac"', 'id="habit-editors"',
    ]:
        check(marker in text, f"Template missing interaction marker: {marker}")
    check('key === "textContent"' in text and "node.textContent = String(value)" in text, "SVG make() must assign textContent")
    check('py "<skill-root>/scripts/render_dashboard.py"' in text and 'python3 "<skill-root>/scripts/render_dashboard.py"' in text, "Exported rules must use cross-platform skill-root paths")
    check('"- 修改画像后运行 scripts/render_dashboard.py' not in text, "Exported rules must not use a bare render script path")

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


def main() -> int:
    validate_skill_md()
    validate_references()
    validate_schema_and_examples()
    validate_evals()
    validate_template()
    validate_branding()
    validate_invalid_profile()
    validate_xss()
    if ERRORS:
        print(f"FAILED: {len(ERRORS)} issue(s) across {CHECKS} checks")
        for error in ERRORS:
            print(f"- {error}")
        return 1
    print(f"OK: {CHECKS} checks passed")
    print("- SKILL.md frontmatter, line limit, and guardrails")
    print("- references TOC and required sections")
    print("- profile schema and both examples")
    print("- trigger/behavior eval structure")
    print("- dashboard template interactions and no external CDN")
    print("- Told You naming and no legacy brand residue")
    print("- invalid profile rejection and malicious habit-key rejection")
    print("- malicious profile XSS escaping and JSON round-trip")


if __name__ == "__main__":
    raise SystemExit(main())
