# Skill Claim Audit Rubric

## Table of Contents

- [Promise Strength Classification](#promise-strength-classification)
- [Coverage Classes](#coverage-classes)
- [Verdict Tags](#verdict-tags)
- [Empirical Receipt Rules](#empirical-receipt-rules)
- [Failure Modes and Severity](#failure-modes-and-severity)
- [Decision Criteria](#decision-criteria)
- [Anti-Patterns](#anti-patterns)
- [Edge Cases](#edge-cases)

## Promise Strength Classification

Tag every Capability Promise (`P1`..`Pn`) with an exact quote and locator:

- `DETERMINISTIC_VERIFIED`: the promise explicitly claims deterministic verification or automation by the bundled scripts (e.g. "deterministically verifies", "guarantees detection").
- `PROCEDURAL_GUIDED`: the promise describes an agent-performed heuristic workflow (e.g. "guides the model through review", "provides heuristics for").
- `MARKETING_SUPERLATIVE`: absolute or universal claims ("all", "100%", "zero false positives", "guarantees", "complete").

## Coverage Classes

Map each promise to exactly one class, evidenced by script source (line numbers, regex, function names):

- `FULLY_COVERED_BY_SCRIPT`: every condition required to substantiate the promise is deterministically tested.
- `PARTIALLY_COVERED`: the script tests a narrow subset; quantify the subset (e.g. "1 regex rule out of 10 named categories").
- `AGENT_PROCEDURE_ONLY`: no deterministic script check exists; verification relies on the agent following prose steps.
- `NO_SUPPORT`: the promise asserts a capability neither script nor protocol steps address.

## Verdict Tags

- `SUPPORTED_BY_VERIFIER`: promise strength matches coverage class and evidence.
- `OVERCLAIMED_NARROWER_VERIFIER`: promise is broader than what the script checks.
- `PROCEDURAL_NOT_VERIFIED`: a procedural promise honestly labeled as agent-guided (acceptable if `description` labels it non-deterministic).
- `EMPIRICAL_RECEIPT_MISSING`: accuracy/lift/VERIFIED claims without a valid receipt bound to the current `SKILL.md`.
- `UNSUPPORTED`: no evidence at all.

Package-level verdict: `ALIGNED`, `NEEDS_NARROWING`, or `BLOCKER_OVERCLAIM`.

## Empirical Receipt Rules

Any `VERIFIED`/`2×2 Verified` stamp or percentage claim requires a `promotion-receipt.json` in the skill directory such that:

1. The receipt parses as valid JSON.
2. If the audited file is `SKILL.md`, `skill_md_sha256` equals the SHA-256 of the current `SKILL.md` bytes (`STALE_RECEIPT_SHA` otherwise).
3. A static `lint_skill.py` PASS is not a receipt and never substantiates empirical lift or accuracy percentages.

## Failure Modes and Severity

- `CRITICAL`: `VERIFIED` stamp without a valid current receipt; unbacked percentage/accuracy metrics; package verdict `BLOCKER_OVERCLAIM` in high-risk domains (security/privacy/medical).
- `MODERATE`: placeholder content (`TODO`, `TBD`, `FIXME`, `PLACEHOLDER`, `XXX`, lorem ipsum); marketing superlatives (`100%`, "zero false positives", guarantees); weak eval oracles that test generic-word presence only.
- `MINOR`: docstring/code drift without user-facing impact; receipt present but scoped to a different file.

## Decision Criteria

- Trust script source, never filename or docstring (doc-code drift is itself a finding).
- A `PASS` from a regex that matches only a subset (e.g. adjacent string-literal concatenation) is not a safety proof; flag `FAIL_OPEN_PASS` semantics where zero hits imply `PASS`.
- A stale receipt (`skill_md_sha256` mismatch) invalidates every empirical claim on the current `SKILL.md` revision.
- Regression fixtures must exist for every documented failure mode the description promises to detect.

## Anti-Patterns

- Quoting a script's docstring as evidence of what it checks.
- Stamping `VERIFIED` on a lint-only skill.
- Caching `lint_status` and reusing it after `SKILL.md` edits.
- Using `contains_ci` of generic words as the sole oracle for hard-detection claims.
- Editing `SKILL.md` or scripts directly instead of emitting proposed diffs.

## Edge Cases

- Pure judgment skills with no `scripts/`: verify `description` makes no deterministic-verification claim; judge `AGENT_PROCEDURE_ONLY` scope honesty instead.
- Receipt files outside the skill folder: ask for the path and hash the receipt file before trusting embedded numbers.
- Corrupt or truncated `promotion-receipt.json`: treat receipt content as `[UNVERIFIED]`; do not regex-scrape numbers out of broken JSON.

## Finding Code Mapping (scripts/audit_skill_claims.py)

The deterministic scanner emits coded findings; map them to the severity
classes above when grading a package:

| Code | Severity class | Meaning |
| --- | --- | --- |
| B1 | CRITICAL | Unbacked numeric benchmark/accuracy/detection/speed claim without an evidence anchor |
| B2 | CRITICAL | Guarantee language (zero-error, guaranteed, 100%-style safety) without an evidence anchor |
| B3 | CRITICAL | VERIFIED or 2x2-style badge without a valid, SHA-pinned `promotion-receipt.json` |
| B4 | CRITICAL | Placeholder token in a frontmatter/data field |
| UNREADABLE | CRITICAL | Document cannot be read as UTF-8 |
| W1 | MODERATE | Placeholder token in body prose |
| I1 | MINOR | Vague hype/superlative without a numeric claim |
| I2 | MINOR | Anchored benchmark/guarantee claim (receipt contents unverified by the script) |
| I3 | INFO | Badge backed by a valid, hash-matched receipt (contents unverified by the script) |

Exit behavior: 0 = PASS (no blockers); 1 = any BLOCKER (fail-closed);
`--dry-run` reports findings only and always exits 0.
