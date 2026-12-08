#!/usr/bin/env python3
"""Extract a learning brief and a pending event draft without changing the profile."""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any


def load_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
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


def date_from_text(text: str) -> str | None:
    match = re.search(r"(?:截止(?:日期)?|到期|deadline|due\s+date)\s*[:：]?\s*(20\d{2})[-/.年](\d{1,2})[-/.月](\d{1,2})", text, re.I)
    if not match:
        return None
    try:
        return date(int(match.group(1)), int(match.group(2)), int(match.group(3))).isoformat()
    except ValueError:
        return None


def build_brief(transcript: str, profile: dict[str, Any], day: str) -> str:
    messages = user_messages(transcript)
    takeaways = extract_lines(messages, [r"学会", r"完成", r"理解", r"收获", r"发现", r"passed", r"done"], 6)
    blocks = extract_lines(messages, [r"卡住", r"报错", r"失败", r"不懂", r"问题", r"error", r"blocked"], 6)
    evidence = extract_lines(messages, [r"日志", r"截图", r"文件", r"结果", r"提交", r"url", r"路径", r"output"], 6)
    next_steps = extract_lines(messages, [r"下一步", r"明天", r"继续", r"待办", r"next", r"todo"], 6)
    notes = "\n".join(messages)[:3500] or "未识别到用户消息；请人工确认当天记录。"
    lines = [
        f"# Told You 学情会话简报（{day}）",
        "",
        f"- 阶段：{profile.get('maturity_level', 'L1_starter')}",
        f"- 当前方向：{(profile.get('active_focus') or {}).get('title', profile.get('sub_direction', '未设置'))}",
        f"- 用户消息：{len(messages)} 条",
        "",
        "## 收获",
        *([f"- {x}" for x in takeaways] or ["- 暂无明确收获，等待教练追问。"]),
        "",
        "## 卡点",
        *([f"- {x}" for x in blocks] or ["- 暂无明确卡点，等待教练追问。"]),
        "",
        "## 证据",
        *([f"- {x}" for x in evidence] or ["- 暂无文件或结果证据，等待教练追问。"]),
        "",
        "## 下一步候选",
        *([f"- {x}" for x in next_steps] or ["- 暂无明确下一步，等待教练追问。"]),
        "",
        "## 原始记录（仅保留用户消息，截断至 3500 字符）",
        notes,
        "",
    ]
    return "\n".join(lines)


def transcript_metadata(text: str, key: str) -> str:
    match = re.search(rf"(?im)^\s*(?:{key}|{ {'platform':'平台','agent':'智能体'}[key] })\s*[:：]\s*(.+?)\s*$", text)
    return match.group(1)[:80] if match else "待确认"


def build_event(transcript: str, profile: dict[str, Any], day: str) -> dict[str, Any] | None:
    messages = user_messages(transcript)
    if not messages:
        return None
    takeaways = extract_lines(messages, [r"学会", r"完成", r"理解", r"收获", r"发现"], 6)
    blocks = extract_lines(messages, [r"卡住", r"报错", r"失败", r"不懂", r"问题", r"error"], 6)
    evidence = extract_lines(messages, [r"日志", r"截图", r"文件", r"结果", r"提交", r"url", r"路径"], 6)
    next_steps = extract_lines(messages, [r"下一步", r"明天", r"继续", r"待办", r"next"], 6)
    raw_action = next_steps[0] if next_steps else "由教练确认下一步"
    action = re.split(r"[。；;\n]", raw_action)[0].strip()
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
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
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
        print(f"Wrote pending event draft: {draft_path}")
        print("Profile left unchanged; confirm the draft before merging it into user_profile.json.")
    else:
        print("No user messages found; no event draft written.")
    print(f"Wrote learning brief: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
