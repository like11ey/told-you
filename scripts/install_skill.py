#!/usr/bin/env python3
"""Install the lean runtime payload of Told You into an Agent skill directory using only the stdlib."""

from __future__ import annotations

import argparse
import fnmatch
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Iterable

SKILL_NAME = "told-you"
# Runtime-only payload: exclude repository showcase/maintenance directories (assets, tools, plugin manifests, README).
MANAGED_ITEMS = (
    "SKILL.md",
    "LICENSE",
    "commands",
    "experts",
    "references",
    "schemas",
    "scripts",
    "templates",
)
EXCLUDE_NAMES = {".git", "__pycache__", ".pytest_cache", ".DS_Store", "install_skill.py", "validate_skill.py"}
EXCLUDE_GLOBS = (
    "*.pyc",
    "*.local.json",
    "user_profile.json",
    "active_handoff.md",
    "learning_brief.md",
    "launch_plan.md",
    "learning_event_draft.json",
    ".env*",
    "*.pem",
    "*.key",
    "secrets*",
    "credentials*",
)
INSTALL_TARGETS = ("claude", "antigravity", "cursor", "codex", "pi", "workbuddy")
TARGETS = ("auto", *INSTALL_TARGETS, "all")


def ignore_names(_directory: str, names: list[str]) -> set[str]:
    ignored = {name for name in names if name in EXCLUDE_NAMES}
    ignored.update(
        name for name in names if any(fnmatch.fnmatch(name, pattern) for pattern in EXCLUDE_GLOBS)
    )
    return ignored


def is_nonempty(path: Path) -> bool:
    if not path.exists():
        return False
    return any(path.iterdir()) if path.is_dir() else True


def is_link(path: Path) -> bool:
    if path.is_symlink():
        return True
    if os.name == "nt" and path.exists():
        attributes = getattr(path.lstat(), "st_file_attributes", 0)
        return bool(attributes & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))
    return False


def remove_path(path: Path) -> None:
    if is_link(path):
        if path.is_symlink():
            path.unlink()
        else:
            os.rmdir(path)
    elif path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def copy_managed(source: Path, destination: Path) -> None:
    """Atomically stage and swap managed items while preserving user data at the destination root."""
    destination.mkdir(parents=True, exist_ok=True)
    stage_dir = Path(tempfile.mkdtemp(prefix=".told-you-stage-", dir=str(destination.parent)))
    backup_dir = Path(tempfile.mkdtemp(prefix=".told-you-backup-", dir=str(destination.parent)))
    swapped: list[str] = []
    backed_up: list[str] = []
    try:
        present_items: list[str] = []
        for name in MANAGED_ITEMS:
            src = source / name
            if not src.exists():
                continue
            staged = stage_dir / name
            if src.is_dir():
                shutil.copytree(src, staged, ignore=ignore_names)
            else:
                shutil.copy2(src, staged)
            present_items.append(name)

        for name in present_items:
            dst = destination / name
            if dst.exists() or is_link(dst):
                shutil.move(str(dst), str(backup_dir / name))
                backed_up.append(name)
            shutil.move(str(stage_dir / name), str(dst))
            swapped.append(name)
    except Exception:
        for name in reversed(swapped):
            dst = destination / name
            if dst.exists() or is_link(dst):
                remove_path(dst)
        for name in reversed(backed_up):
            saved = backup_dir / name
            if saved.exists() or is_link(saved):
                shutil.move(str(saved), str(destination / name))
        raise
    finally:
        shutil.rmtree(stage_dir, ignore_errors=True)
        shutil.rmtree(backup_dir, ignore_errors=True)


def target_path(target: str, home: Path, workspace: Path, cursor_scope: str = "user") -> Path:
    cursor_root = (workspace / ".cursor") if cursor_scope == "project" else (home / ".cursor")
    mapping = {
        "claude": home / ".claude" / "skills" / SKILL_NAME,
        "antigravity": home / ".gemini" / "config" / "skills" / SKILL_NAME,
        "cursor": cursor_root / "skills" / SKILL_NAME,
        "codex": home / ".agents" / "skills" / SKILL_NAME,
        "pi": home / ".pi" / "agent" / "skills" / SKILL_NAME,
        "workbuddy": home / ".workbuddy" / "skills" / SKILL_NAME,
    }
    return mapping[target]


def resolve_targets(target: str, home: Path, workspace: Path, cursor_scope: str = "user") -> list[str]:
    if target == "all":
        return list(INSTALL_TARGETS)
    if target != "auto":
        return [target]
    detected: list[str] = []
    for name in INSTALL_TARGETS:
        destination = target_path(name, home, workspace, cursor_scope=cursor_scope)
        if destination.parent.parent.exists() or (name == "codex" and (home / ".codex").exists()):
            detected.append(name)
    return detected


def install_one(source: Path, destination: Path, mode: str, force: bool, skip_links: bool = False) -> str:
    src = source.resolve()
    dest_is_link = is_link(destination)
    if dest_is_link and skip_links:
        return "skipped-link"
    dst = (destination.parent.resolve() / destination.name) if dest_is_link else destination.resolve()
    if dst == src or src.is_relative_to(dst) or dst.is_relative_to(src):
        raise ValueError(f"Refusing overlapping source and destination paths: {source} -> {destination}")
    exists = destination.exists() or destination.is_symlink()
    if exists and not force and (is_link(destination) or is_nonempty(destination)):
        raise FileExistsError(
            f"Target already exists and is not empty: {destination}. Re-run with --force to update."
        )
    if is_link(destination):
        remove_path(destination)
    if mode == "copy":
        copy_managed(source, destination)
        return "installed"
    if destination.exists():
        if not force:
            raise FileExistsError(
                f"Refusing to replace an existing path with a link: {destination}. "
                "Remove it manually or use --force."
            )
        remove_path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if mode == "junction":
        if os.name != "nt":
            raise ValueError("junction mode is only supported on Windows")
        result = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(destination), str(source)],
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            raise RuntimeError((result.stderr or result.stdout).strip() or "mklink /J failed")
        return "installed"
    os.symlink(source, destination, target_is_directory=True)
    return "installed"


def parse_args(argv: Iterable[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=TARGETS, default="auto")
    parser.add_argument("--mode", choices=("copy", "junction", "symlink"), default="copy")
    parser.add_argument("--cursor-scope", choices=("user", "project"), default="user", help="Install Cursor skill globally (~/.cursor/skills) or into --workspace/.cursor/skills")
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skip-links", action="store_true", help="Preserve existing symlink/junction installs instead of replacing them")
    return parser.parse_args(argv)


def main(argv: Iterable[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass
    args = parse_args(argv)
    source = Path(__file__).resolve().parent.parent
    if not (source / "SKILL.md").is_file():
        print("install_skill: SKILL.md not found beside scripts/", file=sys.stderr)
        return 1
    home = args.home.expanduser().resolve()
    workspace = args.workspace.expanduser().resolve()
    targets = resolve_targets(args.target, home, workspace, cursor_scope=args.cursor_scope)
    if not targets:
        print(
            "install_skill: auto found no existing Agent skill roots; "
            f"choose --target explicitly: {', '.join(INSTALL_TARGETS)}.",
            file=sys.stderr,
        )
        return 2
    for target in targets:
        destination = target_path(target, home, workspace, cursor_scope=args.cursor_scope)
        if args.dry_run:
            print(f"[dry-run] {target}: {args.mode} {source} -> {destination}")
            continue
        try:
            outcome = install_one(source, destination, args.mode, args.force, skip_links=args.skip_links)
        except (OSError, ValueError, RuntimeError) as exc:
            print(f"install_skill: {exc}", file=sys.stderr)
            return 1
        if outcome == "skipped-link":
            print(f"Skipped linked {SKILL_NAME} for {target} (use git pull in linked repo to update): {destination}")
            continue
        print(f"Installed {SKILL_NAME} for {target}: {destination}")
        if target == "claude" and (source / "commands" / "told-you.md").is_file():
            command_dir = home / ".claude" / "commands"
            command_file = command_dir / "told-you.md"
            try:
                command_dir.mkdir(parents=True, exist_ok=True)
                if command_file.exists() and not args.force:
                    print(f"Preserved existing command: {command_file} (use --force to replace)", file=sys.stderr)
                else:
                    shutil.copy2(source / "commands" / "told-you.md", command_file)
                    print(f"Installed /told-you command: {command_file}")
            except OSError as exc:
                print(f"install_skill: failed to install /told-you command: {exc}", file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
