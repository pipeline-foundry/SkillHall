# Ownership Map Audit Rubric

Severity: `BLOCKER` blocks a PASS receipt, `WARN` must be recorded in the receipt, `INFO` is context only. Every claim needs a locator (rule number, path, or table row).

## 1. Precedence

- `BLOCKER` Precedence semantics are not declared, or are declared only after findings.
- `BLOCKER` `PRECEDENCE_TRAP`: a narrow rule's effective owner differs from author intent because a broader or later rule wins. Name the exact path that flips.
- `WARN` Negation patterns (`!` or `^`) present without a test path proving the exclusion.
- `WARN` Broad catch-all (`*`, `/`) is not last, so it overrides specific rules.
- `INFO` Record the host engine and version whose ordering you evaluated.

## 2. Coverage

- `BLOCKER` `CRITICAL_UNOWNED`: a critical path resolves to no owner, or only to a deleted/invalid handle.
- `BLOCKER` `UNOWNED_PATH` count is asserted as zero without a tree-derived per-path table.
- `WARN` Directory covered only by the catch-all rule.
- `WARN` Coverage claims present with no tree supplied (`[UNRESOLVED]` required instead).
- `INFO` Sparse trees (fewer than 5 files) weaken concentration statistics; say so.

## 3. Patterns And Handles

- `BLOCKER` `DEAD_PATTERN`: pattern matches zero files in the supplied tree, or glob syntax is malformed.
- `BLOCKER` `STALE_HANDLE`: user or team referenced by the map no longer exists.
- `BLOCKER` `UNASSIGNABLE_OWNER`: handle exists but cannot be requested as a reviewer.
- `WARN` Pattern uses `**` semantics that differ across hosts without a stated interpretation.
- `WARN` Case-sensitivity of handles unverified.
- `INFO` List matched-file counts per pattern so a later tree change is diffable.

## 4. Concentration

- `BLOCKER` `REVIEW_BOTTLENECK` or `BUS_FACTOR_RISK` stated without counts (files, critical paths, share).
- `BLOCKER` Sum of per-owner file counts does not equal the resolved file total.
- `WARN` One owner above 50% of files or critical paths is reported as acceptable without rationale.
- `WARN` Critical path has an individual owner and no team fallback.
- `INFO` Cross-check concentration against review history when supplied.

## 5. Receipt Integrity

- `BLOCKER` `STATUS: PASS` while any finding tag or `[UNRESOLVED]` remains open.
- `BLOCKER` `STATUS: FAIL` with no `[ESCALATE] REASON: ... | EVIDENCE: ... | REQUIRED_DECISION: ...` line.
- `BLOCKER` Missing sections: Rule Inventory, Path-to-Owner Resolution, Pattern And Handle Validation, Concentration, Audit Receipt.
- `BLOCKER` Fewer than two sample path tests with expected versus actual owner.
- `WARN` No `STATUS:` line at all, or more than one conflicting `STATUS:` line (counts twice).
- `INFO` Receipt should cite the artifact locators used for the tree and membership data.

## 6. Hygiene

- `BLOCKER` `TBD`, `TODO`, or `FIXME` left in the deliverable.
- `BLOCKER` UTF-8 BOM present, or non-UTF-8 bytes.
- `BLOCKER` Hidden zero-width characters.
- `WARN` Ownership file modified in place rather than reported.

## 7. Anti-patterns

- Copying the pattern list as the owner list and calling it coverage.
- Reporting percentages without the underlying counts.
- Silent pass-through of a deleted handle because "the pattern still matches".
- Auditing under first-match-wins on a last-match-wins host (or the reverse) without saying so.
- Treating a single individual as a safe critical-path owner.

## 8. Edge Cases

- Monorepo path prefixes: `/pkg-a/` and `/pkg-ab/` - a suffix boundary mistake silently widens a rule.
- Trailing-slash patterns: `/docs` vs `/docs/` may or may not be equivalent on the host.
- Owner on both a directory rule and a file rule: the later rule wins, not the more specific one.
- Empty ownership file: legitimate only when the receipt says every path is `UNOWNED_PATH`.
- Handles in a private team: assignability depends on visibility, not only existence.

## 9. Verifier Mapping

| Check | Severity | Covers |
|---|---|---|
| `encoding` | BLOCKER | BOM, non-UTF-8, zero-width |
| `placeholders` | BLOCKER | TBD/TODO/FIXME |
| `required_sections` | BLOCKER | section set |
| `precedence_declaration` | BLOCKER | declared order |
| `rule_inventory` | BLOCKER | inventory table with owners |
| `path_resolution` | BLOCKER | per-path table with effective owner |
| `sample_tests` | BLOCKER | expected vs actual owner rows |
| `receipt_status` | BLOCKER | single status line |
| `status_consistency` | BLOCKER | PASS/FAIL against open tags |
| `escalation` | BLOCKER | escalate line on FAIL |
| `quantified_findings` | BLOCKER | counts next to bottleneck tags |