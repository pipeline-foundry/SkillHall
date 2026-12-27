# Context Pack Rubric

## Table of Contents

- [1. Budget Declaration](#1-budget-declaration)
- [2. Selection Discipline](#2-selection-discipline)
- [3. Re-Anchoring and Deferral](#3-re-anchoring-and-deferral)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Budget Declaration

- The pack declares a hard cap in tokens, not a vague "small enough". The cap is the number that truncation would break.
- A contingency reserve (10-20 percent) is held back for follow-up reads. A pack that fills the cap exactly has no room for the one extra file the edit will require.
- The allocated total is arithmetic over the selected items and is stated explicitly. If the total cannot be computed from the item list, overflow is invisible.
- If the allocated total exceeds the cap, the pack fails before any reading happens. Silent overflow is the defect this budget exists to prevent.

## 2. Selection Discipline

- Every item is an excerpt with a line range or symbol, never the whole file, unless the whole file is genuinely the unit of context and its cost is stated.
- Every item carries a token estimate so the sum can be checked.
- Items are tiered: T0 for the target and its direct contract, T1 for call sites and verification, T2 for secondary consistency checks. Reading order follows the tiers.
- Each included item has a stated reason: the edit, the contract it must satisfy, the test that proves it, or the consistency check.

## 3. Re-Anchoring and Deferral

- Every included file records a content pin (blob sha, hash, or stable anchors) at pack time. After compaction the agent re-reads the manifest and verifies the pins before editing, so a stale excerpt cannot be applied to changed code.
- Excluded and deferred items are listed with the trigger that would pull them in. A pack with no exclusion list is indistinguishable from an unbounded read.
- Deferral is not deletion: it names what was skipped and why, so a later reviewer can see the coverage boundary.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No declared cap; whole-repository load; allocation exceeds the cap; no excerpt boundaries; no re-anchoring pins | Reject the pack; it will truncate or apply a stale edit |
| WARN | No contingency reserve; no tier ordering; exclusion list present but without triggers; token estimates rounded without a basis | Resolve before the first edit |
| INFO | Per-item reason missing; deferred trigger vague; pins use line numbers only | Track to closure |

## 5. Anti-Patterns

- "Load the entire repository so nothing is missed" under a fixed context window.
- Estimating the budget "by feel" and declaring it fits.
- Reading files in search-result order, so the target arrives after the token budget is exhausted.
- No exclusion list, so nobody can tell what the pack deliberately left out.
- A manifest with no content pins, re-read after compaction and applied to code that changed in between.
- Placeholders (`TBD`, `TODO`, `FIXME`) in the item table of a pack already in use.

## 6. Edge Cases

- Multi-file refactors: the cap must cover the union of every call site, or the pack is split into sequential phases with their own caps.
- Generated files: pin the generator version, not the generated output, when the output will be regenerated.
- Test files: load the specific failing cases, not the whole suite, and name the case ids.
- Files changed during the session: pins fail, which is the desired behaviour; re-read rather than proceeding on the stale excerpt.
- Compaction mid-edit: the manifest is the recovery point, so it must live somewhere that survives compaction.
