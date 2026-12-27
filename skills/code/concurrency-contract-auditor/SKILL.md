---
name: concurrency-contract-auditor
description: "Audit concurrent and asynchronous code for named shared state, stated invariants, mutual exclusion, lock ordering, atomicity of check-then-act, cancellation and cleanup, task lifetime, and concrete interleaving evidence. Use when awaits, callbacks, workers, or locks can interleave and corrupt state or leak resources. Do not use for database isolation-level analysis, cache freshness policy, offline conflict design, or throughput-based lock tuning."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "concurrency-audit,race-conditions,lock-ordering,cancellation,shared-state"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Concurrency Contract Auditor

Produce an evidence-backed audit of an interleaving-sensitive design: name the shared state, state the invariant, name the mechanism, and provide a reproduction. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- The code paths that touch shared state, plus every actor that can run them concurrently.
- Synchronization primitives in use (locks, actors, channels, atomics, transactions).
- Lifecycle hooks: startup, shutdown, cancellation, retries, and timeouts.
- Existing tests, race-detector runs, and any reported intermittent failures.

## Abstract Capability Contract

- `read_target` to inspect the supplied code, traces, and audit notes.
- `run_verifier` to execute `scripts/audit_concurrency_contract.py` and record deterministic findings.
- `verify_state` to separate observed interleavings from hypothesized ones.
- `emit_report` to deliver the graded defect list with a reproduction per defect.

## Protocol

1. Enumerate the actors: request handlers, workers, timers, retry loops, compaction jobs. Missing an actor invalidates the audit.
2. Name each shared mutable resource and the invariant that must hold across every interleaving.
3. For each write path, name the mechanism and show it covers every actor. Flag check-then-act sequences that lack an atomic primitive.
4. If two or more locks exist, document the acquisition hierarchy and the check that enforces it.
5. Check cancellation and deadlines: where the token is observed and what happens to partial work.
6. Check cleanup paths: `finally`/defer/scope guard on every exit, locks released, handles closed, tasks joined.
7. Confirm bounded concurrency and a queue bound.
8. Produce evidence: a deterministic schedule trace, race-detector run, or stress test that asserts the invariant after each step. Grade every gap.

## Failure Modes / Anti-Patterns

- "Locking is unnecessary because the operation is fast" on shared mutable state.
- Check-then-act without compare-and-set, so two actors both debit the same balance.
- Two locks taken in call-path order, producing a deadlock under load.
- `await` inside a critical section, so the lock outlives the logical operation.
- One thread or goroutine per request with no pool or queue bound.
- Assuming single-threaded execution because the code reads synchronously.
- "No deadlock observed in testing" offered as evidence of absence.
- Placeholders (`TBD`, `TODO`, `FIXME`) standing in for the interleaving analysis.

## Worked Example

Input: "Transfer handler and settlement worker both write `balances[cp]`; we check the balance then debit it; locking is unnecessary because it is fast; we spawn a thread per request."

Findings: `lock-elided` (shared mutable state with no mechanism), `toctou-unprotected` (check-then-act with no CAS), `unbounded-concurrency` (thread per request, no pool), `multi-lock-without-order` when a second lock appears, and `missing-interleaving-evidence`. Repair: single-writer actor over a bounded queue, immutable snapshot for readers, ledger-then-audit lock hierarchy enforced statically, 2-second deadline checked before each command, drain-and-join on shutdown, and a deterministic schedule trace plus a 10,000-interleaving stress test asserting the invariant after each step.

Fixture check: `fixtures/concurrency-contract-good.md` passes with exit code 0. `fixtures/concurrency-contract-bad.md` fails with `lock-elided`, `toctou-unprotected`, `unbounded-concurrency`, `missing-invariant`, `missing-lock-ordering`, `missing-cancellation`, `missing-cleanup`, `missing-interleaving-evidence`, and `missing-lifecycle` blockers, exit code 1.

## Output Contract

- Actor inventory and shared-resource inventory with the invariant per resource.
- Mechanism table: resource, mechanism, actors covered, gap if any.
- Lock hierarchy and the check that enforces it.
- Cancellation, cleanup, and lifecycle findings with the exact exit path affected.
- Evidence section: the reproduction or trace per defect, and an explicit statement when evidence is missing.
- Graded findings (BLOCKER / WARN / INFO) with the interleaving that triggers each.

## Verification Before Finishing

- Run `python scripts/audit_concurrency_contract.py fixtures/concurrency-contract-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_concurrency_contract.py fixtures/concurrency-contract-bad.md --format text --dry-run` and confirm exit code 1 with the blocker list above.
- Confirm every claimed interleaving has a trace, test, or explicit `unverified` label.
- Confirm `references/concurrency-contract-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- Reproducing the race requires modifying production data or running against live traffic; request a staging reproduction instead.
- The concurrency model depends on a framework guarantee that is not documented (for example a router's request isolation); request the guarantee before concluding.
- The defect is in a third-party library; report the evidence and the integration point rather than proposing an upstream patch.

Do not use this skill for database isolation levels, cache TTL policy, or throughput tuning.

## Degraded-Mode Fallback

- If only a stack trace or incident report is available, audit the described interleaving and mark all unobserved paths `unverified`.
- If the verifier cannot run, apply `references/concurrency-contract-rubric.md` manually and state that the deterministic gate did not execute.
- If the code cannot be executed, deliver a hypothesized interleaving with the exact schedule needed to confirm it.
- After lost session context, re-read the audit note and open findings before continuing.
