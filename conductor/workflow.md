# Workflow

## Development Flow
1. Create/edit JSON test files
2. Run pre-commit checks locally
3. Fix any validation errors
4. Commit clean files

## Quality Standards
- All JSON files must pass Prettier formatting
- No trailing whitespace
- No unnecessary double spaces in string values
- Required fields must be present (type, tags)
- Valid JSON syntax

## Phase Completion Verification and Checkpointing Protocol
After each phase:
1. Verify all tasks in the phase are complete
2. Run relevant validation checks
3. User confirms phase completion before proceeding
