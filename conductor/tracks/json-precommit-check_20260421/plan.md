# Plan: JSON Pre-commit Quality Gate

## Phase 1: Setup Pre-commit Framework

- [x] Task 1: Tạo file `.pre-commit-config.yaml` với cấu hình cơ bản
  - Hook prettier cho JSON formatting (chỉ `test_*.json`)
  - Hook trailing-whitespace cho check khoảng trắng cuối dòng
  - Hook local script cho custom JSON validation

- [x] Task 2: Tạo script `scripts/validate_json_tests.py`
  - Check double spaces trong string values (FR-3)
  - Check required field `type` trong turns (FR-4)
  - Check required field `tags` trong invocations (FR-5)
  - Output rõ ràng: file, vấn đề, vị trí lỗi

- [x] Task 3: Cài đặt pre-commit và Prettier
  - `pip install pre-commit`
  - `pre-commit install`
  - Verify `npx prettier` hoạt động

- [x] Task: Conductor - User Manual Verification 'Phase 1' (Protocol in workflow.md)

## Phase 2: Testing & Validation

- [x] Task 1: Test với file JSON hiện tại (clean case)
  - Chạy `pre-commit run --all-files` — expect PASS

- [x] Task 2: Test với file JSON có lỗi (dirty cases)
  - Tạo file test có trailing spaces → expect FAIL
  - Tạo file test có double spaces trong value → expect FAIL
  - Tạo file test thiếu `type` → expect FAIL
  - Tạo file test thiếu `tags` → expect FAIL

- [x] Task 3: Fix file JSON hiện tại nếu có lỗi
  - Chạy prettier format
  - Fix các lỗi validation nếu phát hiện

- [x] Task: Conductor - User Manual Verification 'Phase 2' (Protocol in workflow.md)
