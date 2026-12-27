# Skill Contract Reference

## Table of Contents

- [Required Header and Sections](#required-header-and-sections)
- [Required Fields](#required-fields)
- [Negative Boundaries](#negative-boundaries)
- [Severity and Decision Criteria](#severity-and-decision-criteria)
- [Anti-Patterns](#anti-patterns)
- [Edge Cases](#edge-cases)

## Required Header and Sections

Every contract Markdown file must open with a title header (`H1` or `H2`) naming the skill or contract, followed by:

- a purpose or `description` paragraph stating what the contract covers and who it is for,
- an `Output Contract` section naming the exact deliverable fields (`STATUS`, `FINDINGS`, `NEXT_STEP`),
- explicit `STOP` and `Escalation` rules, and
- a `Degraded-Mode Fallbacks` section.

## Required Fields

| Field | Requirement |
| :--- | :--- |
| Title header | `H1`/`H2` line naming the contract; present on line 1..N of the file |
| Purpose / description | States what the contract covers and who it is for |
| Output contract | Names `STATUS`, `FINDINGS`, `NEXT_STEP` (or equivalent deliverable fields) |
| STOP / escalation rules | Conditions that halt work and the escalation payload format |
| Negative boundary | A `Do not use for ...`, `not for`, `avoid`, or `skip when` phrase |
| Degraded-mode fallbacks | Behavior when script execution or context is unavailable |

## Negative Boundaries

Every contract must state what it is NOT for. A `Do not use for ...`, `not for`, `avoid`, or `skip when` phrase is mandatory; contracts without one fail the `MISSING_NEGATIVE_BOUNDARY` rule because an ambiguous scope makes the skill fire on unrelated requests.

## Severity and Decision Criteria

- `CRITICAL` (fail-closed, blocks publication): unreadable or missing target, UTF-8 BOM or invalid encoding, missing title header, missing output contract section, missing STOP/escalation rules, missing negative boundary, placeholder content (`TODO`, `TBD`, `FIXME`, `PLACEHOLDER`, `lorem ipsum`, `XXX`).
- Directory target: every `*.md` file directly inside is validated and findings are aggregated; one failing file fails the directory.

## Anti-Patterns

- Reporting `PASS` on a missing or unreadable target instead of exiting with an error.
- Treating `TODO`/`TBD`/`FIXME` markers as acceptable in a published contract.
- Omitting the negative boundary so the skill's scope is ambiguous.
- Copying another skill's contract without adapting its sections, required fields, and scope to this skill.

## Edge Cases

- Empty file: `MISSING_TITLE_HEADER` plus all missing-section blockers.
- BOM or invalid UTF-8: encoding blocker before any content check.
- Directory with no `*.md` files: zero files scanned, `Verdict: PASS` (nothing to fail).
