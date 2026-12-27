# Offline Sync Design Rubric

## Table of Contents

- [1. Operation Identity](#1-operation-identity)
- [2. Version and Tombstone Policy](#2-version-and-tombstone-policy)
- [3. Conflict Semantics](#3-conflict-semantics)
- [4. Resumable Sync State Machine](#4-resumable-sync-state-machine)
- [5. Progress, Recovery, Reporting](#5-progress-recovery-reporting)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Operation Identity

- Every offline edit is an immutable operation with a client-generated stable identifier or idempotency key, an entity identifier, a base server version, and a payload.
- The operation is persisted locally before any upload attempt; a retry reuses the identical key rather than minting a new one.
- Clock timestamps, queue positions, or server-assigned row ids are not operation identity; they change under retry and cannot deduplicate.
- Concrete failure mode: retry after timeout creates a second record because the client keyed the request on attempt number.

## 2. Version and Tombstone Policy

- The server exposes a monotonic entity version or an ordered change cursor; each operation carries the base version it was written against.
- Deletes produce tombstones with a stated retention window and a compaction rule, and the window is at least as long as the longest plausible offline period.
- Stale-base writes are rejected or translated explicitly; they are never applied unconditionally.
- Concrete failure mode: an edit queued before a delete clears the delete flag on reconnect and resurrects the record.

## 3. Conflict Semantics

- A conflict policy is chosen per entity or per field: field-level merge, server priority, client priority with an audit trail, or manual resolution.
- Incompatible state transitions (for example completed versus cancelled) are never resolved by silent last-writer-wins; they surface as a conflict requiring user choice.
- Tie-breakers are deterministic and documented, and delete-versus-edit is resolved by rule rather than by arrival order.
- Concrete failure mode: auto-merge is applied to a status field and one technician's cancellation silently disappears.

## 4. Resumable Sync State Machine

- Each operation has an explicit state: queued, in-flight, acked, conflicted, or dead-letter, with allowed transitions named.
- Acknowledgements and change cursors are persisted per operation and atomically with the batch receipt, so a mid-batch crash resumes at the first unacknowledged item.
- Retries are bounded, use backoff with jitter, and eventually route to dead-letter rather than looping forever.
- Concrete failure mode: a single cursor written only after the whole batch means every restart resends the entire batch.

## 5. Progress, Recovery, Reporting

- Progress is reported per operation, not only per batch, and queued, syncing, conflicted, and failed states are visible to the user.
- A conflict has a resolution path in the interface; a dead-lettered operation has an inspectable error and a retry or discard action.
- Restart reconciliation queries server state instead of assuming the batch failed, and recovery behaviour is stated rather than implied.
- Concrete failure mode: the interface shows a permanent spinner with no conflict entry point and no way to clear a poisoned operation.

## 6. Severity Classes

| Class | Criteria | Gate behaviour |
| :--- | :--- | :--- |
| BLOCKER | Missing operation identity, base version, conflict policy, tombstone or retention rule, sync state machine, or progress and recovery rules; unresolved placeholder in the deliverable | Verifier exits 1; design is not deliverable |
| WARN | State transitions unnamed, backoff or jitter unspecified, compaction rule absent, per-field conflict policy deferred | Close before implementation starts |
| INFO | Assumption notes, alternative considered, measured throughput or battery data absent | Track; never claim unmeasured results |

## 7. Edge Cases

- Long offline periods: tombstone retention shorter than the gap means a stale client can re-create deleted rows; size retention from the maximum offline window.
- Second device with an opaque clock: ordering by client timestamps is unsafe; use server versions or logical counters.
- Poisoned operation: one permanently failing item must not stall the queue behind it; dead-letter it and keep draining.
- Server schema change mid-flight: rejected operations must be reported, translated, or discarded explicitly, never dropped silently.
- Lost session context: re-read the existing operation envelope and conflict decisions before proposing changes.
