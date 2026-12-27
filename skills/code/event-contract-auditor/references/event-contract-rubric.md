# Event Contract Rubric

## Table of Contents

- [1. Versioning and Compatibility](#1-versioning-and-compatibility)
- [2. Schema Shape and Field Rules](#2-schema-shape-and-field-rules)
- [3. Ordering and Partitioning](#3-ordering-and-partitioning)
- [4. Timestamp Semantics](#4-timestamp-semantics)
- [5. Delivery, Idempotency and Replay](#5-delivery-idempotency-and-replay)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Versioning and Compatibility

- Every audited event names its type and schema version (v1, v2, or an explicit schema version identifier); an unversioned event is not a contract.
- The compatibility policy is stated by name (backward, forward, full, or none) and each proposed change is classified against it: additive optional field, widened type, renamed field, removed field, required addition, or semantic change.
- Required-field additions and renames are breaking for old consumers and for new consumers reading retained old events; an in-place mutation of a released version is a blocker.
- Concrete failure modes: "adding currency is just a field" with no version decision; a rename shipped inside v1; compatibility claimed as backward compatible while a required field was added.
- Anti-pattern: declaring a change safe because the producer and one consumer were tested, with the retained-event direction unexamined.

## 2. Schema Shape and Field Rules

- Required versus optional is explicit per field, with nullability, defaults, and enum evolution rules; a new enum value is breaking for strict decoders that reject unknown members.
- Field removal requires a deprecation window, a stated end date, and consumers migrated off the field first.
- Structurally hazardous fields (money as float, timestamp as a bare string with no timezone) are recorded even when the wire type is unchanged.
- Concrete failure mode: undocumented defaults differing between producer and consumer, so the same event yields different state per service.

## 3. Ordering and Partitioning

- The ordering key and partition key are named, and the entity that must remain ordered is stated (per customer, per account, per order).
- Changing the partition key is a blocker unless the new key preserves the required ordering or the change ships as a new stream or version with consumer migration.
- Out-of-order arrival and redelivery handling is described: buffering, sequence comparison, or last-writer rules with an explicit version check.
- Anti-pattern: trading per-entity ordering for load spreading without consumer changes.

## 4. Timestamp Semantics

- Event time (producer clock, authored timestamp) and ingest time (broker append) are distinguished, and each consumer states which one it uses and for what (ordering, windows, dedupe, late events).
- Clock assumptions are explicit: skew tolerance, monotonic sequence or producer version, and a ban on discarding updates on event time alone.
- Concrete failure mode: consumers dropping newer state because a five-minute skew made the event timestamp look older.
- Anti-pattern: using ingest time as business time in downstream reports without saying so.

## 5. Delivery, Idempotency and Replay

- The delivery guarantee is stated (at-least-once, at-most-once, exactly-once) and consistent with the dedupe design.
- Consumers carry an idempotency basis: a stable event identifier plus handler version in a durable ledger, or transactional effects written with the ledger row.
- Replay semantics are explicit: retention horizon, offset reset behaviour, version-aware replay of older events, bounded batches, and duplicate suppression verified after replay.
- Migration sequencing is explicit: dual-publish or dual-read window, contract tests with old and new fixtures, cut-over criteria, and deprecation timing.
- Concrete failure mode: an offset reset replaying thirty days of non-idempotent effects with no ledger.

## 6. Severity Classes

| Class | Criteria | Gate behaviour |
| :--- | :--- | :--- |
| BLOCKER | Missing version identification, compatibility classification, producer/consumer inventory, ordering key, timestamp semantics, delivery guarantee, replay semantics, idempotency basis, or migration sequencing; unresolved TBD/TODO/FIXME; BOM or non-UTF-8 deliverable | Fail closed: no rollout sign-off |
| WARN | No contract-test fixtures, no deprecation criteria or end date, no statement about schema registry coverage | Close before cut-over |
| INFO | Named open questions with owners, monitoring notes, ownership of retained topics | Track to closure |

## 7. Edge Cases

- No schema registry available: the compatibility rule must still be written down and enforced by contract tests; treat this as advisory, not silent.
- Consumer inventory unavailable: assume mixed old and new readers, require optional fields, and list each pair as provisional.
- Replay tooling unavailable: specify a bounded manual or dual-read replay with dedupe keys and flag the operational risk.
- A version bump that only widens a type: still record both directions (new producer to old consumer, old retention to new consumer).
- A partition key that is unchanged but whose cardinality changes drastically: recheck ordering and hot-partition risk before cut-over.
- Lost session context: re-read the deliverable and current decisions before continuing.