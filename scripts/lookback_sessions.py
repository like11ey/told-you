#!/usr/bin/env python3
"""Read-only 7-day multi-agent lookback checkup and single-transcript distillation for Told You."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

try:
    from .profile_contract import default_profile_path
except ImportError:  # direct script execution
    from profile_contract import default_profile_path

ROOT = Path(__file__).resolve().parent.parent
BRIEF_TEMPLATE_PATH = ROOT / "templates" / "learning_brief.template.md"

TAKEAWAY_PATTERNS = [r"学会", r"完成", r"理解", r"收获", r"发现", r"搞懂", r"跑通", r"passed", r"done"]
BLOCK_PATTERNS = [r"卡住", r"报错", r"失败", r"不懂", r"问题", r"没搞定", r"error", r"blocked", r"failed"]
EVIDENCE_PATTERNS = [r"日志", r"截图", r"文件", r"结果", r"提交", r"url", r"路径", r"output", r"https?://"]
NEXT_STEP_PATTERNS = [r"下一步", r"明天", r"继续", r"待办", r"下周", r"next", r"todo"]
CORRECTION_PATTERNS = [
    r"不对",
    r"不是这样",
    r"不要",
    r"别改",
    r"别删",
    r"别编",
    r"别直接",
    r"太水",
    r"太长",
    r"太啰嗦",
    r"偏题",
    r"跑偏",
    r"忘了",
    r"我要的是",
    r"不是让你",
    r"换一种",
    r"重写",
    r"\bdon'?t\b",
    r"\bdo not\b",
    r"\bstop\b",
    r"\binstead\b",
    r"\bwrong\b",
]

SECRET_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._-]{16,}\b", re.I),
)

HABIT_LABELS = {
    "prompt_clarity": "提示词清晰度与验收标准",
    "session_context": "上下文隔离与交接习惯",
    "workspace_hygiene": "目录结构与防误覆盖",
    "model_selection": "模型能力档位匹配",
    "thinking_control": "思考深度与推理预算",
}

HABIT_ADVICE = {
    "prompt_clarity": "发任务前先写清「最终给谁看 + 不能编哪项数据 + 拿什么验真」。",
    "session_context": "单会话超过 15–20 轮或换任务时，先写 ≤12 行 active_handoff.md 再开新窗。",
    "workspace_hygiene": "把原始数据/原文放进只读 01_raw/，避免反复修改把原件覆盖。",
    "model_selection": "查文献/复杂架构先切深度推理档；简单格式整理切回轻量档。",
    "thinking_control": "低风险小改用低思考档快跑；高风险决策与证明再开高思考档。",
}


def redact_secrets(text: str) -> str:
    cleaned = text
    for pattern in SECRET_PATTERNS:
        cleaned = pattern.sub("[REDACTED]", cleaned)
    return cleaned


def load_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        return json.dumps(data, ensure_ascii=False, indent=2)
    if path.suffix.lower() == ".jsonl":
        lines = []
        for line in text.splitlines():
            if line.strip():
                lines.append(json.dumps(json.loads(line), ensure_ascii=False))
        return "\n".join(lines)
    return text


def content_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and str(block.get("type", "")) in {"text", "input_text"}:
                value = block.get("text", "")
                if isinstance(value, str):
                    parts.append(value)
        return "\n".join(parts).strip()
    return ""


def record_message(item: dict[str, Any]) -> tuple[str, str]:
    record = item.get("message") if isinstance(item.get("message"), dict) else item
    role = str(record.get("role", "") or item.get("type", "")).lower()
    content = content_text(record.get("content", ""))
    return role, content


def user_messages(text: str) -> list[str]:
    messages: list[str] = []
    current: list[str] = []
    records: list[dict[str, Any]] = []
    for raw in text.splitlines():
        try:
            item = json.loads(raw)
        except (ValueError, TypeError):
            item = None
        if isinstance(item, dict):
            records.append(item)
    for item in records:
        role, content = record_message(item)
        if role in {"user", "human"} and content:
            messages.append(redact_secrets(content))
    if messages:
        return messages
    for raw in text.splitlines():
        line = raw.strip()
        if re.match(r"^(user|human|用户)\s*[:：]", line, re.I):
            if current:
                messages.append(redact_secrets("\n".join(current).strip()))
            current = [re.sub(r"^(user|human|用户)\s*[:：]\s*", "", line, flags=re.I)]
        elif re.match(r"^(assistant|ai|助手)\s*[:：]", line, re.I):
            if current:
                messages.append(redact_secrets("\n".join(current).strip()))
                current = []
        elif current:
            current.append(raw)
    if current:
        messages.append(redact_secrets("\n".join(current).strip()))
    if messages:
        return [m for m in messages if m]
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        data = None
    if isinstance(data, list):
        for item in data:
            if not isinstance(item, dict):
                continue
            role, content = record_message(item)
            if role in {"user", "human"} and content:
                messages.append(redact_secrets(content))
    return messages


def extract_lines(messages: list[str], patterns: list[str], limit: int = 8) -> list[str]:
    found: list[str] = []
    for message in messages:
        for line in message.splitlines():
            value = re.sub(r"^[-*•\d.)\s]+", "", line.strip())
            if 2 <= len(value) <= 300 and any(re.search(p, value, re.I) for p in patterns):
                if value not in found:
                    found.append(value)
            if len(found) >= limit:
                return found
    return found


def infer_habit_target(text: str) -> str:
    lowered = text.lower()
    if any(k in lowered for k in ("目录", "文件", "文件夹", "覆盖", "删", "路径")):
        return "workspace_hygiene"
    if any(k in lowered for k in ("忘了", "跑偏", "偏题", "上下文", "前面", "交接", "会话")):
        return "session_context"
    if any(k in lowered for k in ("思考", "太慢", "过度推理", "深度")):
        return "thinking_control"
    if any(k in lowered for k in ("模型", "换个模型", "旗舰", "轻量")):
        return "model_selection"
    return "prompt_clarity"


def classify_stage(text: str) -> str:
    lowered = text.lower()
    if any(k in lowered for k in ("复盘", "总结", "沉淀", "规则", "交接", "handoff", "record-reflection", "毕业")):
        return "reuse"
    if any(k in lowered for k in ("测试", "验证", "验真", "报错", "核对", "check", "test", "verify", "diff")):
        return "verify"
    if any(k in lowered for k in ("帮我", "写", "生成", "改", "重构", "创建", "实现", "输出", "整理", "write", "build", "fix")):
        return "execute"
    return "explore"


def extract_candidate_rules(messages: list[str], day: str, limit: int = 4) -> list[dict[str, Any]]:
    corrections = extract_lines(messages, CORRECTION_PATTERNS, limit=limit)
    candidates: list[dict[str, Any]] = []
    for snippet in corrections:
        digest = hashlib.sha1(snippet.encode("utf-8")).hexdigest()[:6]
        rule_text = f"响应用户纠偏：{snippet}"[:200]
        candidates.append(
            {
                "id": f"corr-{day.replace('-', '')}-{digest}",
                "rule": rule_text,
                "habit_target": infer_habit_target(snippet),
                "source_evidence": f"会话纠偏（{day}）：{snippet}"[:200],
                "evidence_type": "coach_inferred",
                "confidence": 0.3,
                "status": "active",
            }
        )
    return candidates


def matches_workspace(file_path: Path, home: Path, workspace: Path) -> bool:
    resolved = workspace.resolve()
    ws_name = resolved.name.lower()
    ws_full = str(resolved).lower()
    ws_posix = resolved.as_posix().lower()
    try:
        rel = str(file_path.relative_to(home)).lower()
    except ValueError:
        rel = str(file_path).lower()
    if len(ws_name) >= 2 and ws_name in rel:
        return True
    try:
        with file_path.open("rb") as handle:
            head = handle.read(4096).decode("utf-8", errors="replace").lower()
    except OSError:
        return False
    return ws_full in head or ws_posix in head or (len(ws_name) >= 2 and ws_name in head)


def discover_session_files(
    home: Path,
    source: str,
    days: int,
    workspace: Path | None = None,
    all_projects: bool = False,
) -> list[tuple[str, Path]]:
    cutoff = time.time() - max(1, days) * 86400
    roots = {
        "claude": home / ".claude" / "projects",
        "codex": home / ".codex" / "sessions",
        "pi": home / ".pi" / "agent" / "sessions",
    }
    selected = list(roots.keys()) if source == "all" else [source]
    found: list[tuple[str, Path]] = []
    for agent_name in selected:
        base = roots[agent_name]
        if not base.is_dir():
            continue
        for file_path in sorted(base.rglob("*.jsonl")):
            try:
                if not (file_path.is_file() and file_path.stat().st_mtime >= cutoff):
                    continue
            except OSError:
                continue
            if not all_projects and workspace is not None and not matches_workspace(file_path, home, workspace):
                continue
            found.append((agent_name, file_path))
    return found


def run_auto_lookback(
    home: Path,
    source: str,
    days: int,
    workspace: Path | None = None,
    all_projects: bool = False,
) -> dict[str, Any]:
    files = discover_session_files(home, source, days, workspace=workspace, all_projects=all_projects)
    all_messages: list[str] = []
    sources_counter: Counter[str] = Counter()
    stage_counter: Counter[str] = Counter({"explore": 0, "execute": 0, "verify": 0, "reuse": 0})
    habit_counter: Counter[str] = Counter()
    correction_snippets: list[str] = []

    for agent_name, file_path in files:
        try:
            raw = file_path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        msgs = user_messages(raw)
        if not msgs:
            continue
        sources_counter[agent_name] += 1
        all_messages.extend(msgs)
        for msg in msgs:
            stage_counter[classify_stage(msg)] += 1
        for line in extract_lines(msgs, CORRECTION_PATTERNS, limit=8):
            habit = infer_habit_target(line)
            habit_counter[habit] += 1
            if line not in correction_snippets:
                correction_snippets.append(line)

    total_msgs = len(all_messages)
    correction_count = sum(habit_counter.values())
    rework_rate = round(correction_count / total_msgs, 3) if total_msgs else 0.0
    top_bottlenecks = [
        {"habit": habit, "label": HABIT_LABELS.get(habit, habit), "count": count}
        for habit, count in habit_counter.most_common(2)
    ]
    recommended = top_bottlenecks[0]["habit"] if top_bottlenecks else "prompt_clarity"
    today_str = date.today().isoformat()
    candidates = extract_candidate_rules(all_messages, today_str, limit=4)

    return {
        "days": days,
        "source_filter": source,
        "scope": "all_projects" if all_projects else "workspace",
        "workspace_filter": None if (all_projects or workspace is None) else str(workspace.resolve()),
        "sessions_scanned": len(files),
        "sessions_with_user_messages": sum(sources_counter.values()),
        "sources": dict(sorted(sources_counter.items())),
        "user_messages_count": total_msgs,
        "stage_counts": dict(stage_counter),
        "correction_count": correction_count,
        "rework_rate": rework_rate,
        "top_bottlenecks": top_bottlenecks,
        "recommended_next_habit": {
            "habit": recommended,
            "label": HABIT_LABELS.get(recommended, recommended),
            "action": HABIT_ADVICE.get(recommended, ""),
        },
        "candidate_rules": candidates,
    }


def render_lookback_markdown(report: dict[str, Any]) -> str:
    stages = report["stage_counts"]
    scope_desc = (
        "全部本机项目（--all-projects）"
        if report.get("scope") == "all_projects"
        else f"仅当前项目（{report.get('workspace_filter') or 'workspace'}）"
    )
    lines = [
        f"# Told You 最近 {report['days']} 天 AI 协作体检单",
        "",
        f"- 扫描范围：{scope_desc}",
        f"- 扫描会话文件：{report['sessions_scanned']} 份（有效用户对话 {report['sessions_with_user_messages']} 份）",
        f"- 分析用户提问：{report['user_messages_count']} 条（仅本地读取与脱敏，零上传）",
        f"- 阶段分布：探索 {stages['explore']} · 交付 {stages['execute']} · 验真 {stages['verify']} · 沉淀 {stages['reuse']}",
        f"- 纠偏/返工信号：{report['correction_count']} 次（纠偏率 {report['rework_rate']:.1%}）",
        "",
        "## 最常卡住的 2 个习惯",
    ]
    if report["top_bottlenecks"]:
        for item in report["top_bottlenecks"]:
            lines.append(f"- **{item['label']}**（`{item['habit']}`）：命中 {item['count']} 次")
    else:
        lines.append("- 最近未检测到明显纠偏信号；保持先复述对齐再执行即可。")

    rec = report["recommended_next_habit"]
    lines.extend(
        [
            "",
            "## 下周最值得先改掉的 1 个习惯",
            f"- **{rec['label']}**（`{rec['habit']}`）：{rec['action']}",
            "",
            "## 候选避坑规则（confidence: 0.3，需你确认后写入 ~/.told-you/profile.json）",
        ]
    )
    if report["candidate_rules"]:
        for cand in report["candidate_rules"]:
            lines.append(f"- `[{cand['habit_target']}]` {cand['rule']}")
    else:
        lines.append("- 暂无新候选规则。")
    return "\n".join(lines) + "\n"


def date_from_text(text: str) -> str | None:
    match = re.search(
        r"(?:截止(?:日期)?|到期|deadline|due\s+date)\s*[:：]?\s*(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})",
        text,
        re.I,
    )
    if not match:
        return None
    try:
        return date(int(match.group(1)), int(match.group(2)), int(match.group(3))).isoformat()
    except ValueError:
        return None


def transcript_metadata(text: str, key: str) -> str:
    label = {"platform": "平台", "agent": "智能体"}[key]
    match = re.search(rf"(?im)^\s*(?:{key}|{label})\s*[:：]\s*(.+?)\s*$", text)
    return match.group(1)[:80] if match else "待确认"


def format_bullets(items: list[str], fallback: str) -> str:
    return "\n".join(f"- {item}" for item in items) if items else f"- {fallback}"


def build_coach_question(
    takeaways: list[str],
    blocks: list[str],
    evidence: list[str],
    candidates: list[dict[str, Any]],
) -> str:
    if candidates:
        return f"本次检测到 {len(candidates)} 条纠偏瞬间，是否把其中长期有效的约束确认为你的个人规则（升级为 confidence 0.9）？"
    if not evidence:
        return "哪一个文件、输出或结果能证明今天这一步已经完成？（无证据时将保持待确认）"
    if not takeaways and not blocks:
        return "如果只留一句话总结今天最值得记住的变化或卡点，你会怎么说？"
    return "请确认上面的平台、智能体、下一步截止日是否准确；确认后可运行 profile_ops.py merge-draft 写入画像。"


def build_brief(transcript: str, profile: dict[str, Any], day: str) -> str:
    messages = user_messages(transcript)
    takeaways = extract_lines(messages, TAKEAWAY_PATTERNS, 6)
    blocks = extract_lines(messages, BLOCK_PATTERNS, 6)
    evidence = extract_lines(messages, EVIDENCE_PATTERNS, 6)
    next_steps = extract_lines(messages, NEXT_STEP_PATTERNS, 6)
    candidates = extract_candidate_rules(messages, day, 4)
    candidate_lines = [f"[{c['habit_target']}] {c['rule']}" for c in candidates]
    notes = "\n".join(messages)[:3500] or "未识别到用户消息；请人工确认当天记录。"
    coach_question = build_coach_question(takeaways, blocks, evidence, candidates)

    replacements = {
        "{{date}}": day,
        "{{maturity_level}}": str(profile.get("maturity_level", "L1_starter")),
        "{{active_focus}}": str((profile.get("active_focus") or {}).get("title") or profile.get("sub_direction") or "未设置"),
        "{{message_count}}": str(len(messages)),
        "{{takeaways}}": format_bullets(takeaways, "暂无明确收获，等待教练追问。"),
        "{{blocks}}": format_bullets(blocks, "暂无明确卡点，等待教练追问。"),
        "{{evidence}}": format_bullets(evidence, "暂无文件或结果证据，等待教练追问。"),
        "{{next_steps}}": format_bullets(next_steps, "暂无明确下一步，等待教练追问。"),
        "{{candidate_rules}}": format_bullets(candidate_lines, "本次未识别到明显纠偏瞬间。"),
        "{{coach_question}}": coach_question,
        "{{notes}}": notes,
    }
    if BRIEF_TEMPLATE_PATH.is_file():
        rendered = BRIEF_TEMPLATE_PATH.read_text(encoding="utf-8")
        for token, value in replacements.items():
            rendered = rendered.replace(token, value)
        return rendered if rendered.endswith("\n") else rendered + "\n"

    return (
        f"# Told You 会话复盘简报（{day}）\n\n"
        f"- 用户消息：{len(messages)} 条\n\n"
        f"## 收获\n{replacements['{{takeaways}}']}\n\n"
        f"## 卡点\n{replacements['{{blocks}}']}\n\n"
        f"## 证据\n{replacements['{{evidence}}']}\n\n"
        f"## 下一步候选\n{replacements['{{next_steps}}']}\n\n"
        f"## 待确认的避坑规则候选（confidence: 0.3）\n{replacements['{{candidate_rules}}']}\n\n"
        f"## 教练确认问题\n{coach_question}\n\n"
        f"## 原始记录（仅保留用户消息，截断至 3500 字符）\n{notes}\n"
    )


def build_event(transcript: str, day: str) -> dict[str, Any] | None:
    messages = user_messages(transcript)
    if not messages:
        return None
    takeaways = extract_lines(messages, TAKEAWAY_PATTERNS, 6)
    blocks = extract_lines(messages, BLOCK_PATTERNS, 6)
    evidence = extract_lines(messages, EVIDENCE_PATTERNS, 6)
    next_steps = extract_lines(messages, NEXT_STEP_PATTERNS, 6)
    candidates = extract_candidate_rules(messages, day, 4)
    raw_action = next_steps[0] if next_steps else "由教练确认下一步"
    action = re.split(r"[。；;\n]", raw_action)[0].strip() or "由教练确认下一步"
    due_date = date_from_text(action)
    return {
        "date": day,
        "source": "conversation",
        "platform": transcript_metadata(transcript, "platform"),
        "agent": transcript_metadata(transcript, "agent"),
        "notes": "\n".join(messages)[:3500],
        "takeaways": takeaways,
        "blocks": blocks,
        "evidence": evidence,
        "next_step": {"action": action, "owner": "我", "due_date": due_date, "status": "pending"},
        "candidate_rules": candidates,
        "pending_confirmation": True,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--auto", action="store_true", help="Scan local Agent history logs (requires --consent)")
    parser.add_argument("--consent", action="store_true", help="Explicit user consent to read local Agent history")
    parser.add_argument("--days", type=int, default=7, help="Lookback window in days (default: 7)")
    parser.add_argument("--source", choices=("all", "claude", "codex", "pi"), default="all")
    parser.add_argument("--home", type=Path, default=Path.home(), help="Home directory for history discovery")
    parser.add_argument("--workspace", type=Path, default=Path.cwd(), help="Workspace path for default project-scoped lookback")
    parser.add_argument("--all-projects", action="store_true", help="Scan sessions across all projects instead of only current workspace")
    parser.add_argument("--json", action="store_true", help="Print JSON output for --auto mode")
    parser.add_argument("--transcript", type=Path, help="Single-file transcript path (Mode B)")
    parser.add_argument("--profile", type=Path, default=None, help="Optional profile path (defaults to ~/.told-you/profile.json)")
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--out", type=Path, help="Optional Markdown output path")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass
    args = parse_args(argv)

    if args.auto:
        if not args.consent:
            print("lookback_sessions: --auto requires explicit --consent to read local Agent history.", file=sys.stderr)
            return 2
        report = run_auto_lookback(
            args.home.expanduser().resolve(),
            args.source,
            args.days,
            workspace=args.workspace.expanduser().resolve(),
            all_projects=args.all_projects,
        )
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(render_lookback_markdown(report), encoding="utf-8")
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        elif not args.out:
            print(render_lookback_markdown(report), end="")
        else:
            print(f"OK: wrote lookback checkup -> {args.out}")
        return 0

    if not args.transcript:
        print("lookback_sessions: specify either --auto --consent or --transcript <file>.", file=sys.stderr)
        return 1

    profile_path = args.profile.expanduser() if args.profile else default_profile_path()
    try:
        day = date.fromisoformat(args.date).isoformat()
        transcript = load_text(args.transcript)
        profile = json.loads(profile_path.read_text(encoding="utf-8-sig")) if profile_path.is_file() else {}
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"lookback_sessions: {exc}", file=sys.stderr)
        return 1

    brief = build_brief(transcript, profile, day)
    out = args.out or (Path.cwd() / "learning_brief.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(brief, encoding="utf-8")
    event = build_event(transcript, day)
    if event is not None:
        draft_path = out.with_name("learning_event_draft.json")
        draft_path.write_text(json.dumps(event, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote pending event draft: {draft_path} (candidate_rules={len(event['candidate_rules'])})")
        print("Profile left unchanged; confirm the draft, then run profile_ops.py merge-draft.")
    else:
        print("No user messages found; no event draft written.")
    print(f"Wrote learning brief: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
