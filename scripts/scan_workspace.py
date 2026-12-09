#!/usr/bin/env python3
"""Read-only, top-level workspace discovery for Told You."""

from __future__ import annotations

import argparse
import json
import os
import platform
import sys
from collections import Counter
from pathlib import Path
from typing import Any

RULE_FILES = ("AGENTS.md", "CLAUDE.md", ".cursorrules")
DEFAULT_DIR_NAMES = {"desktop", "downloads", "documents", "桌面", "下载"}


def scan_workspace(workspace: Path) -> dict[str, Any]:
    root = workspace.resolve()
    if not root.is_dir():
        raise ValueError(f"Workspace does not exist or is not a directory: {root}")

    extensions: Counter[str] = Counter()
    file_count = 0
    directory_count = 0
    top_level: list[dict[str, Any]] = []
    present_rules: list[str] = []

    with os.scandir(root) as entries:
        for entry in sorted(entries, key=lambda item: item.name.lower()):
            if entry.name == ".git":
                continue
            try:
                if entry.is_dir(follow_symlinks=False):
                    directory_count += 1
                    top_level.append({"name": entry.name, "type": "directory"})
                elif entry.is_file(follow_symlinks=False):
                    file_count += 1
                    suffix = Path(entry.name).suffix.lower() or "<none>"
                    extensions[suffix] += 1
                    top_level.append({"name": entry.name, "type": "file", "extension": suffix})
                    if entry.name in RULE_FILES:
                        present_rules.append(entry.name)
            except OSError:
                top_level.append({"name": entry.name, "type": "unreadable"})

    profile_present = (root / "user_profile.json").is_file()
    override_profile = os.environ.get("TOLD_YOU_PROFILE", "").strip()
    global_profile_path = Path(override_profile).expanduser() if override_profile else (Path.home() / ".told-you" / "profile.json")
    has_global_profile = global_profile_path.is_file()
    handoff_present = (root / "active_handoff.md").is_file()
    discoveries: list[str] = []
    if not profile_present and not has_global_profile:
        discoveries.append("missing profile (~/.told-you/profile.json or local user_profile.json); quick-win first, then lightweight init")
    if not handoff_present:
        discoveries.append("missing active_handoff.md; create a <=12-line handoff before switching sessions")
    if not present_rules:
        discoveries.append("no AGENTS.md/CLAUDE.md/.cursorrules found; export only confirmed rules")
    if file_count >= 40:
        discoveries.append("top-level file count is high; propose a minimal 00_inbox to 05_archive structure")
    if any(item["type"] == "unreadable" for item in top_level):
        discoveries.append("some top-level entries were unreadable; do not guess their contents")

    return {
        "workspace": str(root),
        "os": platform.system().lower(),
        "workspace_name": root.name,
        "is_default_like_dir": root.name.lower() in DEFAULT_DIR_NAMES,
        "top_level_file_count": file_count,
        "directory_count": directory_count,
        "extension_mix": dict(sorted(extensions.items())),
        "has_profile": profile_present,
        "has_global_profile": has_global_profile,
        "global_profile_path": str(global_profile_path),
        "has_active_handoff": handoff_present,
        "existing_rule_files": present_rules,
        "suggested_findings": discoveries,
        "scan_policy": {
            "read_only": True,
            "recursive": False,
            "skipped": [".git"],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan a workspace top level without changing any files.")
    parser.add_argument("--workspace", required=True, help="Workspace directory to inspect")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()

    try:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        report = scan_workspace(Path(args.workspace))
    except (OSError, ValueError, RuntimeError) as exc:
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        print(f"Workspace scan failed: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    else:
        print(f"Workspace: {report['workspace']}")
        print(f"OS: {report['os']} | files: {report['top_level_file_count']} | directories: {report['directory_count']}")
        print("Artifacts: " + json.dumps({"profile": report["has_profile"], "active_handoff": report["has_active_handoff"], "rules": report["existing_rule_files"]}, ensure_ascii=False))
        for discovery in report["suggested_findings"]:
            print(f"- {discovery}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
