# Contract Checklist — hello-contract

Concise domain rubric for validating skill and contract files. Applied by
`scripts/verify_hello_contract.py` and by reviewers before finishing work.

## Contract validation criteria

- [ ] Non-empty scope/summary (frontmatter `description`, or a Summary/Scope section in the body).
- [ ] Explicit input contract: accepted input, its form, and what counts as valid input.
- [ ] Explicit output contract: exact output fields, statuses, and their meanings.
- [ ] Negative boundary: an explicit `Do not use for` statement scoping the skill out.
- [ ] Stop / degraded condition: what triggers STOP, escalation, or a degraded-mode fallback.
- [ ] UTF-8 without BOM; valid YAML frontmatter when present.
- [ ] Zero placeholder tokens: no to-be-determined, to-do, fix-me, or stub markers.

## Common contract failure modes / anti-patterns

- Silent acceptance of missing or unreadable input instead of STOP.
- Fabricated findings or oracle outputs to fill contract gaps.
- Vague output contract ("report the result" without fields or statuses).
- Missing negative boundary, so the skill is applied outside its scope.
- Degraded mode that falls back silently without recording the fallback in findings.
- Placeholder tokens left in scope, input, or output sections.
- Lookahead leakage: findings based on content outside the provided target.
- Status flags used as a substitute for actual verification.

## Severity levels

- `BLOCKER` — fail-closed (exit 1): missing or empty scope/summary, missing explicit input/output contract, missing `Do not use for` negative boundary, missing stop/degraded condition, UTF-8 BOM or invalid encoding, any placeholder token (TBD, TODO, FIXME, XXX, PLACEHOLDER, STUB) in scope/input/output.
- `WARN` — review before finishing: vague output contract, missing optional sections, non-standard frontmatter key, reference over 100 lines without a table of contents.
- `INFO` — observation only: dry-run validation performed, no mutations made.

## Edge cases

- Empty or unreadable input: STOP, never fabricate.
- Malformed JSON/YAML input: FAIL with an invalid-schema finding, exit 1.
- Input too large for one pass: process in chunks and merge findings.
- Structured output unavailable: emit plain tagged lines (`STATUS: | FINDINGS: | NEXT_STEP:`).
- Frontmatter present but never closed: treat whole file as body; sections still required.
- BOM or non-UTF-8 bytes: fail-closed with an encoding finding.
