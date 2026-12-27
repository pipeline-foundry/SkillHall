# Concurrency Contract Rubric

## Table of Contents

- [1. Naming the Shared State](#1-naming-the-shared-state)
- [2. Ordering, Locks, and Atomicity](#2-ordering-locks-and-atomicity)
- [3. Cancellation, Cleanup, and Evidence](#3-cancellation-cleanup-and-evidence)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Naming the Shared State

- The audit names the shared mutable resource precisely: the map, the counter, the connection, the cache entry, the file handle. "There might be a race somewhere" is not an audit.
- The invariant that must hold across every interleaving is written down explicitly and is checkable after each step.
- The set of concurrent actors is enumerated (handler, worker, timer, retry loop, background compaction), including the ones nobody thinks of as concurrent.

## 2. Ordering, Locks, and Atomicity

- Every shared write has a stated mechanism: mutex, single-writer actor, channel ownership, semaphore, or an atomic primitive. "Locking is unnecessary because it is fast" is a defect, not an optimization.
- A check-then-act sequence (read the balance, then debit it) requires an atomic compare-and-set, an upsert, or a transaction. Without one, two actors both pass the check.
- With two or more locks, the acquisition order is documented as a hierarchy and enforced by a static or runtime check. Unordered acquisition is a deadlock waiting for the right traffic pattern.
- Awaiting or blocking while holding a lock serializes the whole system and invites deadlock; the lock is released before the await.
- Concurrency is bounded: a worker pool or semaphore, not one thread or task per request.

## 3. Cancellation, Cleanup, and Evidence

- Cancellation and deadlines are specified: where the token is checked, and what happens to partially applied work.
- Cleanup runs in a `finally`/defer/scope guard so locks are released and handles closed on every exit path, including panic or abort.
- Task lifetime is owned: every spawned task is joined or explicitly detached and tracked, so no orphan survives a shutdown.
- Evidence is required: a deterministic schedule trace, a model check, a race detector run, or a stress test that asserts the invariant. "No deadlock observed in testing" is not evidence of absence.

## 4. Severity Classes

| Class | Value |
| :--- | :--- |
| BLOCKER | Shared mutable state with no mechanism; unprotected check-then-act; two locks with no order; no interleaving evidence; unbounded concurrency | Do not ship; the defect is reachable under load |
| WARN | Await while holding a lock; cancellation checked only at the boundary; cleanup missing on one exit path; single lock but no stress coverage | Resolve before traffic increase |
| INFO | Invariant stated informally; actor inventory incomplete; instrumentation thresholds unset | Track to closure |

## 5. Anti-Patterns

- "Locking is unnecessary here because the operation is fast."
- Check-then-act on shared state with no compare-and-set.
- Two locks acquired in whatever order the call path happens to take.
- `await` inside a critical section, so the lock outlives the logical operation.
- One thread or goroutine per request with no pool or cap.
- Assuming a single thread because the code looks synchronous.
- Placeholders (`TBD`, `TODO`, `FIXME`) standing in for an interleaving analysis.

## 6. Edge Cases

- Reentrancy: a lock held while calling back into a function that re-acquires it.
- Cancellation mid-commit: the side effect must be all-or-nothing or explicitly compensable.
- Shutdown ordering: draining a queue while the consumer pool is being disposed.
- Distributed concurrency: the same invariant across two processes needs idempotency, not just a mutex.
- Lazy initialization: double-checked locking must be proven safe, not assumed.
