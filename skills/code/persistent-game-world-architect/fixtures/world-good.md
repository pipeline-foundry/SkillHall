# ADR: persistent world authority, transfer, and recovery

Context: original persistent online world with contiguous regions, shared trade zones, and player inventories that must not duplicate across a mid-transfer reconnect.

Assumptions: concurrency per zone, latency budgets, and consistency windows are supplied separately; where absent they are recorded as unknowns with an owner. No performance guarantee is made until measurements exist.

Invariants: item conservation holds at commit for every trade and container move; each operation identity yields exactly one committed or aborted result; currency sums are preserved.

Ownership: every mutation-bearing entity has one authority and one ownership epoch assigned by partition key. Contention points are the shared market book and shared zone population, each with a named arbitration rule.

Partition: regions for player locality, shards for ownership isolation, instances for bounded encounters. Chosen: region authority per shard with locality preserved inside a region; cross-shard transfer cost was the deciding constraint.

Transfer: the source drains and rejects new mutations, the ownership epoch is bumped, the target validates the fence token, then prepare/commit or abort is recorded before replay. Duplicate handoffs resume the same epoch or are rejected. Abort restores the prior epoch and rolls back the drained queue.

Persistence: bounded checkpoint cadence plus an idempotent transaction log; the snapshot holds compacted state, the log holds recent operations, retention and replay limits are stated, compaction policy is named, and a maximum acceptable loss window is given per commit point.

Reconnect: a resume token plus operation identity resolves any in-flight transfer to one committed or aborted outcome; ordering and duplicate delivery are named per interaction class.

State isolation: world, account, entity, and cache ownership boundaries, with no cross-shard leakage through shared caches; every cache has a single owning shard.

Overload: admission control at the gateway, bounded transfer queues per shard, backpressure signal to the client, fairness between regions, and an ordered degradation ladder.

Recovery: failure detection by lease expiry, a single new owner elected per epoch, fence bump invalidates the stale owner, orphan cleanup, and split-brain prevention by refusing writes without a valid lease.

Monitoring: authority and epoch changes, transfer outcomes, latency percentiles, queue depth, persistence lag, duplicate suppression counts, and abuse signals.

Abuse and security: authenticated and authorized transfers, rate limits per account, audit trail for operator actions, and minimum operator powers.

Residual risks and open questions: cross-region data transfer duties need legal review; validation experiments are failure injection at each commit point.