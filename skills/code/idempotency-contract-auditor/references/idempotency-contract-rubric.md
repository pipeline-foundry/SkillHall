# Idempotency Contract Rubric

## Table of Contents

- [1. Operation Identity and Key Scope](#1-operation-identity-and-key-scope)
- [2. Fingerprint and Ordering](#2-fingerprint-and-ordering)
- [3. Duplicate States and Expiry](#3-duplicate-states-and-expiry)
- [4. Severity Classes](#4-severity-classes)
- [5. Failure Modes and Anti-Patterns](#5-failure-modes-and-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Operation Identity and Key Scope

- Every mutating request carries an explicit idempotency key supplied by the caller, or documented as derived when the caller cannot supply one.
- Key scope is named: tenant or merchant, route or operation name, and the key value. The same key under two different operations must never alias.
- A key legitimately reused across different operations is a defect unless scope isolates it; state this explicitly rather than assuming a global key namespace.
- Concrete failure mode: a single global key column with no merchant dimension, so tenant A's key collides with tenant B's.
- Key generation is documented: client-supplied, server-derived from a natural operation id, or provider-supplied. Mixed sources in one handler are a defect.

## 2. Fingerprint and Ordering

- The request fingerprint covers method, path, and a normalized body (canonical key order, declared trimming and type coercion rules), plus the scope-relevant headers.
- Fields omitted from the fingerprint must be named with a reason; inconsistently included fields across code paths are a defect.
- Ordering: the record or claim is written before any non-idempotent external side effect. A transaction must never be held open across that external call.
- The atomic claim is a unique index, unique constraint, or compare-and-set on the record; a read-then-insert gap is not a claim.
- Concrete failure mode: charge first, save the key afterwards, so a crash between the two leaves an unrecorded charge.

## 3. Duplicate States and Expiry

- Pending state: a record is visible as in-flight before the side effect so a concurrent worker can detect the claim.
- Completed state: the terminal outcome (status, body, relevant headers) is stored and replayed verbatim on duplicate retries with a matching fingerprint.
- Mismatched fingerprint under a live key returns a conflict (409-class) and never replays the stored response.
- Expiry is at least the client and provider retry horizon; pending records are pinned or extended while a call is in flight.
- Reconciliation path exists for ambiguous outcomes (timeout, unknown provider result): provider lookup by key or an operator-visible ledger, never a blind retry.
- Concrete failure mode: a 10-minute expiry against an hourly client retry schedule, producing a duplicate refund at the boundary.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No idempotency key; no key scope; no fingerprint or normalization rule; claim after the side effect; no pending or completed state; no conflict on mismatch; expiry shorter than the retry horizon; no atomic claim; no reconciliation path; no concurrency or crash case examined; unresolved placeholder | Fail closed: contract is not retry-safe, exit code 1 |
| WARN | No named verification test; residual risks or assumptions unrecorded; reconciliation described without an owner | Fix before shipping; does not gate the audit |
| INFO | Naming, storage layout, or observability suggestions without contract impact | Record and continue |

## 5. Failure Modes and Anti-Patterns

- Read-then-insert instead of a unique constraint: two workers both see no record and both call the provider.
- Holding a database transaction open across the external call, converting a duplicate into a lock timeout under load.
- Fingerprinting only the key, so a reused key with a changed amount silently replays the original response.
- Deleting records while an attempt is pending, or before late retries can arrive.
- Replaying the stored response on a fingerprint mismatch instead of returning a conflict.
- Leaving `TBD`, `TODO`, `FIXME`, or `XXX` in the contract, or deferring the ordering rule to implementation.

## 6. Edge Cases

- Crash after the external effect but before the save: the pending record is the only evidence; require reconciliation before retry.
- Crash after save but before the reply: the client retries and must receive the stored completed response.
- Two claimants with equal keys and equal fingerprints: exactly one performs the effect, the other waits or returns the in-flight response.
- Expiry boundary: a retry arriving just before and just after expiry must both be non-duplicating; test both sides.
- Provider without lookup or idempotency support: publish a provisional reconciliation ledger and flag the residual risk.
- Lost session context: re-read the supplied contract and current decisions before continuing.
