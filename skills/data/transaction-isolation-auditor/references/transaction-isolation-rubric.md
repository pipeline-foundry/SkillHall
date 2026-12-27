# Transaction Isolation Rubric

## Table of Contents

- [1. Invariant and Read/Write Mapping](#1-invariant-and-readwrite-mapping)
- [2. Isolation Level and Anomaly Matrix](#2-isolation-level-and-anomaly-matrix)
- [3. Locks, Constraints, Retry, and Idempotency](#3-locks-constraints-retry-and-idempotency)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Invariant and Read/Write Mapping

- State the storage invariant in checkable terms (for example "on-call count >= 1 per shift") and name the exact rows or predicates read and written by each transaction.
- Provide at least one concrete interleaving with ordered T1/T2 steps and commit order that either reproduces the anomaly or proves it cannot occur under the declared isolation level.
- Untested claims about production behavior remain explicitly unverified; distinguish log observations from assumed schedules.

## 2. Isolation Level and Anomaly Matrix

- Declare a concrete isolation level: READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SNAPSHOT, or SERIALIZABLE.
- Populate an anomaly matrix covering lost_update, dirty_read, non_repeatable_read, phantom, and write_skew with an explicit verdict (prevented, possible, or allowed) plus the mechanism supporting each verdict.
- Claiming `write_skew: prevented` under READ COMMITTED, REPEATABLE READ, or SNAPSHOT without a predicate lock, serializable escalation, or enforcing constraint is a false-prevention blocker: MVCC snapshots alone do not stop write skew.

## 3. Locks, Constraints, Retry, and Idempotency

- Specify a lock or constraint strategy: unique, check, or foreign-key constraint, atomic conditional update, row lock (`SELECT ... FOR UPDATE`), or predicate/serializable conflict detection, with lock ordering to avoid deadlocks.
- Specify a bounded retry strategy: maximum attempts, backoff, conflict SQLSTATE or deadlock detection, and a fresh read inside each retry so stale reads are never reused.
- Guard idempotency with a unique constraint, request/dedup key, or transaction ID inside the same transaction; non-transactional side effects (email, payment, webhook) must move to an outbox after commit, never execute inline before a retryable commit.
- Verify with a concurrent test schedule, invariant assertion, and expected lock or conflict outcomes.

## 4. Anti-Patterns

- Relying on application-level `SELECT` then `UPDATE` checks without a constraint or lock when concurrent writers exist.
- Retrying an entire transaction that already emitted external side effects, duplicating payments or notifications.
- Retrying with the pre-conflict snapshot instead of re-reading committed state.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in an audit presented for implementation.
- Shipping UTF-8 BOM-prefixed audit artifacts that break downstream parsers.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM; unresolved placeholder; missing or invalid isolation level; missing invariant or read/write mapping; incomplete anomaly matrix; false write-skew prevention claim; missing lock or constraint strategy; missing bounded retry with fresh read; missing idempotency guard or unsafe inline side effects; missing concrete interleaving schedule | Fail closed: `audit_transaction_isolation.py` exits 1; halt deployment of the transaction |
| WARN | Missing verification plan or concurrent test assertion; deadlock lock order stated but untested | Report and close before release |
| INFO | Tradeoff notes, optional throughput measurements | Track without blocking |

## 6. Edge Cases

- Actual DDL unavailable: describe required constraints and locking semantics as provisional and name the missing DDL evidence; do not claim verified enforcement.
- Log-only evidence: reconstruct the likely interleaving and request a minimal concurrent reproduction before declaring the anomaly eliminated.
- Foreign-key or unique constraint already present: verify it covers the exact invariant predicate, not a superficially similar key.
- Phantom prevention: `SELECT ... FOR UPDATE` locks existing rows only; predicate locks, serializable isolation, or a materialized conflict table are required for phantom/write-skew prevention.
- Long-running read-only analytics: do not force serializable retries onto reporting queries; isolate them on a replica or snapshot with explicit staleness disclosure.
