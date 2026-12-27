# Sample Contract: catalog build smoke check

description: Validates the minimal skill contract and CI smoke path for a new skill package.
Do not use for production vulnerability detection or authorization decisions.

## Output Contract

- `STATUS`: `PASS` or `FAIL`
- `FINDINGS`: list of observed issues (may be empty)
- `NEXT_STEP`: one concrete action

## STOP and Escalation Rules

- `STOP` if the input is missing or unreadable.
- `ESCALATE` if a required output section cannot be produced.

## Degraded-Mode Fallbacks

- If structured output is unavailable, emit plain tagged lines: `STATUS: ... | FINDINGS: ... | NEXT_STEP: ...`.
