#!/usr/bin/env python3
"""Extract a learning brief, user correction signals, and a pending event draft without changing the profile."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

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
            elif isinstance(block, dict) and str(block.get("type", "")) == "text":
                value = block.get("text", "")
                if isinstance(value, str):
                    parts.append(value)
        return "\n".join(parts).strip()
    return ""


def record_message(item: dict[str, Any]) -> tuple[str, str]:
    record = item.get("message") if isinstance(item.get("message"), dict) else item
    return str(record.get("role", "")).lower(), content_text(record.get("content", ""))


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
            messages.append(content)
    if messages:
        return messages
    for raw in text.splitlines():
        line = raw.strip()
        if re.match(r"^(user|human|用户)\s*[:：]", line, re.I):
            if current:
                messages.append("\n".join(current).strip())
            current = [re.sub(r"^(user|human|用户)\s*[:：]\s*", "", line, flags=re.I)]
        elif re.match(r"^(assistant|ai|助手)\s*[:：]", line, re.I):
            if current:
                messages.append("\n".join(current).strip())
                current = []
        elif current:
            current.append(raw)
    if current:
        messages.append("\n".join(current).strip())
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
                messages.append(content)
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


def build_event(transcript: str, profile: dict[str, Any], day: str) -> dict[str, Any] | None:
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
    parser.add_argument("--transcript", required=True, type=Path)
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--out", type=Path)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    try:
        day = date.fromisoformat(args.date).isoformat()
        transcript = load_text(args.transcript)
        profile = json.loads(args.profile.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"distill_conversation: {exc}", file=sys.stderr)
        return 1
    brief = build_brief(transcript, profile, day)
    out = args.out or args.profile.with_name("learning_brief.md")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(brief, encoding="utf-8")
    event = build_event(transcript, profile, day)
    if event is not None:
        draft_path = args.profile.with_name("learning_event_draft.json")
        draft_path.write_text(json.dumps(event, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote pending event draft: {draft_path} (candidate_rules={len(event['candidate_rules'])})")
        print("Profile left unchanged; confirm the draft, then run profile_ops.py merge-draft.")
    else:
        print("No user messages found; no event draft written.")
    print(f"Wrote learning brief: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
