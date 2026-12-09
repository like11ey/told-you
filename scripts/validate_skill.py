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
from pathlib import Path
from typing import Any

try:
    from .profile_contract import validate_profile, validate_value
except ImportError:  # direct script execution
    from profile_contract import validate_profile, validate_value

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


def run_py(script: Path, *args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONUTF8="1")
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
    check(bool(re.search(r"(?m)^metadata:\s*\n\s+version:\s*[\"']?0\.7\.0[\"']?\s*$", text)), "SKILL.md metadata.version must be 0.7.0")
    for marker in (
        "CRITICAL",
        "纯求助模式",
        "Quick-Win First",
        "Candor over sycophancy",
        "一次只问一个硬问题",
        "一键说人话",
        "Paraphrase Gate",
        "experts/diagnoser.md",
        "experts/copilot.md",
        "experts/evolver.md",
        "一次只加载一位专家",
        "最多挂载一份",
        "active_handoff.md",
        "≤12 行",
        "无 Python",
        "scripts/profile_ops.py",
        "scripts/profile_contract.py",
        "scripts/scan_workspace.py",
        "scripts/distill_conversation.py",
        "Evidence & Boundary Protocol",
    ):
        check(marker in text, f"SKILL.md missing required marker: {marker}")


def validate_experts_and_packs() -> None:
    for rel, markers in {
        "experts/diagnoser.md": ["scan_workspace.py", "profile_ops.py", "profile_contract.py", "professional", "self_learner", "Paraphrase Gate", "每次只问 1 个"],
        "experts/copilot.md": ["Quick-Win First", "逐题剥洋葱深度拷问", "每次只问 1 个", "任务提深", "问题重命名", "Paraphrase Gate", "Fresh-Eye Check", "一键说人话", "≤12 行", "profile_ops.py"],
        "experts/evolver.md": ["distill_conversation.py", "纠错优先级阶梯", "半年有效期过滤", "profile_ops.py", "merge-draft", "check-graduation", "export-rules", "profile_contract.py", "graduated"],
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
    spec = packs_dir / "_PACK_SPEC.md"
    check(spec.is_file(), "Missing references/packs/_PACK_SPEC.md")
    expected_packs = [
        "learning-and-mastery.md",
        "writing-and-presentation.md",
        "research-and-synthesis.md",
        "coding-and-building.md",
        "career-and-decisions.md",
        "knowledge-and-workflow.md",
    ]
    for name in expected_packs:
        pack_path = packs_dir / name
        check(pack_path.is_file(), f"Missing capability pack: {name}")
        if pack_path.is_file():
            text = pack_path.read_text(encoding="utf-8")
            for heading in ("## TOC", "适用场景", "专属工作流", "模型与思考建议", "可信证据与验真", "常见反模式", "Atomic Patterns"):
                check(heading in text, f"{name} missing heading: {heading}")

    for ref_name in ("tracks_student.md", "model_thinking_guide.md", "growth_playbook.md", "review_playbook.md"):
        ref_path = ROOT / "references" / ref_name
        check(ref_path.is_file(), f"Missing reference: {ref_name}")
        if ref_path.is_file():
            text = ref_path.read_text(encoding="utf-8")
            check("## TOC" in "\n".join(text.splitlines()[:8]), f"{ref_name} must start with TOC")

    handoff = ROOT / "templates" / "active_handoff.template.md"
    check(handoff.is_file() and len(handoff.read_text(encoding="utf-8").splitlines()) <= 12, "active_handoff.template.md must be <=12 lines")
    check((ROOT / "templates" / "learning_brief.template.md").is_file(), "Missing learning_brief.template.md")
    check((ROOT / "templates" / "launch_plan.template.md").is_file(), "Missing launch_plan.template.md")


def validate_schema_and_examples() -> None:
    schema_path = ROOT / "schemas" / "profile.schema.json"
    schema = load_json(schema_path)
    check(isinstance(schema, dict) and schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema", "Invalid profile.schema.json")
    if not isinstance(schema, dict):
        return
    stages = set(schema.get("properties", {}).get("stage", {}).get("enum", []))
    check({"undergrad", "master", "phd", "professional", "self_learner"} <= stages, "stage enum must support student, professional, and self_learner")
    event_due = schema["properties"]["learning_events"]["items"]["properties"]["next_step"]["properties"]["due_date"]
    check({"string", "null"} <= {item.get("type") for item in event_due.get("anyOf", [])}, "learning_events.next_step.due_date must allow null")

    examples = [
        "undergrad_cs_profile.json",
        "grad_l2_profile.json",
        "grad_research_profile.json",
        "career_launch_profile.json",
        "beginner_workplace_profile.json",
    ]
    for name in examples:
        path = ROOT / "examples" / name
        profile = load_json(path)
        check(isinstance(profile, dict), f"{name} must be a JSON object")
        if isinstance(profile, dict):
            errors = validate_value(profile, schema, name)
            check(not errors, f"{name} schema errors: {'; '.join(errors)}")
            weights = profile.get("track_weights", {})
            total = sum(weights[k] for k in ("homework", "ppt_writing", "research"))
            check(abs(total - 1.0) < 1e-9, f"{name} track_weights must sum to 1.0")
        res = run_py(ROOT / "scripts" / "profile_contract.py", "--profile", str(path))
        check(res.returncode == 0 and res.stdout.strip().startswith("OK:"), f"profile_contract CLI failed for {name}: {res.stderr}")

    # Negative validation checks
    base = load_json(ROOT / "examples" / "beginner_workplace_profile.json")
    if isinstance(base, dict):
        bad_stage = copy.deepcopy(base)
        bad_stage["stage"] = "invalid_stage"
        check(bool(validate_profile(bad_stage, schema_path)), "Invalid stage must fail validation")

        bad_habit = copy.deepcopy(base)
        bad_habit["habits_radar"]["<script>alert(1)</script>"] = 3
        check(bool(validate_profile(bad_habit, schema_path)), "Malicious habit key must fail validation")

        bad_conf = copy.deepcopy(base)
        bad_conf["learned_rules"][0]["confidence"] = 1.5
        check(bool(validate_profile(bad_conf, schema_path)), "Out-of-range confidence must fail validation")

        with tempfile.TemporaryDirectory() as tmp:
            bad_file = Path(tmp) / "bad.json"
            bad_file.write_text(json.dumps(bad_stage, ensure_ascii=False), encoding="utf-8")
            res = run_py(ROOT / "scripts" / "profile_contract.py", "--profile", str(bad_file))
            check(res.returncode != 0 and "Profile validation failed" in res.stderr, "profile_contract CLI must reject invalid profile")


def validate_end_to_end_pipeline() -> None:
    """True E2E deterministic pipeline: init -> scan -> distill (with corrections + null due_date) -> merge-draft -> validate -> export-rules -> check-graduation."""
    profile_ops = ROOT / "scripts" / "profile_ops.py"
    scan_script = ROOT / "scripts" / "scan_workspace.py"
    distill_script = ROOT / "scripts" / "distill_conversation.py"
    contract_script = ROOT / "scripts" / "profile_contract.py"

    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp) / "user-ws"
        ws.mkdir()
        (ws / "notes.md").write_text("hello", encoding="utf-8")
        profile_path = ws / "user_profile.json"
        handoff_path = ws / "active_handoff.md"

        # 1. init
        res = run_py(
            profile_ops,
            "init",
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

        # Refuse overwrite without --force
        res_dup = run_py(profile_ops, "init", "--out", str(profile_path), cwd=ws)
        check(res_dup.returncode != 0, "profile_ops init must refuse overwriting existing profile without --force")

        # 2. scan_workspace (read-only)
        res_scan = run_py(scan_script, "--workspace", str(ws), "--json", cwd=ws)
        check(res_scan.returncode == 0, f"scan_workspace failed: {res_scan.stderr}")
        if res_scan.returncode == 0:
            scan_data = json.loads(res_scan.stdout)
            check(scan_data.get("has_profile") is True and scan_data.get("has_active_handoff") is True, "scan_workspace must detect profile & handoff")

        # 3. distill_conversation with user correction moments & no explicit due date (due_date=None)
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
        res_distill = run_py(
            distill_script,
            "--transcript", str(transcript),
            "--profile", str(profile_path),
            "--date", "2026-12-09",
            "--out", str(brief_path),
            cwd=ws,
        )
        check(res_distill.returncode == 0 and brief_path.is_file() and draft_path.is_file(), f"distill_conversation failed: {res_distill.stderr}")
        brief_text = brief_path.read_text(encoding="utf-8")
        check("待确认的避坑规则候选" in brief_text and "教练确认问题" in brief_text, "learning_brief must render template sections including candidate rules & coach question")
        draft = load_json(draft_path)
        check(isinstance(draft, dict) and draft.get("next_step", {}).get("due_date") is None, "Draft without date should carry due_date=null")
        check(isinstance(draft, dict) and len(draft.get("candidate_rules", [])) >= 1, "Distiller must extract user correction moments as candidate rules")

        # 4. merge-draft (with candidate rules at confidence 0.3) -> must pass profile_contract!
        res_merge = run_py(
            profile_ops,
            "merge-draft",
            "--profile", str(profile_path),
            "--draft", str(draft_path),
            "--include-rules",
            cwd=ws,
        )
        check(res_merge.returncode == 0, f"profile_ops merge-draft failed: {res_merge.stderr}")
        res_valid = run_py(contract_script, "--profile", str(profile_path), cwd=ws)
        check(res_valid.returncode == 0, f"Merged profile failed schema validation: {res_valid.stderr}")

        # Duplicate merge must not duplicate learning_events
        res_merge2 = run_py(profile_ops, "merge-draft", "--profile", str(profile_path), "--draft", str(draft_path), cwd=ws)
        check(res_merge2.returncode == 0 and "duplicate skipped" in res_merge2.stdout, "Duplicate merge-draft must be idempotent")

        # 5. add-rule (0.9 active vs 0.3 coach_inferred vs graduated) & export-rules filtering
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

        # 6. check-graduation detects 3 consecutive >=4 snapshots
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
            grad_data = json.loads(res_grad.stdout)
            grad_ids = {item["id"] for item in grad_data.get("ready_to_graduate", [])}
            check("confirmed-data-rule" in grad_ids, "check-graduation must flag active rule after 3 consecutive >=4 snapshots")


def validate_installer() -> None:
    installer = ROOT / "scripts" / "install_skill.py"
    with tempfile.TemporaryDirectory() as tmp:
        fake_home = Path(tmp) / "home"
        fake_ws = Path(tmp) / "ws"
        (fake_home / ".claude").mkdir(parents=True)
        fake_ws.mkdir(parents=True)

        # Install claude via auto detection
        res = run_py(installer, "--target", "auto", "--mode", "copy", "--home", str(fake_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res.returncode == 0, f"install_skill --target auto failed: {res.stderr}")
        installed = fake_home / ".claude" / "skills" / "told-you"
        check((installed / "SKILL.md").is_file(), "Installed skill missing SKILL.md")
        check((installed / "scripts" / "profile_ops.py").is_file(), "Installed skill missing profile_ops.py")
        check((installed / "experts" / "copilot.md").is_file(), "Installed skill missing experts/copilot.md")
        check((fake_home / ".claude" / "commands" / "told-you.md").is_file(), "Claude installer must install /told-you command")

        # Lean runtime-only payload checks: no showcase/dev bloat
        for excluded in ("assets", "evals", "examples", "docs", "README.md"):
            check(not (installed / excluded).exists(), f"Installer must exclude non-runtime item: {excluded}")
        total_bytes = sum(p.stat().st_size for p in installed.rglob("*") if p.is_file())
        check(total_bytes < 220_000, f"Installed runtime payload should be lean (<220 KB), got {total_bytes} bytes")

        # Preserve user data on --force upgrade
        user_profile = installed / "user_profile.json"
        user_profile.write_text('{"keep": true}\n', encoding="utf-8")
        res_force = run_py(installer, "--target", "claude", "--mode", "copy", "--force", "--home", str(fake_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_force.returncode == 0, f"install_skill --force failed: {res_force.stderr}")
        check(user_profile.is_file() and '"keep": true' in user_profile.read_text(encoding="utf-8"), "Installer --force must preserve user_profile.json")

        # Auto with no roots must list all 6 targets
        empty_home = Path(tmp) / "empty-home"
        empty_home.mkdir()
        res_empty = run_py(installer, "--target", "auto", "--home", str(empty_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_empty.returncode == 2, "install_skill auto with no roots must exit 2")
        for target in ("claude", "antigravity", "cursor", "codex", "pi", "workbuddy"):
            check(target in res_empty.stderr, f"Auto-miss stderr must mention target: {target}")

        # Overlap protection (fully isolated inside tmp): destination inside source & source inside destination
        res_inside = run_py(installer, "--target", "cursor", "--mode", "copy", "--workspace", str(ROOT), cwd=fake_ws)
        check(res_inside.returncode != 0 and "overlapping" in res_inside.stderr.lower(), "Installer must refuse destination inside source")

        # Simulate source inside destination via isolated temp copy
        outer = Path(tmp) / "outer"
        nested_src = outer / ".cursor" / "skills" / "told-you" / "nested-repo"
        shutil.copytree(ROOT / "scripts", nested_src / "scripts", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        shutil.copy2(ROOT / "SKILL.md", nested_src / "SKILL.md")
        res_parent = run_py(nested_src / "scripts" / "install_skill.py", "--target", "cursor", "--mode", "copy", "--workspace", str(outer), cwd=fake_ws)
        check(res_parent.returncode != 0 and "overlapping" in res_parent.stderr.lower(), "Installer must refuse source inside destination")

        # Test Windows junction or POSIX symlink --force rebuild (must not overwrite source)
        link_home = Path(tmp) / "link-home"
        link_mode = "junction" if os.name == "nt" else "symlink"
        res_link = run_py(installer, "--target", "claude", "--mode", link_mode, "--home", str(link_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_link.returncode == 0, f"install_skill {link_mode} failed: {res_link.stderr}")
        res_link_force = run_py(installer, "--target", "claude", "--mode", "copy", "--force", "--home", str(link_home), "--workspace", str(fake_ws), cwd=fake_ws)
        check(res_link_force.returncode == 0, f"install_skill --force replacing {link_mode} with copy failed: {res_link_force.stderr}")
        link_dest = link_home / ".claude" / "skills" / "told-you"
        check(link_dest.is_dir() and not link_dest.is_symlink() and (link_dest / "SKILL.md").is_file(), "Link replaced by --force copy must become a real directory")


def validate_assets_readme_evals_and_cleanliness() -> None:
    # 1. Three 1344x756 PNG banners
    for name in ("hero-banner.png", "arch-three-experts.png", "evolution-loop.png"):
        img = ROOT / "assets" / name
        check(img.is_file(), f"Missing asset: assets/{name}")
        if img.is_file():
            raw = img.read_bytes()
            check(raw[:8] == b"\x89PNG\r\n\x1a\n", f"Invalid PNG signature: {name}")
            w, h = struct.unpack(">II", raw[16:24])
            check((w, h) == (1344, 756), f"Unexpected dimensions for {name}: {w}x{h}")

    # 2. README essentials & clear user onboarding
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for phrase in (
        "assets/hero-banner.png",
        "assets/arch-three-experts.png",
        "assets/evolution-loop.png",
        "Told You 有什么不同",
        "怎么确认已经生效",
        "装好之后怎么用",
        "一句话拽回来",
        "常见问题",
        "<details>",
        "npx skills add like11ey/told-you",
        "https://github.com/like11ey/told-you.git",
        "Quick-Win First",
        "profile_ops.py",
        "profile_contract.py",
        "distill_conversation.py",
        "认知建构、结构表达、学术调研、零代码构建、生涯跃迁、知识工作流",
        "v0.7.0",
    ):
        check(phrase in readme, f"README.md missing: {phrase}")

    # 3. Evals structure
    trigger = load_json(ROOT / "evals" / "trigger_evals.json")
    behavior = load_json(ROOT / "evals" / "behavior_evals.json")
    check(isinstance(trigger, dict) and len(trigger.get("evals", [])) >= 26, "trigger_evals.json needs >=26 cases")
    check(isinstance(behavior, dict) and len(behavior.get("evals", [])) >= 17, "behavior_evals.json needs >=17 scenarios")
    if isinstance(behavior, dict):
        ids = {item.get("id") for item in behavior.get("evals", []) if isinstance(item, dict)}
        for req_id in ("behavior-beginner-quick-win", "behavior-deep-questioning-and-depth", "behavior-help-only-no-work"):
            check(req_id in ids, f"behavior_evals.json must include {req_id}")

    # 4. Zero bare relative script execution paths across operational docs
    bare_script_re = re.compile(r"(?<![/<>A-Za-z0-9_.-])scripts/[a-z_]+\.py\b")
    checked_docs = [
        ROOT / "SKILL.md",
        ROOT / "commands" / "told-you.md",
        ROOT / "docs" / "told-you-command.md",
        ROOT / "references" / "model_thinking_guide.md",
        ROOT / "references" / "review_playbook.md",
        ROOT / "references" / "growth_playbook.md",
        ROOT / "references" / "packs" / "_PACK_SPEC.md",
        ROOT / "README.md",
        *sorted((ROOT / "experts").glob("*.md")),
    ]
    for doc in checked_docs:
        text = doc.read_text(encoding="utf-8")
        # Allow bare scripts/ only inside explicit `Key files` or inline non-command reference if preceded by backtick? Actually we fixed all of them to <skill-root>/scripts/ or script basename!
        matches = bare_script_re.findall(text)
        check(not matches, f"Bare relative script path found in {doc.relative_to(ROOT)}: {matches}")

    # 5. Zero ghost residue, legacy branding, local paths, or U+FFFD across all tracked text files
    forbidden_patterns = (
        ("render_dashboard" + ".py", "legacy frontend renderer"),
        ("dashboard" + ".html", "legacy frontend dashboard html"),
        ("dashboard.template" + ".html", "legacy dashboard template"),
        ("like11ey.github" + ".io", "disabled GitHub Pages URL"),
        ("docs/" + "demo", "deleted docs/demo"),
        ("docs/" + "index.html", "deleted docs/index.html"),
        ("重新渲染 " + "Dashboard", "ghost Dashboard render instruction"),
        ("刷新 " + "Dashboard", "ghost Dashboard refresh instruction"),
        ("个人知识" + "图谱", "ghost knowledge graph UI spec"),
        ("无外部 " + "CDN", "stale CDN check in pure Skill"),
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
    validate_schema_and_examples()
    validate_end_to_end_pipeline()
    validate_installer()
    validate_assets_readme_evals_and_cleanliness()

    if ERRORS:
        print(f"FAILED: {len(ERRORS)} error(s) across {CHECKS} checks:", file=sys.stderr)
        for err in ERRORS:
            print(f"- {err}", file=sys.stderr)
        return 1
    print(f"OK: {CHECKS} checks passed")
    print("- SKILL.md v0.7.0 contract, help-only mode, deep questioning, and no-Python graceful fallback")
    print("- 3 orthogonal experts, 6 capability packs, and unified <=12-line handoff")
    print("- profile schema (student/professional/self_learner) and all 5 example profiles")
    print("- real E2E pipeline: init -> scan -> distill(corrections) -> merge-draft -> validate -> export-rules -> check-graduation")
    print("- lean runtime-only atomic installer (<220 KB) with privacy & overlap protection")
    print("- 3 minimalist 1344x756 PNG banners, zero bare script paths, and zero ghost residue")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
