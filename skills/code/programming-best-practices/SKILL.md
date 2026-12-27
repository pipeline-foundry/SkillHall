---
name: programming-best-practices
description: "Apply disciplined programming practice when writing, reviewing, or refactoring code. Covers goal and acceptance criteria, minimal coherent diffs, explicit state and error handling, boundary input validation, fail-closed defaults, resource and dependency hygiene, and deterministic failure-path tests. Use when implementing a small feature, reviewing a patch for defect classes, or auditing a change spec before merge. Do not use for prose or documentation editing, system architecture ownership decisions, product prioritisation, or incident root-cause debugging."
license: MIT
compatibility: "Python 3.10+ for the bundled verifier; the review protocol itself is language-agnostic."
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Programming Best Practices

Honest status: Layer-1 static contract with verifier-backed depth. `scripts/audit_change_spec.py` checks a change spec for concrete blocking defect classes, `references/programming-change-rubric.md` carries the domain rubric, and `fixtures/` holds paired good/bad specs plus oracle suites. Empirical lift over an unaided reviewer is unmeasured.

Review or produce code changes that are correct, readable, minimal, and safe to revert. Prefer the existing repository conventions over new abstractions. Never invent requirements, and never widen scope silently.

## Use When

- Implementing a small, well-bounded feature or bug fix, with the acceptance criteria stated before editing.
- Reviewing a patch or pull request for defect classes: silent error swallowing, fail-open defaults, unvalidated external input, unbounded resource use, missing failure-path tests.
- Auditing a change spec, refactoring plan, or review comment set before merge.
- Deciding whether a change is small enough to ship as one reversible step.

## Do Not Use For

- Copy-editing prose, README wording, or documentation tone; use an editorial skill.
- Deciding which team owns a module or how packages should be decomposed; use an architecture skill.
- Ranking features, sprints, or roadmap items.
- Reproducing and root-causing an unknown crash; use a debugging skill first, then return here for the fix.
- Rewriting an entire codebase or performing unprompted multi-file restructuring.

## Abstract Capability Contract

- `read_target`: read the smallest relevant code, its callers, and its tests.
- `search_corpus`: find call sites, duplicate logic, and existing helpers before writing new ones.
- `propose_diff`: emit the smallest coherent change that satisfies the stated acceptance criteria.
- `run_verifier`: execute the narrowest meaningful checks, then broader checks when risk warrants.
- `verify_state`: confirm behaviour, invariants, error paths, and backward compatibility.
- `emit_report`: deliver the change spec with evidence and any unresolved risk.

## Protocol

1. Restate the requirement and its acceptance criteria as pass/fail statements; name the non-goals.
2. Read the target function, its direct callers, and the tests that already cover it. Search for an existing helper before adding one.
3. Choose the smallest coherent change; defer unrelated cleanup to a separate change and say so explicitly.
4. Make state ownership explicit: name who mutates shared state, and keep shared mutable state bounded and minimal.
5. Validate every external input at the boundary where it enters; on invalid data, refuse the work rather than substituting a default.
6. Handle errors explicitly: catch narrowly, re-raise with the offending value and location, or convert to a documented outcome. Never discard a failure silently.
7. Keep credentials out of source and logs; no dynamic execution of input; bound queues, buffers, and retries.
8. Measure before optimizing; remove repeated work only where the hot path is demonstrated, not assumed.
9. Do not add a dependency for logic the standard library or existing code already covers.
10. Add tests for the success path and every new failure path; keep them deterministic and free of network or clock dependence.
11. Run the targeted check, then the broader suite; record the exact command and observed result for each.
12. Keep the change reversible; never reset or discard unrelated work in the tree.
13. Write the change spec in the Output Contract shape, then run the verifier on it.

## Failure Modes and Anti-Patterns

- Silent swallow: an exception handler that drops the failure without a log or a returned error. Blocking defect.
- Fail-open default: corrupted input coerced to `0`, `[]`, `{}`, or `None` so the batch reports success with wrong data. Blocking defect.
- Missing boundary validation: malformed payloads surfacing as `KeyError` or type errors far from the entry point.
- Unverifiable claim: "tests pass" with no command, no runner, and no counts.
- Diff sprawl: a one-line fix wrapped in a rename of many files, making review and revert unsafe.
- Speculative abstraction: a new interface introduced for a single caller with no second use case.
- Premature optimization: restructuring a hot path on intuition, without a measurement.
- Placeholder leakage: `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` left in a spec presented for approval.

## Worked Example

Request: "Our payout parser drops bad records silently and returns zero amounts."

Spec excerpt: Goal - reject malformed external payload records and make each rejection visible to the caller. Acceptance criteria - a record missing a required key is rejected with the key name; a negative amount is rejected with no substituted value; a non-mapping record is rejected before field access; valid batches parse unchanged. Change summary - two files changed, boundary validation tightened in the parser and three rejection tests added, both risk low; non-goals stated as the upstream API and the storage layer. Error handling - the narrow exception is re-raised with the offending key and record index; no default coercion. Verification - `python -m pytest test_billing_batch.py -q` reports six passing tests, and the verifier run against the spec returns `RESULT: PASS`. Unresolved - none; all three callers propagate exceptions to the batch runner.

Fixture check: `fixtures/change-spec-good.md` returns `RESULT: PASS` with exit code 0. `fixtures/change-spec-bad.md` returns `RESULT: FAIL`, exit code 1, reporting unresolved placeholders, a swallowed exception, a fail-open default, dynamic execution, and an unbacked "tests pass" claim.

## Output Contract

```markdown
## Programming review - <target>

### 1. Goal and acceptance criteria
- requirement, pass/fail criteria, non-goals, compatibility constraints

### 2. Change summary
| File | Change | Reason | Risk |

### 3. Defects and risks
| Severity | Location | Issue | Why it matters | Fix |

### 4. Verification
- exact command, observed result, and any labeled unrun check

### 5. Unresolved
- items needing the author's ruling, each with an owner
```

Severity tags: `[CRITICAL]` correctness, security, or data-loss risk; `[LOGIC]` weakens behaviour or maintainability; `[UNCERTAIN]` needs a ruling. Every unrun check carries the unverified label and its reason.

## Verification Before Finishing

- Run `python scripts/audit_change_spec.py <spec.md> --format text --dry-run` and confirm exit code 0 with `RESULT: PASS`; a blocker means the change is not ready to hand off.
- Re-run with `--format json` when the result is consumed by a pipeline, and read `blocker_count` rather than the prose.
- Confirm every path cited here exists: `scripts/audit_change_spec.py`, `references/programming-change-rubric.md`, `fixtures/change-spec-good.md`, `fixtures/change-spec-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Confirm the spec states at least one executed command per claimed verification, and that unrun checks are labeled rather than described as passing.

## Stop and Escalate

STOP if the requirement or acceptance criteria are ambiguous in a way that changes observable behaviour; ask for the ruling instead of choosing silently.

STOP if the change requires secrets, touches live or irreversible data, or crosses a module ownership boundary without explicit written authorization.

ESCALATE when repository conventions conflict with the requested behaviour, when existing tests contradict it, when a dependency upgrade is unavoidable, or when a shared public contract must change.

```text
[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <refs> | REQUIRED_DECISION: <text>
```

## Degraded-Mode Fallback

- If no test runner is available, label every unrun check with the unverified marker and state what would be verified once it exists; never describe an unrun check as passing.
- If the verifier cannot run, fall back to reading `references/programming-change-rubric.md` section by section and report which rubric line each finding maps to.
- If the target is too large for one pass, review one function per pass and merge findings into a single spec.
- If repository conventions are unclear, state the assumption explicitly, tag it as uncertain, and continue.
- After lost session context, re-read the change spec and the decisions already recorded before continuing.