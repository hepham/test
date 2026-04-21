"""
JSON Test File Validator — Pre-commit Hook

Validates test_*.json files for:
  FR-3: No double spaces in string values
  FR-4: Required 'type' field in every turns[] object
  FR-5: Required 'tags' field (non-empty array) in every invocations[] object
"""

import json
import re
import sys
from pathlib import Path

DOUBLE_SPACE_RE = re.compile(r"  +")


def find_double_spaces(obj, path="$"):
    """Recursively find string values containing 2+ consecutive spaces."""
    errors = []
    if isinstance(obj, str):
        if DOUBLE_SPACE_RE.search(obj):
            errors.append((path, obj))
    elif isinstance(obj, dict):
        for key, value in obj.items():
            errors.extend(find_double_spaces(value, f"{path}.{key}"))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            errors.extend(find_double_spaces(item, f"{path}[{i}]"))
    return errors


def check_turns_type(data):
    """FR-4: Every object in turns[] must have a non-empty 'type' field."""
    errors = []
    turns = data.get("turns", [])
    for i, turn in enumerate(turns):
        if not isinstance(turn, dict):
            errors.append(f"  turns[{i}]: not an object")
            continue
        if "type" not in turn:
            errors.append(f"  turns[{i}]: missing 'type' field")
        elif not turn["type"]:
            errors.append(f"  turns[{i}]: 'type' field is empty")
    return errors


def check_invocations_tags(data):
    """FR-5: Every object in invocations[] must have a non-empty 'tags' array."""
    errors = []
    turns = data.get("turns", [])
    for i, turn in enumerate(turns):
        if not isinstance(turn, dict):
            continue
        invocations = turn.get("invocations", [])
        for j, inv in enumerate(invocations):
            if not isinstance(inv, dict):
                errors.append(f"  turns[{i}].invocations[{j}]: not an object")
                continue
            if "tags" not in inv:
                errors.append(f"  turns[{i}].invocations[{j}]: missing 'tags' field")
            elif not isinstance(inv["tags"], list):
                errors.append(f"  turns[{i}].invocations[{j}]: 'tags' must be an array")
            elif len(inv["tags"]) == 0:
                errors.append(f"  turns[{i}].invocations[{j}]: 'tags' array is empty")
    return errors


def validate_file(filepath):
    """Run all validation checks on a single JSON file. Returns list of error strings."""
    errors = []

    try:
        with open(filepath, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return [f"  Invalid JSON: {e}"]

    # FR-3: Double spaces in string values
    double_space_hits = find_double_spaces(data)
    for path, value in double_space_hits:
        preview = value[:60] + ("..." if len(value) > 60 else "")
        errors.append(f"  {path}: double spaces in value → \"{preview}\"")

    # FR-4: Required 'type' in turns
    errors.extend(check_turns_type(data))

    # FR-5: Required 'tags' in invocations
    errors.extend(check_invocations_tags(data))

    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: validate_json_tests.py <file1> [file2] ...")
        sys.exit(1)

    exit_code = 0

    for filepath in sys.argv[1:]:
        path = Path(filepath)
        if not path.exists():
            print(f"SKIP  {filepath} (not found)")
            continue

        errors = validate_file(path)
        if errors:
            print(f"FAIL  {filepath}")
            for err in errors:
                print(err)
            exit_code = 1
        else:
            print(f"PASS  {filepath}")

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
