---
name: transaction-isolation-auditor
description: "Audits concrete concurrent transaction interleavings against the storage invariants the application depends on, including isolation-level effects, constraints, locks, deadlocks and retry behavior. Use when duplicate writes, lost updates, write skew, phantom reads or retry side effects put a read or write invariant at risk. Do not use for generic database migration planning, query tuning, or API idempotency key design outside storage state."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "data"
  tags: "transaction-isolation,concurrency,data-integrity,deadlock-retry,invariant-audit"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Transaction Isolation Auditor

Prove or refute that concurrent transactions preserve named storage invariants, with concrete interleavings and enforceable constraints.

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_transaction_isolation.py`, `references/transaction-isolation-rubric.md`, `fixtures/isolation-audit-good.md`, `fixtures/isolation-audit-bad.md`). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs

- Named invariant and the reads and writes expected in each transaction
- Isolation levels, conflict handling, lock or constraint definitions and retry wrapper
- Concurrent workload pattern and any observed anomalies or deadlock logs

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts and binding constraints.
- `run_verifier` to execute applicable available deterministic checks; record actual results or state which checks remain pending.
- `verify_state` to preserve provenance, distinguish observations from assumptions, and confirm the requested output against its constraints.
- `emit_report` to deliver the decisions, findings or proposed work with evidence and next action.

## Execution protocol

1. State the invariant in checkable terms, including which rows or predicates are read and which writes must preserve it.
2. Reconstruct each transaction statement order under the claimed isolation level and enumerate interleavings relevant to the invariant.
3. Show a concrete schedule for each suspected anomaly: lost update, non-repeatable read, phantom, write skew or dirty read, including commit order.
4. Test whether unique, check, foreign-key or predicate constraints enforce the invariant, and identify gaps where application checks alone race.
5. Analyze deadlock formation and lock ordering; specify retry scope and ensure retries do not duplicate non-transactional effects or reuse stale reads.
6. Recommend the smallest fix: constraint, row or predicate lock, atomic update, serializable retry or conflict handling, with tradeoffs.
7. Define verification: concurrent test schedule, invariant assertion and expected lock or conflict outcomes; mark untested claims as unverified.

## Worked Example

On-call invariant `at least one on-call engineer per shift` under `isolation_level: SERIALIZABLE` with `lock_strategy: predicate lock on shift_id plus unique constraint (shift_id, on_call)`, an anomaly matrix covering lost_update, dirty_read, non_repeatable_read, phantom, and write_skew, `retry_strategy: bounded 3 attempts with exponential backoff and fresh read on SQLSTATE 40001`, `idempotency_guard: unique constraint on (shift_id, effective_at), dedup by request_id`, `side_effects_inside_retry: none (outbox after commit)`, and a T1/T2 schedule with commit order. Every required gate is satisfied, so the audit records PASS.

Fixture check: `python scripts/audit_transaction_isolation.py fixtures/isolation-audit-good.md --format text --dry-run` emits `RESULT: PASS` (exit 0). `python scripts/audit_transaction_isolation.py fixtures/isolation-audit-bad.md --format json` emits `RESULT: FAIL` (exit 1) with `unresolved-placeholder`, `missing-invariant`, `missing-anomaly-matrix`, `missing-lock-strategy`, `false-prevention-claim`, `missing-retry-strategy`, `missing-idempotency-guard`, and `missing-interleaving-schedule` blockers.

## Verification Before Finishing

- Run `python scripts/audit_transaction_isolation.py <isolation-audit.md> --format text --dry-run` on the audit artifact and confirm exit code 0 (isolation level, invariant with read/write sets, anomaly matrix, lock or constraint strategy, bounded retry with fresh read, idempotency guard, and concrete interleaving all present; no placeholders).
- Re-run with `--format json` for machine-readable anomaly and guard findings.
- Confirm every path cited here exists on disk: `scripts/audit_transaction_isolation.py`, `references/transaction-isolation-rubric.md`, `fixtures/isolation-audit-good.md`, `fixtures/isolation-audit-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP and escalation

- Stop once the invariant and one reproducing or ruling-out interleaving are established, with an enforceable constraint or lock recommendation.
- If schema or DDL is unavailable, provide a provisional fix and name the missing evidence needed for confirmation.

## Output contract

- Invariant statement and transaction read and write mapping
- Concrete interleaving sequence with the anomaly or proof that it cannot occur
- Recommended constraints, locks or isolation and deadlock-retry rules with tradeoffs
- Verification plan and unverified assumptions

## Degraded-mode fallback

- Without the actual DDL, describe required constraints and locking semantics abstractly and label them provisional.
- If only logs are available, reconstruct the likely interleaving and request a minimal concurrent reproduction.
- If an artifact, test or measurement is unavailable, state that evidence is pending; do not claim a live or empirical result.
- After lost session context, re-read the supplied source and current decisions before continuing when a workflow is stateful.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
