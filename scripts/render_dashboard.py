#!/usr/bin/env python3
"""Validate and render the single-file Told You dashboard using only the stdlib."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any
from typing import Any

try:
    from .profile_contract import validate_profile
except ImportError:  # direct script execution
    from profile_contract import validate_profile

def read_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8-sig") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Profile must be a JSON object: {path}")
    return data


def json_for_script(value: Any) -> str:
    """Serialize JSON for an inline script without allowing HTML termination."""
    payload = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    return (
        payload.replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def render(profile_path: Path, template_path: Path, out_path: Path) -> None:
    profile = read_json(profile_path)
    root = Path(__file__).resolve().parent.parent
    errors = validate_profile(profile, root / "schemas" / "profile.schema.json")
    if errors:
        raise ValueError("Profile validation failed: " + "; ".join(errors))
    template = template_path.read_text(encoding="utf-8")
    marker = "__PROFILE_JSON__"
    if template.count(marker) != 1:
        raise ValueError(f"Template must contain exactly one {marker} marker")
    html = template.replace(marker, json_for_script(profile))
    if "\ufffd" in html:
        raise ValueError("Rendered dashboard contains U+FFFD replacement characters")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(html)


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", type=Path, default=Path("user_profile.json"))
    parser.add_argument(
        "--out", type=Path, default=Path("dashboard.html"), help="Output HTML path"
    )
    parser.add_argument(
        "--template",
        type=Path,
        default=root / "templates" / "dashboard.template.html",
        help=argparse.SUPPRESS,
    )
    args = parser.parse_args()
    try:
        render(args.profile, args.template, args.out)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f"render_dashboard: {exc}\n")
    print(f"Rendered {args.out} from {args.profile}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
