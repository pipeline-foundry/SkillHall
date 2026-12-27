---
name: review-comment-editor
description: "Turn raw reviewer notes and diff findings into concise, severity-labelled pull-request review comments with exact anchors and minimal patch sketches. Use when you have raw review observations on a diff and need feedback authors can act on without confusion, noise, or condescending prose. Do not use for auditing a diff for regressions from scratch without review inputs (route to code/diff-regression-auditor), editing long-form prose (route to writing/anti-slop-editor), or approving and merging pull requests."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "code-review,pr-comments,severity-triage,diff-feedback,review-tone"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Review Comment Editor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_review_comments.py` deterministic verifier, `references/review-comment-rubric.md` domain rubric, `fixtures/` oracle pair). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Good review comments separate correctness blockers from personal taste and show the smallest concrete fix. Strip sarcasm, speculation stated as fact, and vague "this is messy" feedback.

## Inputs Expected

- Unified diff or code snippets with file paths and line numbers.
- Raw reviewer notes, possibly terse, emotional, ambiguous, or contradictory across reviewers.
- Team review severity conventions, if any exist.
- Project style or architecture conventions cited by reviewers.

## Abstract Capability Contract

- `read_target` to inspect the supplied diff, snippets, and reviewer notes within scope.
- `run_verifier` to execute `scripts/audit_review_comments.py` and record deterministic findings or pending checks.
- `propose_diff` to show minimal inline suggestions that fix the flagged issue without unrelated refactoring.
- `verify_state` to confirm every anchor, severity tag, and claim traces to a supplied artefact locator before reporting.
- `emit_report` to deliver the structured deliverable matching the Output Contract below.

## Execution Protocol

1. Parse raw notes into atomic comments, each anchored to an exact path and diff line; split notes that mix two files or two unrelated concerns.
2. Assign one severity to every item: `BLOCKING` (correctness bug, data loss, security hole, contract break, race), `IMPORTANT` (maintainability risk that causes near-term bugs), `NIT` (naming, style, or preference, always marked non-blocking), `QUESTION` (author clarification needed to judge correctness).
3. Separate objective findings from taste: rewrite subjective preferences as `NIT` with explicit non-blocking framing so no author mistakes style for a merge gate.
4. Rewrite each body in three parts: Observation (what the code does now, using exact identifiers, no mind-reading of intent), Impact (the specific input or scenario that triggers harm), and Ask or minimal fix (one concrete change).
5. Attach a `propose_diff` suggestion block of 1-10 changed lines only for `BLOCKING` or `IMPORTANT` items whose fix is unambiguous from local context; when the fix depends on product behaviour outside the diff, emit `QUESTION` instead of guessing a patch.
6. Deduplicate overlapping notes on the same anchor, and collapse contradictory reviewer asks into one `NEEDS_CONSENSUS` note naming both positions and the decision owner.
7. Drop or answer as resolved any stale note requesting a change already present in the current diff; group generated-artefact noise into at most one file-level note.
8. Emit the review-ready comment list plus a severity summary with counts, and state plainly that nothing was posted.

## Failure Modes / Anti-Patterns

- Subjective preference graded `BLOCKING`, or a real defect graded `NIT`, so the merge gate inverts.
- Unproven crash or data-loss claim asserted from reviewer confidence words instead of a shown call path.
- Invented line number where the note supplied none; `[LINE-TBD]` is the only correct substitute.
- Mixture of two files or two concerns in a single inline anchor.
- Banned tone: insults, "obviously", "as everyone knows", sarcasm, or mind-reading of author intent.
- Two opposing review comments left for the author to arbitrate without a `NEEDS_CONSENSUS` note.
- Suggestion block that rewrites the whole function or attaches to a `NIT`.
- Claiming comments were posted, or emitting an approval or merge action.

## Worked Example

Raw notes: "N1 on `src/price.py` line 42: floating point money maths, obviously broken, cast to float at the end lol. N2: use Decimal or integer basis points. N3 on `utils/helper2.py` line 10: rename `calc`."

Deliverable excerpt:

1. `src/price.py:42 | BLOCKING | int(amount * 0.9) truncates fractional cents through binary float` — Observation: `amount` is integer cents and `int()` truncates toward zero. Impact: one-cent mischarge at float boundaries. Minimal fix: `return (amount * 9) // 10`, preserving current truncation; N1 and N2 merge here because they target the same line and the same defect.
2. `utils/helper2.py:10 | NIT | Rename calc to compute_discount` — non-blocking naming preference, kept separate because it is a different file and concern.

Severity Summary: `BLOCKING=1, IMPORTANT=0, NIT=1, QUESTION=0, NEEDS_CONSENSUS=0`. Nothing posted.

Fixture check: `fixtures/review-comment-good.md` yields `RESULT: PASS` with exit code 0; `fixtures/review-comment-bad.md` yields `RESULT: FAIL` with missing-severity, bad-anchor, placeholder, tone, approval-action, and missing-summary blockers, exit code 1.

## Output Contract

- Inline comment list formatted `path/to/file.ext:line | SEVERITY | body`, one concern per item.
- Minimal `propose_diff` suggestion blocks inside `BLOCKING` or `IMPORTANT` comments only.
- Consolidated `NEEDS_CONSENSUS` notes replacing contradictory reviewer asks.
- Severity Summary with counts per label and an explicit statement that nothing was posted and no approval or merge action was taken.
- `[UNRESOLVED]` or `[LINE-TBD]` markers wherever evidence is missing, and never a fabricated anchor.

## Verification Before Finishing

- Run `python scripts/audit_review_comments.py fixtures/review-comment-good.md --format text --dry-run` and confirm exit code 0 with no blockers.
- Run `python scripts/audit_review_comments.py fixtures/review-comment-bad.md --format text --dry-run` and confirm exit code 1 with the expected blocker classes, proving the checks are not inert.
- Run `python scripts/audit_review_comments.py <draft.md> --format json` on the actual deliverable and confirm `"result": "PASS"` before reporting.
- Cross-check the draft against `references/review-comment-rubric.md` sections 2, 3, and 4 for severity, body structure, and tone.
- Confirm every path cited here exists on disk: `scripts/audit_review_comments.py`, `references/review-comment-rubric.md`, `fixtures/review-comment-good.md`, `fixtures/review-comment-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before claiming a bug is confirmed when the note is reviewer opinion only and the diff cannot prove execution reaches it; tag `QUESTION` or state the assumption explicitly.

STOP before posting comments to any forge or approving or requesting changes on the user's behalf; output review text only.

ESCALATE to the maintainer when reviewers disagree on an architectural direction beyond local comment scope, emitting `[ESCALATE] REASON: <blocker> | EVIDENCE: <artefact locator> | REQUIRED_DECISION: <owner and choice>`.

**Degraded mode:** if diff line numbers are missing, anchor to the nearest quoted line and mark `[LINE-TBD]` rather than inventing a number. If team severity jargon is undefined, preserve the domain term in the observation and paraphrase the concrete behaviour beside it. If generated artefacts such as lockfiles dominate the diff, emit one grouped note pointing at the generator or manifest source. After context compaction, re-anchor on the active diff and saved deliverable, then re-verify anchors and severities before changing any finding.
