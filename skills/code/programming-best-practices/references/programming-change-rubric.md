# Programming Change Rubric

## Table of Contents

- [1. Goal and Scope Bounds](#1-goal-and-scope-bounds)
- [2. Change Shape and Diff Discipline](#2-change-shape-and-diff-discipline)
- [3. Error Handling and Input Boundaries](#3-error-handling-and-input-boundaries)
- [4. Verification Evidence](#4-verification-evidence)
- [5. Severity Classes and Gate Behaviour](#5-severity-classes-and-gate-behaviour)
- [6. Anti-Patterns](#6-anti-patterns)
- [7. Edge Cases](#7-edge-cases)

## 1. Goal and Scope Bounds

- The change spec states one concrete requirement and the acceptance criteria that decide pass or fail, before any file is touched.
- Non-goals are written down explicitly: behaviour not requested, modules not in scope, refactors deferred.
- A requirement that is ambiguous in a way that changes behaviour is a STOP, not an assumption.
- Concrete failure mode: the spec names only "clean up the module", so nobody can tell whether the change succeeded.

## 2. Change Shape and Diff Discipline

- The diff is the smallest coherent change that satisfies the requirement; unrelated cleanup is a separate change.
- Every touched file has a reason in the change summary, and the risk of each row is stated (low/medium/high).
- More than five files touched for one behavioural requirement is a scope-smell that needs a stated justification.
- Existing helpers and conventions are searched before new abstractions are invented.
- Concrete failure mode: a one-line bug fix arrives inside a rename of forty files, making review and revert unsafe.

## 3. Error Handling and Input Boundaries

- External input is validated at the boundary where it enters the system, with the offending value identified in the error.
- Exceptions are caught narrowly and either re-raised with context or converted to an explicit, documented outcome.
- Fail-closed is the default: on invalid or unparseable input the system refuses the work rather than substituting a default.
- No silent swallow: an except clause that discards the failure without a log or an error is a defect, not style.
- Dynamic code execution and hardcoded credentials are defects regardless of surrounding quality.
- Concrete failure mode: malformed records are skipped silently and the batch reports success with fewer rows than it received.

## 4. Verification Evidence

- The spec records the exact commands that were run and the observed outcome of each one.
- A check that did not run is labelled with the unverified marker and the reason, never described as passing.
- New behaviour gets a test for the success path and for the failure path; tests are deterministic and need no network.
- Concrete failure mode: "tests pass" with no command, no counts, and no runner named.

## 5. Severity Classes and Gate Behaviour

| Class | Criteria | Gate behaviour |
| :--- | :--- | :--- |
| Critical | Silent error swallowing, fail-open defaults, missing boundary validation, hardcoded credentials, dynamic execution of input | Block the change |
| High | Missing acceptance criteria, unverifiable claim, unbounded diff with no justification, no failure-path test | Block merge until written |
| Medium | Missing non-goals, missing risk per file, unlabelled unverified check | Close before handing off |
| Low | Missing owner for an open question, style inconsistency inside the touched function | Track and fix later |

## 6. Anti-Patterns

- Placeholder text left in a spec presented for approval.
- "Fail-open" defaults that turn corrupted input into a plausible zero, empty list, or null.
- Broad except clauses that hide the failure location from the caller.
- Optimising a hot path before measuring it, or adding a dependency for logic the standard library already covers.
- Copying an unverified claim from a previous review into a new one.

## 7. Edge Cases

- Unknown error contract with callers: report both options as an open question with an owner instead of picking silently.
- Missing test runner: label every unrun check, and state what would be verified once the runner exists.
- Cross-team contract change: escalate for the owner's decision rather than changing a shared signature unilaterally.
- Lost context mid-review: re-read the spec and the current decision log before continuing.
- Change touching live or irreversible data: requires explicit written authorization before any command runs.
