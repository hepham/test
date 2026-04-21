# Spec: JSON Pre-commit Quality Gate

## Overview
Thêm pre-commit hook tự động kiểm tra chất lượng các file JSON test (`test_*.json`)
trước mỗi lần commit. Đảm bảo tất cả file đều đúng format, không có khoảng trắng thừa,
và không thiếu các field bắt buộc.

## Functional Requirements

### FR-1: Prettier Formatting
- Tất cả file `test_*.json` phải được format bằng `npx prettier --check`
- Nếu file chưa đúng format, pre-commit hook sẽ tự động chạy `npx prettier --write`
  để reformat, hoặc fail commit với hướng dẫn fix

### FR-2: No Trailing Spaces
- Không được có khoảng trắng ở cuối bất kỳ dòng nào
- Regex check: `/[ \t]+$/gm`

### FR-3: No Unnecessary Double Spaces in Values
- Trong giá trị string của JSON, không được có 2+ spaces liên tiếp
- Ví dụ lỗi: `"máy  rửa bát"` (2 spaces giữa "máy" và "rửa")
- Regex check trên string values: `/  +/` (2+ consecutive spaces)

### FR-4: Required Field — `type`
- Mỗi object trong array `turns` PHẢI có field `type`
- Giá trị không được rỗng

### FR-5: Required Field — `tags`
- Mỗi object trong array `invocations` PHẢI có field `tags`
- `tags` phải là array và không được rỗng

## Non-Functional Requirements
- Hook phải chạy nhanh (< 5s cho 100 files)
- Thông báo lỗi rõ ràng: chỉ ra file, dòng, và lý do lỗi
- Tương thích Windows (PowerShell)

## Acceptance Criteria
1. ✅ `pre-commit run --all-files` pass trên repo sạch
2. ✅ Commit bị chặn khi file JSON có trailing spaces
3. ✅ Commit bị chặn khi string value có double spaces
4. ✅ Commit bị chặn khi thiếu `type` trong turns
5. ✅ Commit bị chặn khi thiếu `tags` trong invocations
6. ✅ File được auto-format bởi Prettier trước khi check các rule khác

## Out of Scope
- Validate logic nghiệp vụ của test case
- Check các file JSON không phải test (ví dụ: package.json, config files)
- CI/CD integration (chỉ local pre-commit)
