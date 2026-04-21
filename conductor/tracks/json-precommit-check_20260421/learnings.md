# Track Learnings: json-precommit-check_20260421

Patterns, gotchas, and context discovered during implementation.

## Codebase Patterns (Inherited)

- JSON test files follow naming pattern: `test_*.json`
- JSON structure: `{ info: { locale, device, tags, version, agentic, tla_planning }, turns: [{ type, request, invocations: [{ id, tags, agent_id, ... }] }] }`
- Vietnamese locale is primary (`vi-VN`)

---

## [2026-04-21 11:46] - Phase 1 & 2: Pre-commit Quality Gate
- **Implemented:** Created `.pre-commit-config.yaml` to enforce formatting and wrote a custom python validator `validate_json_tests.py` to check for double spaces and required schema fields.
- **Learnings:**
  - Gotchas: The `pre-commit/mirrors-prettier` GitHub repo is archived. It is significantly better to use a local hook `npx prettier --write` alongside types tracking for prettier checks.
---
<!-- Learnings from implementation will be appended below -->
