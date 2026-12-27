# Review Comment Rubric

## Table of Contents

- [1. Comment Anchoring Rules](#1-comment-anchoring-rules)
- [2. Severity Assignment Rules](#2-severity-assignment-rules)
- [3. Body Structure Rules](#3-body-structure-rules)
- [4. Tone and Claim Discipline](#4-tone-and-claim-discipline)
- [5. Consolidation and Contradiction Rules](#5-consolidation-and-contradiction-rules)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Comment Anchoring Rules

- Every emitted comment carries an exact anchor `path/to/file.ext:line` taken from the diff or a quoted source line; a file with no line number gets a file-level anchor and an explicit `[LINE-TBD]` marker, never an invented number.
- One comment covers one concern in one file. A raw note that mixes two files or two unrelated defects is split into separate items, not merged for brevity.
- An anchor that cannot be found in the supplied diff is an unresolved item and must be labelled accordingly instead of silently posted as inline feedback.
- Concrete failure modes: comment anchored to line 0; two files in a single inline anchor; anchor copied from a reviewer's stale commit.

## 2. Severity Assignment Rules

- `BLOCKING`: correctness bug, data loss, security hole, contract break, or race condition provable from the supplied diff.
- `IMPORTANT`: maintainability risk with a near-term bug path; author must fix or explicitly acknowledge before merge.
- `NIT`: naming, formatting, or preference; always stated as non-blocking so it cannot be mistaken for a merge gate.
- `QUESTION`: author clarification required because the diff alone cannot settle correctness.
- `NEEDS_CONSENSUS`: reviewers disagree; conflicts resolve into one consolidation note instead of two opposing asks.
- Concrete failure modes: style preference graded `BLOCKING`; unproven crash claim graded `BLOCKING`; every item graded `NIT`, hiding a real defect.

## 3. Body Structure Rules

- Each body states Observation (what the code does now, using exact identifiers), Impact (the input or scenario that triggers harm), and Ask or minimal fix (one concrete change).
- A `suggestion` block is included only for `BLOCKING` or `IMPORTANT` items whose fix is unambiguous from local context, and stays at 1-10 changed lines.
- When a correct fix depends on product behaviour outside the diff, the item becomes `QUESTION` with no patch; guessing a patch is prohibited.
- Concrete failure modes: patch that rewrites the whole function; suggestion block on a `NIT`; body that restates the code without stating impact.

## 4. Tone and Claim Discipline

- Banned in output: insults, "obviously", "as everyone knows", sarcasm, mind-reading of author intent, exclamation-mark ridicule.
- Every factual claim about runtime behaviour traces to a supplied artefact locator; otherwise it is downgraded to `QUESTION` or marked `[UNRESOLVED]`.
- Reviewer confidence words ("definitely", "100%") are not evidence and never upgrade severity.
- Concrete failure modes: "the author clearly never tested this"; asserting production crash with no call path shown.

## 5. Consolidation and Contradiction Rules

- Duplicate or overlapping notes on the same anchor merge into one comment that keeps every distinct technical point.
- Contradictory reviewer asks become exactly one `NEEDS_CONSENSUS` note naming both positions and the decision owner.
- Stale notes asking for a change already present in the current diff are dropped or answered as resolved, never re-posted as requests.
- Generated artefacts (lockfiles, codegen output) collapse into at most one file-level note pointing at the generator or manifest source.

## 6. Severity Classes

| Class | Rubric severity | Gate behaviour |
| :--- | :--- | :--- |
| BLOCKER | Correctness, data loss, security, contract break, race | Must be fixed or explicitly disputed before merge |
| BLOCKER | Missing anchor, unresolved placeholder, invented line number, approval or merge verb | Review deliverable is rejected outright |
| WARN | Unstated impact, `NIT` phrased as blocking, suggestion block outside `BLOCKING`/`IMPORTANT` | Fix before posting |
| INFO | Optional wording polish, summary formatting | No action required |

## 7. Edge Cases

- Diff line numbers absent in raw notes: anchor to the nearest quoted line and mark `[LINE-TBD]`; never guess.
- Reviewers disagreement spanning architecture beyond one comment: escalate to maintainer instead of adjudicating locally.
- Generated-file flood: one grouped note plus generator reference, no inline per-line noise.
- Partial context or resumed session: re-read the active diff and prior deliverable, then re-verify anchors before changing severity.
- Missing team convention for severity wording: emit the four canonical labels and state the assumption instead of inventing in-house grades.
