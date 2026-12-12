#!/usr/bin/env python3
"""Standard-library validation for the profile schema subset used by Told You."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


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
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    raise ValueError
                date.fromisoformat(value)
            except ValueError:
                errors.append(f"{path}: invalid date")
        elif schema.get("format") == "date-time":
            try:
                match = re.fullmatch(
                    r"(\d{4}-\d{2}-\d{2})[Tt](\d{2}:\d{2}:\d{2})(\.\d+)?([Zz]|[+-]\d{2}:\d{2})",
                    value,
                )
                if not match:
                    raise ValueError
                fraction = (match.group(3) or "")[1:]
                fraction = (fraction + "000000")[:6]
                normalized = (
                    f"{match.group(1)}T{match.group(2)}"
                    f"{'.' + fraction if fraction else ''}{match.group(4).upper()}"
                )
                datetime.fromisoformat(normalized.replace("Z", "+00:00"))
            except ValueError:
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
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: too many items")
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
            if_schema = subschema["if"]
            if_props = if_schema.get("properties") if isinstance(if_schema, dict) else None
            missing_if_key = (
                isinstance(value, dict)
                and isinstance(if_props, dict)
                and any(key not in value for key in if_props)
            )
            condition_errors = ["missing if property"] if missing_if_key else validate_value(value, if_schema, path)
            if not condition_errors:
                errors.extend(validate_value(value, subschema.get("then", {}), path))
            else:
                errors.extend(validate_value(value, subschema.get("else", {}), path))
        else:
            errors.extend(validate_value(value, subschema, path))
    return errors


def load_schema(path: Path) -> dict[str, Any]:
    schema = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(schema, dict):
        raise ValueError(f"Schema must be a JSON object: {path}")
    return schema


def default_profile_path() -> Path:
    override = os.environ.get("TOLD_YOU_PROFILE", "").strip()
    if override:
        return Path(override).expanduser()
    return Path.home() / ".told-you" / "profile.json"


def validate_profile(profile: dict[str, Any], schema_path: Path) -> list[str]:
    return validate_value(profile, load_schema(schema_path), "profile")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a Told You profile JSON file.")
    parser.add_argument("--profile", default=None, help="Path to profile JSON (defaults to ~/.told-you/profile.json)")
    args = parser.parse_args(argv)
    profile_path = Path(args.profile).expanduser() if args.profile else default_profile_path()
    schema_path = Path(__file__).resolve().parent.parent / "schemas" / "profile.schema.json"
    try:
        profile = json.loads(profile_path.read_text(encoding="utf-8-sig"))
        errors = validate_profile(profile, schema_path)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Profile validation failed: {exc}", file=sys.stderr)
        return 1
    if errors:
        print("Profile validation failed: " + "; ".join(errors), file=sys.stderr)
        return 1
    print(f"OK: {profile_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
