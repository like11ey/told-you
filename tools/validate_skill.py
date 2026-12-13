#!/usr/bin/env python3
"""End-to-end validation for Told You pure cross-agent skill, deterministic scripts, assets, and installer."""

from __future__ import annotations

import copy
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "scripts"))

try:
    from profile_contract import validate_profile, validate_value
except ImportError as exc:  # pragma: no cover
    raise SystemExit(f"Cannot import profile_contract from scripts/: {exc}")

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


def run_py(
    script: Path,
    *args: str,
    cwd: Path | None = None,
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, "-B", str(script), *args],
        cwd=str(cwd or ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )


def validate_skill_md() -> None:
    path = ROOT / "SKILL.md"
    text = path.read_text(encoding="utf-8")
    check(len(text.splitlines()) < 105, "SKILL.md must be fewer than 105 lines")
    check("\ufffd" not in text, "SKILL.md contains U+FFFD")
    meta = parse_frontmatter(text)
    check(meta.get("name") == "told-you", "SKILL.md name must be told-you")
    check(bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", meta.get("name", ""))), "SKILL.md name must be kebab-case")
    desc = meta.get("description", "")
    check(bool(desc) and len(desc) <= 1024 and not re.search(r"<[^>]+>", desc), "SKILL.md description invalid")
    check("Use when" in desc and "触发词" in desc, "SKILL.md description must include bilingual triggers")
    check(meta.get("license") == "MIT", "SKILL.md license must be MIT")
    check(bool(re.search(r"(?m)^metadata:\s*\n\s+version:\s*[\"']?1\.1\.0[\"']?\s*$", text)), "SKILL.md metadata.version must be 1.1.0")
    for marker in (
        "CRITICAL",
        "Process-First",
        "纯求助模式",
        "Quick-Win First",
        "Candor over sycophancy",
        "一次只问一个硬问题",
        "一键说人话",
        "Paraphrase Gate",
        "快车道",
        "全对话去 AI 味",
        "原生弹窗提问优先",
        "随行",
        "教练笔记",
        "Your Turn",
        "~/.told-you/profile.json",
        "record-reflection",
        "proposed",
        "executed",
        "verified",
        "experts/diagnoser.md",
        "experts/copilot.md",
        "experts/evolver.md",
        "一次只加载一位专家",
        "最多挂载一份",
        "active_handoff.md",
        "≤12 行",
        "最小完整改动",
        "shortcut:",
        "跳过了什么",
        "无 Python",
        "scripts/profile_ops.py",
        "scripts/profile_contract.py",
        "scripts/scan_workspace.py",
        "scripts/lookback_sessions.py",
        "Evidence & Boundary Protocol",
    ):
        check(marker in text, f"SKILL.md missing required marker: {marker}")


def validate_experts_and_packs() -> None:
    for rel, markers in {
        "experts/diagnoser.md": ["scan_workspace.py", "profile_ops.py", "profile_contract.py", "professional", "self_learner", "Paraphrase Gate", "每次只问 1 个", "五维行为锚点", "01_raw/"],
        "experts/copilot.md": ["Quick-Win First", "四阶段提问感知", "逐题剥洋葱深度拷问", "每次只问 1 个", "原生弹窗提问优先", "快车道", "随行微教练", "Your Turn", "任务提深", "问题重命名", "Paraphrase Gate", "Fresh-Eye Check", "最小完整改动", "shortcut:", "跳过了什么", "长任务", "proposed", "executed", "verified", "不确定性", "已落盘", "一键说人话", "去客服腔", "≤12 行", "profile_ops.py"],
        "experts/evolver.md": ["record-reflection", "set-rule-status", "update-focus", "lookback_sessions.py", "--all-projects", "错因类", "纠错优先级阶梯", "半年有效期过滤", "profile_ops.py", "merge-draft", "check-graduation", "export-rules", "profile_contract.py", "graduated"],
    }.items():
        path = ROOT / rel
        check(path.is_file(), f"Missing expert: {rel}")
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        check("## TOC" in "\n".join(text.splitlines()[:8]), f"{rel} must start with TOC")
        for marker in markers:
            check(marker in text, f"{rel} missing marker: {marker}")

    packs_dir = ROOT / "references" / "packs"
    check((packs_dir / "_PACK_SPEC.md").is_file(), "Missing references/packs/_PACK_SPEC.md")
    for name in (
        "problem-framing.md",
        "prompt-sharpening.md",
        "context-and-handoff.md",
        "verification-and-truth.md",
        "model-and-budget.md",
        "co-working-and-delegation.md",
    ):
        pack_path = packs_dir / name
        check(pack_path.is_file(), f"Missing meta-module: {name}")
        if pack_path.is_file():
            text = pack_path.read_text(encoding="utf-8")
            for heading in ("## TOC", "适用场景", "专属工作流", "模型与思考建议", "可信证据与验真", "常见反模式", "Atomic Patterns"):
                check(heading in text, f"{name} missing heading: {heading}")
    verify_text = (packs_dir / "verification-and-truth.md").read_text(encoding="utf-8")
    check("五大门类离线学科基线" in verify_text, "verification-and-truth.md must contain offline discipline baselines")

    guide = ROOT / "references" / "model_thinking_guide.md"
    check(guide.is_file() and "## TOC" in "\n".join(guide.read_text(encoding="utf-8").splitlines()[:8]), "model_thinking_guide.md invalid")

    handoff = ROOT / "templates" / "active_handoff.template.md"
    check(handoff.is_file() and len(handoff.read_text(encoding="utf-8").splitlines()) <= 12, "active_handoff.template.md must be <=12 lines")
    check((ROOT / "templates" / "learning_brief.template.md").is_file(), "Missing learning_brief.template.md")
    check((ROOT / "templates" / "launch_plan.template.md").is_file(), "Missing launch_plan.template.md")


def validate_schema_and_end_to_end() -> None:
    schema_path = ROOT / "schemas" / "profile.schema.json"
    schema = load_json(schema_path)
    check(isinstance(schema, dict) and schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema", "Invalid profile.schema.json")
    if not isinstance(schema, dict):
        return
    stages = set(schema.get("properties", {}).get("stage", {}).get("enum", []))
    check({"undergrad", "master", "phd", "professional", "self_learner"} <= stages, "stage enum must support student, professional, and self_learner")
    event_due = schema["properties"]["learning_events"]["items"]["properties"]["next_step"]["properties"]["due_date"]
    check({"string", "null"} <= {item.get("type") for item in event_due.get("anyOf", [])}, "learning_events.next_step.due_date must allow null")

    profile_ops = ROOT / "scripts" / "profile_ops.py"
    scan_script = ROOT / "scripts" / "scan_workspace.py"
    lookback_script = ROOT / "scripts" / "lookback_sessions.py"
    contract_script = ROOT / "scripts" / "profile_contract.py"

    with tempfile.TemporaryDirectory() as tmp:
        # Verify init & schema validation across student, professional, and self_learner stages
        for stage, track, major in (
            ("undergrad", "homework", "计算机科学"),
            ("master", "research", "电子信息"),
            ("professional", "writing", "产品运营"),
            ("self_learner", "building", "独立开发"),
        ):
            stage_profile = Path(tmp) / f"{stage}_profile.json"
            res_stage = run_py(
                profile_ops, "init",
                "--out", str(stage_profile),
                "--stage", stage,
                "--major", major,
                "--primary-track", track,
                cwd=Path(tmp),
            )
            check(res_stage.returncode == 0, f"init failed for stage {stage}: {res_stage.stderr}")
            res_chk = run_py(contract_script, "--profile", str(stage_profile), cwd=Path(tmp))
            check(res_chk.returncode == 0 and res_chk.stdout.strip().startswith("OK:"), f"profile_contract CLI failed for {stage}")
            data = load_json(stage_profile)
            if isinstance(data, dict):
                check(not validate_value(data, schema, stage), f"Generated {stage} profile has schema errors")
                check(data.get("schema_version") == "2.0", f"{stage} profile must use schema_version 2.0")
                check(isinstance(data.get("focus_tracks"), list) and len(data["focus_tracks"]) >= 1, f"{stage} profile must include focus_tracks")
                check("track_weights" not in data, f"{stage} v2.0 profile must not emit hardcoded track_weights")
                check("homework" not in json.dumps(data, ensure_ascii=False), f"{stage} v2.0 profile must not hardcode homework")

        # Backward compatibility: legacy v1.0 profile with track_weights still passes validation
        legacy_v1 = copy.deepcopy(load_json(Path(tmp) / "professional_profile.json"))
        if isinstance(legacy_v1, dict):
            legacy_v1["schema_version"] = "1.0"
            legacy_v1.pop("focus_tracks", None)
            legacy_v1["track_weights"] = {"homework": 0.2, "ppt_writing": 0.65, "research": 0.15}
            check(not validate_profile(legacy_v1, schema_path), "Legacy v1.0 profile with track_weights must stay valid")

        # Dual-layer global profile via TOLD_YOU_PROFILE env var (never touches real ~/.told-you)
        global_profile = Path(tmp) / "global-home" / ".told-you" / "profile.json"
        env_global = {"TOLD_YOU_PROFILE": str(global_profile)}
        res_global_init = run_py(
            profile_ops, "init",
            "--stage", "professional",
            "--major", "架构设计",
            "--primary-track", "building",
            cwd=Path(tmp),
            extra_env=env_global,
        )
        check(res_global_init.returncode == 0 and global_profile.is_file(), f"Global default init via TOLD_YOU_PROFILE failed: {res_global_init.stderr}")
        res_reflect = run_py(
            profile_ops, "record-reflection",
            "--summary", "高阶任务走快车道 1 句复述直接开工",
            "--next-step", "验证端到端测试",
            "--rule-id", "fast-lane-verified",
            "--rule", "三要素齐备且低风险可逆时，1 句复述直接开工。",
            "--habit-target", "prompt_clarity",
            "--evidence", "会话内复盘确认",
            "--confirm",
            "--prompt-clarity", "4",
            cwd=Path(tmp),
            extra_env=env_global,
        )
        check(res_reflect.returncode == 0, f"record-reflection failed: {res_reflect.stderr}")
        check(run_py(contract_script, cwd=Path(tmp), extra_env=env_global).returncode == 0, "Global default profile_contract check failed")
        res_global_export = run_py(profile_ops, "export-rules", cwd=Path(tmp), extra_env=env_global)
        check(res_global_export.returncode == 0 and "fast-lane-verified" in res_global_export.stdout, "Global export-rules must include confirmed record-reflection rule")
        # End-to-end graduation via record-reflection snapshots + set-rule-status + update-focus
        check(
            run_py(
                profile_ops, "record-reflection",
                "--summary", "复盘 2", "--next-step", "继续保持", "--prompt-clarity", "4",
                cwd=Path(tmp), extra_env=env_global,
            ).returncode == 0,
            "Second record-reflection with habit score failed",
        )
        check(
            run_py(
                profile_ops, "record-reflection",
                "--summary", "复盘 3", "--next-step", "检查毕业", "--snapshot-current",
                cwd=Path(tmp), extra_env=env_global,
            ).returncode == 0,
            "Third record-reflection with --snapshot-current failed",
        )
        res_global_grad = run_py(profile_ops, "check-graduation", "--json", cwd=Path(tmp), extra_env=env_global)
        check(res_global_grad.returncode == 0, "Global check-graduation failed")
        if res_global_grad.returncode == 0:
            global_grad_ids = {item["id"] for item in json.loads(res_global_grad.stdout).get("ready_to_graduate", [])}
            check("fast-lane-verified" in global_grad_ids, "3 reflections with habits_snapshot >=4 must flag rule ready_to_graduate")
        before_grad = load_json(global_profile)
        orig_added_at = next(
            (r.get("added_at") for r in (before_grad or {}).get("learned_rules", []) if r.get("id") == "fast-lane-verified"),
            None,
        )
        res_set_status = run_py(
            profile_ops, "set-rule-status", "--id", "fast-lane-verified", "--status", "graduated",
            cwd=Path(tmp), extra_env=env_global,
        )
        check(res_set_status.returncode == 0, f"set-rule-status failed: {res_set_status.stderr}")
        after_grad = load_json(global_profile)
        grad_rule = next(
            (r for r in (after_grad or {}).get("learned_rules", []) if r.get("id") == "fast-lane-verified"),
            {},
        )
        check(grad_rule.get("status") == "graduated" and grad_rule.get("added_at") == orig_added_at, "set-rule-status must preserve added_at")
        res_export_after_grad = run_py(profile_ops, "export-rules", cwd=Path(tmp), extra_env=env_global)
        check("fast-lane-verified" not in res_export_after_grad.stdout, "Graduated rule must stop exporting")
        res_update_focus = run_py(
            profile_ops, "update-focus",
            "--title", "系统架构与测试体系",
            "--track", "research",
            "--default-tier", "flagship",
            "--default-depth", "high",
            "--reason", "切换主攻课题",
            cwd=Path(tmp), extra_env=env_global,
        )
        check(res_update_focus.returncode == 0, f"update-focus failed: {res_update_focus.stderr}")
        # Maturity-only update with --reason must not overwrite active_focus.switch_reason
        res_level_only = run_py(
            profile_ops, "update-focus",
            "--maturity", "L2_builder",
            "--reason", "连续 3 次复盘达标",
            cwd=Path(tmp), extra_env=env_global,
        )
        check(res_level_only.returncode == 0, f"update-focus maturity-only failed: {res_level_only.stderr}")
        updated_global = load_json(global_profile)
        if isinstance(updated_global, dict):
            check(updated_global.get("maturity_level") == "L2_builder", "update-focus must update maturity_level")
            check(updated_global.get("active_focus", {}).get("title") == "系统架构与测试体系", "update-focus must update active_focus.title")
            check(updated_global.get("active_focus", {}).get("switch_reason") == "切换主攻课题", "maturity-only update with --reason must not overwrite active_focus.switch_reason")
            check(updated_global.get("prescription", {}).get("model_policy", {}).get("default_tier") == "flagship", "update-focus must update model_policy")
            check(len(updated_global.get("learned_rules", [])) == 1, "update-focus must preserve learned_rules")
            check(len(updated_global.get("milestones", [])) >= 2, "update-focus must append pivot & level_up milestones")
        check(run_py(profile_ops, "update-focus", "--reason", "standalone-noop", cwd=Path(tmp), extra_env=env_global).returncode != 0, "update-focus with only --reason must fail as no-op")
        check(run_py(contract_script, cwd=Path(tmp), extra_env=env_global).returncode == 0, "Global profile after update-focus must pass schema check")

        # Negative validation checks
        base = load_json(Path(tmp) / "professional_profile.json")
        if isinstance(base, dict):
            bad_stage = copy.deepcopy(base)
            bad_stage["stage"] = "invalid_stage"
            check(bool(validate_profile(bad_stage, schema_path)), "Invalid stage must fail validation")

            bad_habit = copy.deepcopy(base)
            bad_habit["habits_radar"]["<script>alert(1)</script>"] = 3
            check(bool(validate_profile(bad_habit, schema_path)), "Malicious habit key must fail validation")

            bad_file = Path(tmp) / "bad.json"
            bad_file.write_text(json.dumps(bad_stage, ensure_ascii=False), encoding="utf-8")
            res_bad = run_py(contract_script, "--profile", str(bad_file), cwd=Path(tmp))
            check(res_bad.returncode != 0 and "Profile validation failed" in res_bad.stderr, "profile_contract CLI must reject invalid profile")

        # Full E2E pipeline: init -> scan -> distill(corrections + null due_date) -> merge-draft -> validate -> export-rules -> check-graduation
        ws = Path(tmp) / "user-ws"
        ws.mkdir()
        (ws / "notes.md").write_text("hello", encoding="utf-8")
        profile_path = ws / "user_profile.json"
        handoff_path = ws / "active_handoff.md"

        res = run_py(
            profile_ops, "init",
            "--out", str(profile_path),
            "--handoff", str(handoff_path),
            "--stage", "professional",
            "--major", "运营分析",
            "--sub-direction", "周报与报表自动化",
            "--primary-track", "writing",
            "--agents", "Cursor,Claude Code",
            cwd=ws,
        )
        check(res.returncode == 0 and profile_path.is_file() and handoff_path.is_file(), f"profile_ops init failed: {res.stderr}")
        check(len(handoff_path.read_text(encoding="utf-8").splitlines()) <= 12, "Initialized active_handoff.md must be <=12 lines")
        check(run_py(profile_ops, "init", "--out", str(profile_path), cwd=ws).returncode != 0, "init must refuse overwrite without --force")

        res_scan = run_py(scan_script, "--workspace", str(ws), "--json", cwd=ws, extra_env=env_global)
        check(res_scan.returncode == 0, f"scan_workspace failed: {res_scan.stderr}")
        if res_scan.returncode == 0:
            scan_data = json.loads(res_scan.stdout)
            check(scan_data.get("has_profile") is True and scan_data.get("has_active_handoff") is True, "scan_workspace must detect profile & handoff")
            check(scan_data.get("has_global_profile") is True and str(global_profile) == scan_data.get("global_profile_path"), "scan_workspace must detect global profile")

        transcript = ws / "session.txt"
        transcript.write_text(
            "platform: Cursor\n"
            "agent: claude\n"
            "用户: 帮我写周报，结果太水了，不要编造环比增长率。\n"
            "助手: 好的，我按你提供的原始表格重写。\n"
            "用户: 我今天学会了先复述对齐再动笔，卡住的地方是原表口径不统一，证据见 notes.md，下一步明天整理指标定义。\n",
            encoding="utf-8",
        )
        brief_path = ws / "learning_brief.md"
        draft_path = ws / "learning_event_draft.json"
        res_no_consent = run_py(lookback_script, "--auto", "--home", str(Path(tmp) / "global-home"), cwd=ws)
        check(res_no_consent.returncode == 2, "lookback_sessions --auto without --consent must exit 2")

        # Realistic multi-agent history fixtures in fake_home (Claude / Codex / pi + noise, timestamps, secrets, short dir isolation)
        lb_home = Path(tmp) / "lookback-home"
        ws_alpha = Path(tmp) / "ws-alpha"
        ws_beta = Path(tmp) / "ws-beta"
        ws_short = Path(tmp) / "src"
        ws_alpha.mkdir()
        ws_beta.mkdir()
        ws_short.mkdir()
        now_utc = datetime.now(timezone.utc)
        recent_ts = (now_utc - timedelta(hours=2)).strftime("%Y-%m-%dT%H:%M:%S.5Z")
        recent_ns_ts = (now_utc - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%S.123456789Z")
        old_ns_ts = (now_utc - timedelta(days=20)).strftime("%Y-%m-%dT%H:%M:%S.123456789Z")

        # Realistic Claude Code JSONL: metadata headers + isMeta + tool_result + <system-reminder> + real turns + diverse secrets + 1/9-digit fractional timestamps
        claude_log = lb_home / ".claude" / "projects" / "ws-alpha-encoded" / "sess1.jsonl"
        claude_log.parent.mkdir(parents=True)
        claude_lines = [
            json.dumps({"type": "custom-title", "customTitle": "alpha"}, ensure_ascii=False),
            json.dumps({"type": "attachment", "cwd": str(ws_alpha), "timestamp": recent_ts}, ensure_ascii=False),
            json.dumps({"type": "user", "isMeta": True, "cwd": str(ws_alpha), "timestamp": recent_ts, "message": {"role": "user", "content": "Do not fall through; 不要直接修改正本"}}, ensure_ascii=False),
            json.dumps({"type": "user", "cwd": str(ws_alpha), "timestamp": recent_ts, "message": {"role": "user", "content": [{"type": "tool_result", "content": "不要编造数字; do not touch src"}]}}, ensure_ascii=False),
            json.dumps({"type": "user", "cwd": str(ws_alpha), "timestamp": recent_ts, "message": {"role": "user", "content": [{"type": "text", "text": "<system-reminder>Do not run forbidden command</system-reminder>"}, {"type": "text", "text": "不要编造环比数字，token sk-ant-testsecret1234567890abcdef 和 github_pat_1234567890abcdefghijklmnop 请脱敏"}]}}, ensure_ascii=False),
            json.dumps({"type": "user", "cwd": str(ws_alpha), "timestamp": recent_ns_ts, "message": {"role": "user", "content": "帮我验证一下这个测试结果，参考 src 目录"}}, ensure_ascii=False),
            json.dumps({"type": "user", "cwd": str(ws_alpha), "timestamp": old_ns_ts, "message": {"role": "user", "content": "太水了，二十天前的旧消息不应算进最近 7 天"}}, ensure_ascii=False),
        ]
        claude_log.write_text("\n".join(claude_lines) + "\n", encoding="utf-8")

        # Broad-root & non-ASCII isolation fixtures: $HOME session and Chinese sibling folders must not leak into other workspaces
        home_session_log = lb_home / ".pi" / "agent" / "sessions" / "--home-only--" / "home_sess.jsonl"
        home_session_log.parent.mkdir(parents=True)
        home_session_log.write_text(
            json.dumps({"type": "session", "cwd": str(lb_home), "timestamp": recent_ts}, ensure_ascii=False) + "\n"
            + json.dumps({"type": "message", "timestamp": recent_ts, "message": {"role": "user", "content": [{"type": "text", "text": "主目录测试会话"}]}}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        ws_cn_a = lb_home / "项目一"
        ws_cn_b = lb_home / "项目二"
        ws_cn_a.mkdir()
        ws_cn_b.mkdir()
        cn_fallback_log = lb_home / ".claude" / "projects" / "users-alice" / "cn_sess.jsonl"
        cn_fallback_log.parent.mkdir(parents=True)
        cn_fallback_log.write_text(
            json.dumps({"type": "user", "timestamp": recent_ts, "message": {"role": "user", "content": "无 cwd 字段的旧日志"}}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )

        # Realistic Codex rollout-*.jsonl: session_meta + developer + injected AGENTS.md/<environment_context>/<turn_aborted> + real user turn
        codex_log = lb_home / ".codex" / "sessions" / "2026" / "12" / "rollout-sess2.jsonl"
        codex_log.parent.mkdir(parents=True)
        codex_lines = [
            json.dumps({"timestamp": recent_ts, "type": "session_meta", "payload": {"cwd": str(ws_beta), "id": "codex-1"}}, ensure_ascii=False),
            json.dumps({"timestamp": recent_ts, "type": "response_item", "payload": {"type": "message", "role": "developer", "content": [{"type": "input_text", "text": "You are Codex. Do not lie."}]}}, ensure_ascii=False),
            json.dumps({"timestamp": recent_ts, "type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "# AGENTS.md instructions for ws-beta\nDo not modify raw files."}, {"type": "input_text", "text": "<environment_context><cwd>ws-beta</cwd></environment_context>"}]}}, ensure_ascii=False),
            json.dumps({"timestamp": recent_ts, "type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "<turn_aborted>The user interrupted.</turn_aborted>"}]}}, ensure_ascii=False),
            json.dumps({"timestamp": recent_ts, "type": "response_item", "payload": {"type": "message", "role": "user", "content": [{"type": "input_text", "text": "太水了，重写这一段，别编数据"}]}}, ensure_ascii=False),
        ]
        codex_log.write_text("\n".join(codex_lines) + "\n", encoding="utf-8")

        # Realistic pi JSONL: session cwd + MCP warning noise + real user turn
        pi_log = lb_home / ".pi" / "agent" / "sessions" / "--ws-beta--" / "sess3.jsonl"
        pi_log.parent.mkdir(parents=True)
        pi_lines = [
            json.dumps({"type": "session", "cwd": str(ws_beta), "timestamp": recent_ts}, ensure_ascii=False),
            json.dumps({"type": "message", "timestamp": recent_ts, "message": {"role": "user", "content": [{"type": "text", "text": "Warning: MCP servers need attention: do not ignore"}]}}, ensure_ascii=False),
            json.dumps({"type": "message", "timestamp": recent_ts, "message": {"role": "user", "content": [{"type": "text", "text": "帮我检查这份数据的边界条件"}]}}, ensure_ascii=False),
        ]
        pi_log.write_text("\n".join(pi_lines) + "\n", encoding="utf-8")

        lb_ws_report = ws / "lookback_ws.md"
        res_lb_ws = run_py(lookback_script, "--auto", "--consent", "--days", "7", "--home", str(lb_home), "--workspace", str(ws_alpha), "--out", str(lb_ws_report), "--json", cwd=ws)
        check(res_lb_ws.returncode == 0 and lb_ws_report.is_file(), f"lookback_sessions workspace-scoped failed: {res_lb_ws.stderr}")
        if res_lb_ws.returncode == 0:
            lb_ws_json = json.loads(res_lb_ws.stdout)
            check(lb_ws_json.get("scope") == "workspace" and lb_ws_json.get("sessions_scanned") == 1 and lb_ws_json.get("user_messages_count") == 2, f"Default lookback must isolate to ws_alpha and drop meta/tool_result/old msgs, got {lb_ws_json}")
            check(lb_ws_json.get("correction_count") == 1, f"Noise injection must not inflate correction_count, got {lb_ws_json.get('correction_count')}")

        # Short workspace name ("src") and Chinese workspace under $HOME must not leak $HOME or unrelated ASCII-stripped sessions
        res_lb_short = run_py(lookback_script, "--auto", "--consent", "--days", "7", "--home", str(lb_home), "--workspace", str(ws_short), "--json", cwd=ws)
        check(res_lb_short.returncode == 0, "Short workspace lookback failed")
        if res_lb_short.returncode == 0:
            lb_short_json = json.loads(res_lb_short.stdout)
            check(lb_short_json.get("sessions_scanned") == 0, "Short workspace name 'src' must not match unrelated project sessions")

        res_lb_cn = run_py(lookback_script, "--auto", "--consent", "--days", "7", "--home", str(lb_home), "--workspace", str(ws_cn_a), "--json", cwd=ws)
        check(res_lb_cn.returncode == 0 and json.loads(res_lb_cn.stdout).get("sessions_scanned") == 0, "Workspace under $HOME with Chinese name must not match $HOME session or ASCII-stripped sibling dir")

        # Codex real format check
        res_lb_codex = run_py(lookback_script, "--auto", "--consent", "--all-projects", "--source", "codex", "--days", "7", "--home", str(lb_home), "--json", cwd=ws)
        check(res_lb_codex.returncode == 0, "Codex lookback failed")
        if res_lb_codex.returncode == 0:
            lb_codex_json = json.loads(res_lb_codex.stdout)
            check(lb_codex_json.get("sessions_with_user_messages") == 1 and lb_codex_json.get("user_messages_count") == 1, f"Real Codex payload format must yield 1 clean user turn, got {lb_codex_json}")

        lb_report = ws / "lookback_report.md"
        res_lb = run_py(lookback_script, "--auto", "--consent", "--all-projects", "--days", "7", "--home", str(lb_home), "--out", str(lb_report), "--json", cwd=ws)
        check(res_lb.returncode == 0 and lb_report.is_file(), f"lookback_sessions --all-projects failed: {res_lb.stderr}")
        if res_lb.returncode == 0:
            lb_json = json.loads(res_lb.stdout)
            check(lb_json.get("scope") == "all_projects" and lb_json.get("sessions_scanned") == 5 and lb_json.get("user_messages_count") == 6, f"lookback_sessions --all-projects must scan all 5 fixtures cleanly, got {lb_json}")
            check(lb_json.get("correction_count") == 2, f"lookback_sessions must count exactly 2 real corrections, got {lb_json.get('correction_count')}")
            lb_text = lb_report.read_text(encoding="utf-8")
            check("sk-ant-testsecret" not in lb_text and "github_pat_123456" not in lb_text, "lookback_sessions must redact Anthropic & GitHub PAT secrets")
            check("Cursor / Antigravity / WorkBuddy" in lb_text, "Lookback report must disclose auto-scan platform coverage")

        # Plain-text transcript with embedded single-line JSON & JSON-array transcript must still extract user turns
        mixed_txt = ws / "mixed_session.txt"
        mixed_txt.write_text(
            '用户: 接口报错了，返回如下：\n{"error": "timeout", "code": 504}\n请帮我重写重试逻辑。\n助手: 收到。\n',
            encoding="utf-8",
        )
        mixed_out = ws / "mixed_brief.md"
        res_mixed = run_py(lookback_script, "--transcript", str(mixed_txt), "--profile", str(profile_path), "--date", "2026-12-09", "--out", str(mixed_out), cwd=ws)
        check(res_mixed.returncode == 0 and "用户消息：1 条" in mixed_out.read_text(encoding="utf-8"), "Plain-text transcript containing single-line JSON must still parse user messages")

        json_arr = ws / "arr_session.json"
        json_arr.write_text(
            json.dumps([{"role": "user", "content": "太水了，重写这一段"}, {"role": "assistant", "content": "好的"}], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        arr_out = ws / "arr_brief.md"
        res_arr = run_py(lookback_script, "--transcript", str(json_arr), "--profile", str(profile_path), "--date", "2026-12-09", "--out", str(arr_out), cwd=ws)
        check(res_arr.returncode == 0 and "用户消息：1 条" in arr_out.read_text(encoding="utf-8"), "JSON-array transcript must parse user messages")

        res_distill = run_py(
            lookback_script,
            "--transcript", str(transcript),
            "--profile", str(profile_path),
            "--date", "2026-12-09",
            "--out", str(brief_path),
            cwd=ws,
        )
        check(res_distill.returncode == 0 and brief_path.is_file() and draft_path.is_file(), f"lookback_sessions --transcript failed: {res_distill.stderr}")
        brief_text = brief_path.read_text(encoding="utf-8")
        check("待确认的避坑规则候选" in brief_text and "教练确认问题" in brief_text, "learning_brief must render template sections")
        draft = load_json(draft_path)
        check(isinstance(draft, dict) and draft.get("next_step", {}).get("due_date") is None, "Draft without date should carry due_date=null")
        check(isinstance(draft, dict) and len(draft.get("candidate_rules", [])) >= 1, "Distiller must extract user correction moments")

        check(run_py(profile_ops, "merge-draft", "--profile", str(profile_path), "--draft", str(draft_path), "--include-rules", cwd=ws).returncode == 0, "merge-draft failed")
        check(run_py(contract_script, "--profile", str(profile_path), cwd=ws).returncode == 0, "Merged profile failed schema validation")
        res_dup = run_py(profile_ops, "merge-draft", "--profile", str(profile_path), "--draft", str(draft_path), cwd=ws)
        check(res_dup.returncode == 0 and "duplicate skipped" in res_dup.stdout, "Duplicate merge-draft must be idempotent")

        check(
            run_py(
                profile_ops, "add-rule",
                "--profile", str(profile_path),
                "--id", "confirmed-data-rule",
                "--rule", "写汇报只用真实数据，不编造增长率。",
                "--habit-target", "prompt_clarity",
                "--evidence", "周报复盘确认",
                "--confidence", "0.9",
                "--evidence-type", "user_confirmed",
                "--status", "active",
                cwd=ws,
            ).returncode == 0,
            "add-rule confirmed active failed",
        )
        check(
            run_py(
                profile_ops, "add-rule",
                "--profile", str(profile_path),
                "--id", "already-graduated",
                "--rule", "文件不要全放桌面。",
                "--habit-target", "workspace_hygiene",
                "--evidence", "连续稳定达标",
                "--confidence", "0.9",
                "--evidence-type", "user_confirmed",
                "--status", "graduated",
                cwd=ws,
            ).returncode == 0,
            "add-rule graduated failed",
        )
        res_export = run_py(profile_ops, "export-rules", "--profile", str(profile_path), cwd=ws)
        check(res_export.returncode == 0, f"export-rules failed: {res_export.stderr}")
        check("confirmed-data-rule" in res_export.stdout, "export-rules must include active >=0.7 confirmed rules")
        check("already-graduated" not in res_export.stdout, "export-rules must exclude graduated rules")
        check("corr-20261209-" not in res_export.stdout, "export-rules must exclude low-confidence 0.3 coach_inferred rules")

        prof = load_json(profile_path)
        assert isinstance(prof, dict)
        for day in ("2026-12-07", "2026-12-08", "2026-12-09"):
            prof["daily_reflections"].append(
                {
                    "date": day,
                    "summary": "稳定执行",
                    "changes": {},
                    "next_step": "保持",
                    "habits_snapshot": {
                        "model_selection": 3,
                        "thinking_control": 3,
                        "workspace_hygiene": 4,
                        "session_context": 3,
                        "prompt_clarity": 4,
                    },
                }
            )
        profile_path.write_text(json.dumps(prof, ensure_ascii=False, indent=2), encoding="utf-8")
        res_grad = run_py(profile_ops, "check-graduation", "--profile", str(profile_path), "--json", cwd=ws)
        check(res_grad.returncode == 0, f"check-graduation failed: {res_grad.stderr}")
        if res_grad.returncode == 0:
            grad_ids = {item["id"] for item in json.loads(res_grad.stdout).get("ready_to_graduate", [])}
            check("confirmed-data-rule" in grad_ids, "check-graduation must flag active rule after 3 consecutive >=4 snapshots")


def validate_installer() -> None:
    installer = ROOT / "scripts" / "install_skill.py"
    with tempfile.TemporaryDirectory() as tmp:
        fake_home = Path(tmp) / "home"
        fake_ws = Path(tmp) / "ws"
        (fake_home / ".claude").mkdir(parents=True)
        fake_ws.mkdir(parents=True)

        res = run_py(installer, "--target", "auto", "--mode", "copy", "--home", str(fake_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res.returncode == 0, f"install_skill --target auto failed: {res.stderr}")
        installed = fake_home / ".claude" / "skills" / "told-you"
        check((installed / "SKILL.md").is_file(), "Installed skill missing SKILL.md")
        check((installed / "scripts" / "profile_ops.py").is_file(), "Installed skill missing profile_ops.py")
        check((installed / "experts" / "copilot.md").is_file(), "Installed skill missing experts/copilot.md")
        check((fake_home / ".claude" / "commands" / "told-you.md").is_file(), "Claude installer must install /told-you command")

        for excluded in (".github", "assets", "tools", ".claude-plugin", ".codex-plugin", "evals", "examples", "docs", "README.md"):
            check(not (installed / excluded).exists(), f"Installer must exclude non-runtime item: {excluded}")
        for excluded_script in ("install_skill.py", "validate_skill.py"):
            check(not (installed / "scripts" / excluded_script).exists(), f"Installer must exclude maintenance script: {excluded_script}")
        total_bytes = sum(p.stat().st_size for p in installed.rglob("*") if p.is_file())
        check(total_bytes < 200_000, f"Installed runtime payload should be lean (<200 KB), got {total_bytes} bytes")

        user_profile = installed / "user_profile.json"
        user_profile.write_text('{"keep": true}\n', encoding="utf-8")
        res_force = run_py(installer, "--target", "claude", "--mode", "copy", "--force", "--home", str(fake_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_force.returncode == 0, f"install_skill --force failed: {res_force.stderr}")
        check(user_profile.is_file() and '"keep": true' in user_profile.read_text(encoding="utf-8"), "Installer --force must preserve user_profile.json")

        empty_home = Path(tmp) / "empty-home"
        empty_home.mkdir()
        res_empty = run_py(installer, "--target", "auto", "--home", str(empty_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_empty.returncode == 2, "install_skill auto with no roots must exit 2")
        for target in ("claude", "antigravity", "cursor", "codex", "pi", "workbuddy"):
            check(target in res_empty.stderr, f"Auto-miss stderr must mention target: {target}")

        # Cursor user-level default & Codex ~/.codex auto-detection
        multi_home = Path(tmp) / "multi-home"
        (multi_home / ".cursor").mkdir(parents=True)
        (multi_home / ".codex").mkdir(parents=True)
        res_multi = run_py(installer, "--target", "auto", "--mode", "copy", "--home", str(multi_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_multi.returncode == 0, f"Auto install for ~/.cursor + ~/.codex failed: {res_multi.stderr}")
        check((multi_home / ".cursor" / "skills" / "told-you" / "SKILL.md").is_file(), "Cursor default install must target user-level ~/.cursor/skills/told-you")
        check((multi_home / ".agents" / "skills" / "told-you" / "SKILL.md").is_file(), "Codex auto-detection must trigger when ~/.codex exists")

        res_inside = run_py(installer, "--target", "cursor", "--cursor-scope", "project", "--mode", "copy", "--workspace", str(ROOT), cwd=fake_ws)
        check(res_inside.returncode != 0 and "overlapping" in res_inside.stderr.lower(), "Installer must refuse destination inside source")

        outer = Path(tmp) / "outer"
        nested_src = outer / ".cursor" / "skills" / "told-you" / "nested-repo"
        shutil.copytree(ROOT / "scripts", nested_src / "scripts", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copy2(ROOT / "SKILL.md", nested_src / "SKILL.md")
        res_parent = run_py(nested_src / "scripts" / "install_skill.py", "--target", "cursor", "--cursor-scope", "project", "--mode", "copy", "--workspace", str(outer), cwd=fake_ws)
        check(res_parent.returncode != 0 and "overlapping" in res_parent.stderr.lower(), "Installer must refuse source inside destination")

        link_home = Path(tmp) / "link-home"
        link_mode = "junction" if os.name == "nt" else "symlink"
        link_dest = link_home / ".claude" / "skills" / "told-you"
        check(run_py(installer, "--target", "claude", "--mode", link_mode, "--home", str(link_home), "--workspace", str(fake_ws), cwd=fake_ws).returncode == 0, f"install_skill {link_mode} failed")
        res_skip_link = run_py(installer, "--target", "claude", "--mode", "copy", "--force", "--skip-links", "--home", str(link_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_skip_link.returncode == 0 and "Skipped linked" in res_skip_link.stdout, f"install_skill --skip-links must preserve {link_mode}: {res_skip_link.stderr}")
        from install_skill import is_link
        check(is_link(link_dest), f"install_skill --skip-links must keep {link_dest} as a link")
        check(run_py(installer, "--target", "claude", "--mode", "copy", "--force", "--home", str(link_home), "--workspace", str(fake_ws), cwd=fake_ws).returncode == 0, f"install_skill --force replacing {link_mode} failed")
        check(link_dest.is_dir() and not is_link(link_dest) and (link_dest / "SKILL.md").is_file(), "Link replaced by --force copy must become a real directory")


def validate_plugin_manifests() -> None:
    claude_manifest = ROOT / ".claude-plugin" / "plugin.json"
    codex_manifest = ROOT / ".codex-plugin" / "plugin.json"
    for manifest_path in (claude_manifest, codex_manifest):
        check(manifest_path.is_file(), f"Missing plugin manifest: {manifest_path.relative_to(ROOT)}")
        if manifest_path.is_file():
            data = load_json(manifest_path)
            if isinstance(data, dict):
                check(data.get("name") == "told-you", f"{manifest_path.name} name must be told-you")
                check(data.get("version") == "1.1.0", f"{manifest_path.name} version must be 1.1.0")
    if codex_manifest.is_file():
        codex_data = load_json(codex_manifest)
        if isinstance(codex_data, dict):
            check(isinstance(codex_data.get("interface"), dict) and codex_data["interface"].get("displayName") == "Told You", "codex plugin.json must include interface.displayName")


def validate_repo_cleanliness() -> None:
    # Ensure unused directories and legacy binaries stay deleted
    for removed in (".pi", "docs", "evals", "examples"):
        check(not (ROOT / removed).exists(), f"Unused directory must stay deleted: {removed}")
    check(not (ROOT / "scripts" / "validate_skill.py").exists(), "validate_skill.py must live in tools/, not scripts/")
    check(not (ROOT / "scripts" / "distill_conversation.py").exists(), "Legacy distill_conversation.py must stay deleted")
    for removed_ref in (
        "tracks_student.md",
        "growth_playbook.md",
        "review_playbook.md",
        "packs/learning-and-mastery.md",
        "packs/writing-and-presentation.md",
        "packs/research-and-synthesis.md",
        "packs/coding-and-building.md",
        "packs/career-and-decisions.md",
        "packs/knowledge-and-workflow.md",
    ):
        check(not (ROOT / "references" / removed_ref).exists(), f"Legacy reference must stay deleted: {removed_ref}")
    for legacy_png in ("hero-banner.png", "arch-three-experts.png", "evolution-loop.png"):
        check(not (ROOT / "assets" / legacy_png).exists(), f"Legacy PNG must stay deleted: assets/{legacy_png}")

    # Five lightweight SVG diagrams + deterministic generator
    diagram_script = ROOT / "tools" / "build_diagrams.py"
    check(diagram_script.is_file(), "Missing tools/build_diagrams.py")
    if diagram_script.is_file():
        res_diag = run_py(diagram_script)
        check(res_diag.returncode == 0, f"build_diagrams.py failed: {res_diag.stderr}")

    svg_names = (
        "told-you-hero.svg",
        "told-you-architecture.svg",
        "told-you-workflow.svg",
        "told-you-evolution.svg",
        "told-you-boundaries.svg",
        "told-you-catalog.svg",
        "told-you-modes.svg",
        "told-you-logic-flow.svg",
        "told-you-scene-workplace.svg",
        "told-you-scene-research-study.svg",
        "told-you-scene-longtask-lookback.svg",
    )
    for name in svg_names:
        svg = ROOT / "assets" / name
        check(svg.is_file(), f"Missing SVG asset: assets/{name}")
        if svg.is_file():
            raw = svg.read_text(encoding="utf-8")
            stripped = raw.strip()
            check(stripped.startswith("<svg") and stripped.endswith("</svg>"), f"Invalid SVG structure: {name}")
            check("\ufffd" not in raw, f"U+FFFD found in {name}")
            check(svg.stat().st_size < 30_000, f"SVG too large (>30 KB): {name}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for phrase in (
        "assets/told-you-hero.svg",
        "assets/told-you-architecture.svg",
        "assets/told-you-workflow.svg",
        "assets/told-you-evolution.svg",
        "assets/told-you-boundaries.svg",
        "assets/told-you-catalog.svg",
        "assets/told-you-modes.svg",
        "assets/told-you-logic-flow.svg",
        "assets/told-you-scene-workplace.svg",
        "assets/told-you-scene-research-study.svg",
        "assets/told-you-scene-longtask-lookback.svg",
        "为什么需要 Told You",
        "五种协作与教学模式",
        "真实场景：Told You 怎么教你用好 AI",
        "一次完整的真实对话与产物示例",
        "架构与六门通用元能力",
        "一句话拽回来",
        "我们坚持的底线",
        "常见问题",
        "<details>",
        "npx skills add like11ey/told-you",
        "https://github.com/like11ey/told-you.git",
        "Quick-Win First",
        "Process-First",
        "~/.told-you/profile.json",
        "record-reflection",
        "profile_ops.py",
        "profile_contract.py",
        "lookback_sessions.py",
        "问题界定",
        "承重提示词",
        "上下文交接",
        "反幻觉验真",
        "模型与快车道",
        "人机分工",
        "v1.1.0",
    ):
        check(phrase in readme, f"README.md missing: {phrase}")

    bare_script_re = re.compile(r"(?<![/<>A-Za-z0-9_.-])scripts/[a-z_]+\.py\b")
    checked_docs = [
        ROOT / "SKILL.md",
        ROOT / "commands" / "told-you.md",
        ROOT / "references" / "model_thinking_guide.md",
        ROOT / "references" / "packs" / "_PACK_SPEC.md",
        ROOT / "README.md",
        *sorted((ROOT / "experts").glob("*.md")),
    ]
    for doc in checked_docs:
        doc_text = doc.read_text(encoding="utf-8")
        matches = bare_script_re.findall(doc_text)
        check(not matches, f"Bare relative script path found in {doc.relative_to(ROOT)}: {matches}")
        check('--profile "<workspace>/user_profile.json"' not in doc_text, f"Stale legacy workspace profile command found in {doc.relative_to(ROOT)}")

    check((ROOT / ".github" / "workflows" / "ci.yml").is_file(), "Missing cross-platform GitHub Actions CI workflow")

    forbidden_patterns = (
        ("render_dashboard" + ".py", "legacy frontend renderer"),
        ("dashboard" + ".html", "legacy frontend dashboard html"),
        ("dashboard.template" + ".html", "legacy dashboard template"),
        ("like11ey.github" + ".io", "disabled GitHub Pages URL"),
        ("docs/" + "demo", "deleted docs/demo"),
        ("docs/" + "index.html", "deleted docs/index.html"),
        ("docs/" + "told-you-command.md", "deleted docs file"),
        ("tracks_" + "student.md", "deleted legacy reference"),
        ("growth_" + "playbook.md", "deleted legacy reference"),
        ("review_" + "playbook.md", "deleted legacy reference"),
        ("重新渲染 " + "Dashboard", "ghost Dashboard render instruction"),
        ("刷新 " + "Dashboard", "ghost Dashboard refresh instruction"),
        ("个人知识" + "图谱", "ghost knowledge graph UI spec"),
        ("无外部 " + "CDN", "stale CDN check"),
        ("## " + "v0.4", "stale v0.4 patch heading"),
        ("3 行" + "交接单", "conflicting 3-line handoff spec"),
        ("<=15-line" + " handoff", "conflicting 15-line handoff spec"),
        ("student" + "-ai-coach", "legacy brand name"),
        ("pst" + "ack", "external project reference"),
        ("pot" + "eto", "external project reference"),
        ("cursor/" + "plugins", "external project reference"),
        ("grill" + "-me", "external project reference"),
        ("grill" + " me", "external project reference"),
        ("ecc " + "规则", "external project reference"),
        ("ecc " + "置信度", "external project reference"),
        ("cc" + "fa", "external project reference"),
        ("ccfa" + "-skills", "external project reference"),
        ("super" + "powers", "external project reference"),
        ("prompt" + "-master", "external project reference"),
        ("prompt" + "-sensei", "external project reference"),
        ("prompt" + "-review", "external project reference"),
        ("E:\\" + "个人项目", "local Windows path leak"),
        ("C:\\Users\\" + "Admin", "local home path leak"),
    )
    text_suffixes = {".md", ".json", ".py", ".txt", ".yml", ".yaml"}
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        if path == Path(__file__).resolve() or path.suffix.lower() not in text_suffixes:
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT)
        check("\ufffd" not in text, f"U+FFFD found in {rel}")
        for needle, label in forbidden_patterns:
            check(needle.lower() not in text.lower(), f"Forbidden {label} ({needle}) found in {rel}")


def main() -> int:
    validate_skill_md()
    validate_experts_and_packs()
    validate_plugin_manifests()
    validate_schema_and_end_to_end()
    validate_installer()
    validate_repo_cleanliness()

    if ERRORS:
        print(f"FAILED: {len(ERRORS)} error(s) across {CHECKS} checks:", file=sys.stderr)
        for err in ERRORS:
            print(f"- {err}", file=sys.stderr)
        return 1
    print(f"OK: {CHECKS} checks passed")
    print("- clean v1.1.0 repo layout (6 universal meta-modules, workspace-scoped lookback_sessions.py, tools/ separated)")
    print("- SKILL.md v1.1.0 Process-First contract: 4-stage coaching, 1-line Observe note, Your Turn, safe pause/pickup")
    print("- 3 orthogonal experts, 6 universal meta-modules, native Claude/Codex manifests, and <=12-line handoff")
    print("- schema v2.0 (v1.0 backward-compatible), record-reflection, and consented 7-day multi-agent lookback")
    print("- lean runtime-only atomic installer (<200 KB) with privacy & overlap protection")
    print("- 11 lightweight deterministic SVG diagrams, zero bare script paths, and zero external-project residue")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
