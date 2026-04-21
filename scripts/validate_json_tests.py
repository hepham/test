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


def auto_fix_fields(obj):
    """Automatically strip trailing whitespaces and sync missing periods in string values."""
    modified = False
    
    if isinstance(obj, dict):
        # Auto strip trailing spaces and collapse double spaces inside strings
        for k, v in obj.items():
            if isinstance(v, str):
                # Xóa khoảng trắng 2 đầu và biến nhiều khoảng trắng liên tiếp thành 1
                stripped = DOUBLE_SPACE_RE.sub(" ", v.strip())
                if stripped != v:
                    obj[k] = stripped
                    modified = True

        # Auto sync periods
        for pair in [("request", "request_en"), ("nlg", "nlg_en")]:
            if pair[0] in obj and pair[1] in obj:
                v1, v2 = obj[pair[0]], obj[pair[1]]
                if isinstance(v1, str) and isinstance(v2, str):
                    has_dot1 = "." in v1
                    has_dot2 = "." in v2
                    if has_dot1 and not has_dot2:
                        obj[pair[1]] = v2 + "."
                        modified = True
                    elif has_dot2 and not has_dot1:
                        obj[pair[0]] = v1 + "."
                        modified = True
                        
        for value in obj.values():
            if auto_fix_fields(value):
                modified = True
    elif isinstance(obj, list):
        for item in obj:
            if auto_fix_fields(item):
                modified = True
                
    return modified


def check_turns_required_fields(data):
    """FR-4: Every object in turns[] must have non-empty 'type' and 'request' fields."""
    errors = []
    turns = data.get("turns", [])
    for i, turn in enumerate(turns):
        if not isinstance(turn, dict):
            errors.append(f"  turns[{i}]: Không phải là một object (dictionary)")
            continue
        
        if "type" not in turn:
            errors.append(f"  turns[{i}]: Thiếu trường 'type'")
        elif not turn["type"]:
            errors.append(f"  turns[{i}]: Trường 'type' không được để trống")
            
        if "request" not in turn:
            errors.append(f"  turns[{i}]: Thiếu trường 'request'")
        elif not turn["request"]:
            errors.append(f"  turns[{i}]: Trường 'request' không được để trống")
            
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
                errors.append(f"  turns[{i}].invocations[{j}]: Không phải là một object (dictionary)")
                continue
            if "tags" not in inv:
                errors.append(f"  turns[{i}].invocations[{j}]: Thiếu trường 'tags'")
            elif not isinstance(inv["tags"], list):
                errors.append(f"  turns[{i}].invocations[{j}]: Trường 'tags' phải là một mảng (array)")
            elif len(inv["tags"]) == 0:
                errors.append(f"  turns[{i}].invocations[{j}]: Mảng 'tags' không được để trống")
    return errors


def validate_file(filepath):
    """Run all validation checks on a single JSON file. Returns list of error strings."""
    errors = []
    is_fixed = False

    try:
        with open(filepath, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        return [f"  Lỗi cấu trúc JSON: {e}"], False

    # Auto-fix trailing spaces, double spaces and missing dots
    if auto_fix_fields(data):
        is_fixed = True
        with open(filepath, 'w', encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write('\n')
        errors.append(f"  [AUTO-FIX] Đã tự động xóa khoảng trắng kép/thừa và đồng bộ dấu chấm (.)")

    # FR-3: Double spaces in string values
    double_space_hits = find_double_spaces(data)
    for path, value in double_space_hits:
        preview = value[:60] + ("..." if len(value) > 60 else "")
        errors.append(f"  {path}: Có khoảng trắng kép (double spaces) trong giá trị → \"{preview}\"")

    # FR-4: Required 'type' and 'request' in turns
    errors.extend(check_turns_required_fields(data))

    # FR-5: Required 'tags' in invocations
    errors.extend(check_invocations_tags(data))

    return errors, is_fixed


def main():
    if len(sys.argv) < 2:
        print("Usage: validate_json_tests.py <file1> [file2] ...")
        sys.exit(1)

    exit_code = 0

    for filepath in sys.argv[1:]:
        path = Path(filepath)
        if not path.exists():
            print(f"BỎ QUA  {filepath} (Không tìm thấy file)")
            continue

        errors, is_fixed = validate_file(path)
        if errors or is_fixed:
            if is_fixed and len(errors) == 1 and errors[0].startswith("  [AUTO-FIX]"):
                print(f"ĐÃ SỬA  {filepath}")
                # Không bắt buộc fail script vì chỉ có lỗi auto-fix
            else:
                print(f"LỖI   {filepath}")
                exit_code = 1 # Thiết lập fail script do có lỗi không thể tự fix
            for err in errors:
                print(err)
        else:
            print(f"PASS  {filepath}")

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
