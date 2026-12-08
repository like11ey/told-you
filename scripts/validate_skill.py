#!/usr/bin/env python3
"""Validate the Student AI Coach skill, examples, evals, and XSS hardening."""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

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


def is_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if expected == "null":
        return value is None
    return True


def validate_value(value: Any, schema: dict[str, Any], path: str) -> list[str]:
    """Validate the JSON Schema subset used by profile.schema.json."""
    errors: list[str] = []
    if "const" in schema and value != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}")
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value {value!r} not in enum")
    expected_type = schema.get("type")
    if expected_type and not is_type(value, expected_type):
        return [f"{path}: expected {expected_type}, got {type(value).__name__}"]
    if "anyOf" in schema and not any(
        not validate_value(value, candidate, path) for candidate in schema["anyOf"]
    ):
        errors.append(f"{path}: does not match anyOf")
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: shorter than minLength")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: longer than maxLength")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: does not match pattern")
        if schema.get("format") == "date":
            try:
                date.fromisoformat(value)
            except ValueError:
                errors.append(f"{path}: invalid date")
        elif schema.get("format") == "date-time":
            if "T" not in value:
                errors.append(f"{path}: invalid date-time")
        elif schema.get("format") == "uri":
            parsed = urlparse(value)
            if not parsed.scheme or not parsed.netloc:
                errors.append(f"{path}: invalid URI")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: below minimum")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: above maximum")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: too few items")
        if schema.get("uniqueItems"):
            serialized = [json.dumps(item, sort_keys=True, ensure_ascii=False) for item in value]
            if len(serialized) != len(set(serialized)):
                errors.append(f"{path}: items are not unique")
        if "items" in schema:
            for index, item in enumerate(value):
                errors.extend(validate_value(item, schema["items"], f"{path}[{index}]"))
    if isinstance(value, dict):
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required key {key}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties:
                    errors.append(f"{path}: unexpected key {key}")
        for key, item in value.items():
            if key in properties:
                errors.extend(validate_value(item, properties[key], f"{path}.{key}"))
    for subschema in schema.get("allOf", []):
        if "if" in subschema:
            condition_errors = validate_value(value, subschema["if"], path)
            if not condition_errors:
                errors.extend(validate_value(value, subschema.get("then", {}), path))
            else:
                errors.extend(validate_value(value, subschema.get("else", {}), path))
        else:
            errors.extend(validate_value(value, subschema, path))
    return errors


def validate_skill_md() -> None:
    path = ROOT / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    check(len(text.splitlines()) < 300, "SKILL.md must be fewer than 300 lines")
    check("\ufffd" not in text, "SKILL.md contains U+FFFD")
    meta = parse_frontmatter(text)
    check(meta.get("name") == "student-ai-coach", "SKILL.md name must be student-ai-coach")
    check(
        bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta.get("name", "")))
        and len(meta.get("name", "")) <= 64,
        "SKILL.md name must be lowercase hyphenated and at most 64 characters",
    )
    description = meta.get("description", "")
    check(bool(description), "SKILL.md description is required")
    check(len(description) <= 1024, "SKILL.md description exceeds 1024 characters")
    check("Use when" in description, "SKILL.md description must include 'Use when'")
    check("触发词" in description, "SKILL.md description must include Chinese trigger words")
    check("student AI coach" in description, "SKILL.md description must include English triggers")
    check(meta.get("license") == "MIT", "SKILL.md license must be MIT")
    check(bool(meta.get("compatibility")), "SKILL.md compatibility is required")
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
    required = set(schema.get("required", []))
    expected_required = {
        "stage", "major", "sub_direction", "os", "agents", "track_weights",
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
        evals = trigger.get("evals", [])
        check(isinstance(evals, list) and len(evals) >= 12, "Need at least 12 trigger evals")
        check(any(item.get("should_trigger") is True for item in evals if isinstance(item, dict)), "Trigger evals need positive cases")
        check(any(item.get("should_trigger") is False for item in evals if isinstance(item, dict)), "Trigger evals need negative cases")
        ids = [item.get("id") for item in evals if isinstance(item, dict)]
        check(len(ids) == len(set(ids)), "Trigger eval IDs must be unique")
        for item in evals:
            check(isinstance(item, dict) and bool(item.get("prompt")) and isinstance(item.get("should_trigger"), bool), "Each trigger eval needs id, prompt, and boolean should_trigger")
    behavior = load_json(ROOT / "evals" / "behavior_evals.json")
    check(isinstance(behavior, dict), "behavior_evals.json must be an object")
    if isinstance(behavior, dict):
        evals = behavior.get("evals", [])
        check(isinstance(evals, list) and len(evals) >= 4, "Need at least 4 behavior evals")
        check(len({item.get("id") for item in evals if isinstance(item, dict)}) == len(evals), "Behavior eval IDs must be unique")
        for item in evals:
            assertions = item.get("assertions", []) if isinstance(item, dict) else []
            check(bool(item.get("prompt")) and isinstance(assertions, list) and bool(assertions), "Each behavior eval needs a prompt and assertions")
            for assertion in assertions:
                check(isinstance(assertion, dict) and bool(assertion.get("id")) and bool(assertion.get("text")), "Each assertion needs id and text")


def validate_template() -> None:
    path = ROOT / "templates" / "dashboard.template.html"
    text = path.read_text(encoding="utf-8")
    check(text.count("__PROFILE_JSON__") == 1, "Template must contain one profile marker")
    check("http://" not in text and "https://" not in text, "Template must not reference external HTTP resources")
    check("\ufffd" not in text, "Template contains U+FFFD")
    for marker in [
        'id="radar"', 'id="export-profile"', 'data-copy="agents"',
        'data-copy="claude"', 'data-copy="cursorrules"', 'data-copy="handoff"',
        'data-copy="win"', 'data-copy="mac"', 'id="habit-editors"',
    ]:
        check(marker in text, f"Template missing interaction marker: {marker}")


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
    with tempfile.TemporaryDirectory(prefix="student-ai-coach-") as temp:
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
    print("- malicious profile XSS escaping and JSON round-trip")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
