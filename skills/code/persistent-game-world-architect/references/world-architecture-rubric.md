# Persistent World Architecture Rubric

## Contents

- [1. Authority and Ownership Rules](#1-authority-and-ownership-rules)
- [2. Partition and Transfer Rules](#2-partition-and-transfer-rules)
- [3. Persistence and Reconnect Rules](#3-persistence-and-reconnect-rules)
- [4. Overload, Recovery, and Boundary Rules](#4-overload-recovery-and-boundary-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Anti-Patterns](#6-anti-patterns)
- [7. Edge Cases](#7-edge-cases)

## 1. Authority and Ownership Rules

- Every mutation-bearing entity names exactly one authority at a time, plus the epoch that makes that authority exclusive.
- Authority is assigned by a stated rule (partition key, region, shard, instance), never by informal convention such as whoever received the request first.
- Invariants are stated numerically where possible: item conservation across trade, currency sum preservation, no duplicate reward grant, monotonic progress.
- Contention points are named explicitly (shared zone population, market order book, guild bank) with the arbitration rule for each.
- BLOCKER: no authority or ownership map.
- BLOCKER: no invariants or conservation statement.

## 2. Partition and Transfer Rules

- Region, shard, and instance choices are compared on locality, failure isolation, consistency cost, and operational cost; the selected option states which constraint drove it.
- Cross-shard or cross-region transfer specifies: source drain, fence or ownership epoch bump, target validation, prepare/commit or abort, duplicate suppression, and rollback on abort.
- The window in which two authorities could both believe they own an entity is closed by an explicit fence token checked at commit, not by timeouts alone.
- Transfer retries are safe: a replayed handoff either resumes the same epoch or is rejected, never silently duplicated.
- BLOCKER: no fencing mechanism for transfers.

## 3. Persistence and Reconnect Rules

- Persistence is bounded: checkpoint or snapshot cadence, what lives in the log versus the snapshot, retention, replay limits, and compaction policy.
- Crash consistency expectations are stated: what a reader may observe after a crash at each commit point, and the maximum acceptable loss window.
- Reconnection uses a resume token plus an operation identity so in-flight transactions resolve deterministically to committed or aborted.
- Ordering and duplicate delivery handling are named per interaction class where replay could reorder.
- BLOCKER: no bounded persistence or commit model.
- BLOCKER: no reconnection or idempotent replay rules.

## 4. Overload, Recovery, and Boundary Rules

- Overload behaviour: admission control, bounded queues, backpressure signal, fairness between regions, and explicit degradation steps in order.
- Recovery: failure detection, single new owner election per epoch, orphan cleanup, quorum or lease rule that prevents split-brain, restore and rebuild runbook.
- State isolation: world, account, entity, and cache ownership boundaries; a stated rule preventing cross-shard or cross-tenant leakage through shared caches.
- Abuse and security: authenticated and authorized transfers, rate limits, audit trail for operator actions, and the minimum operator powers needed.
- Monitoring: authority and epoch changes, transfer outcomes, latency percentiles, queue depth, persistence lag, duplicate suppression counts, abuse signals.
- BLOCKER: any of isolation, backpressure, recovery, monitoring, or abuse boundaries missing.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing ownership map, transfer fencing, bounded persistence, reconnect idempotency, isolation, overload, recovery, monitoring, abuse boundaries, or invariants; unresolved TBD/TODO/FIXME; UTF-8 BOM | Fail closed: no ADR approval |
| WARN | Numeric scale or latency claims without evidence or assumption tag; assumptions listed without an owner or validation experiment | Resolve before approval |
| INFO | Alternative topologies considered but not detailed; open questions tracked with owners | Track to closure |

## 6. Anti-Patterns

- Claiming a peak concurrent player or latency figure with no measurement, then designing capacity around it.
- Using a timeout as the only protection against double ownership instead of a fence or epoch check.
- Storing authoritative state in a shared cache that multiple shards write to.
- Deferring persistence, reconnect, or recovery design to an unnamed later phase.
- Treating instance boundaries as isolation guarantees while sharing a writable datastore underneath.

## 7. Edge Cases

- Contiguous regions with no natural seam: pick a rule for the seam and state the transfer cost per crossing.
- A trade that spans two shard authorities: converge on one owner at commit; never write both sides independently.
- Reconnect during an in-flight transfer: resume token resolves against the recorded epoch, not against client-reported position.
- Controller or coordinator loss during election: lease expiry plus fence bump; refuse writes from the stale owner.
- Shared economy or auction across shards: a single authority owns the book, or a stated reconciliation rule bounds divergence.
- Unknown concurrency or latency targets: deliver conditional alternatives and mark them unverified rather than inventing numbers.
