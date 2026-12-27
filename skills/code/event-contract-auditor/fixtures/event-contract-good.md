# OrderCreated v2 Change Packet (Draft for Sign-Off)

Event type and version: `OrderCreated`, schema version v1 (released) and proposed v2. Producer: `order-service`. Consumers: `billing-service`, `fulfilment-service`, `analytics-etl`.

## 1. Requested change

Add required field `currency` (ISO 4217, non-null, no default) to `OrderCreated`. The field is required in v2 and absent in v1.

## 2. Compatibility classification

Stated compatibility policy: full-compatible within a major version, backward-compatible between versions. Under that policy the change is classified as **breaking** for v1: a required field addition breaks old consumers, and it also breaks new consumers that read retained v1 events where `currency` is absent. v1 is therefore not mutated in place.

## 3. Producer to consumer compatibility matrix

- `order-service` (producer) to `billing-service` (consumer): breaking on v1; safe on v2 once the consumer accepts both versions. Owner confirmed by billing on-call.
- `order-service` to `fulfilment-service`: breaking on v1; must default `currency` from the order record until migrated.
- `order-service` to `analytics-etl`: retained-event direction matters; the ETL job reads 30 days of history, so it must tolerate v1 events without `currency`.

Both directions are examined: new producer to old consumer, and old retained events to new consumer.

## 4. Ordering and partition semantics

Ordering key is `customer_id` and the topic is partitioned by `customer_id`; the ordering guarantee is per-customer, so all events for one customer stay on one partition. The partition key is unchanged by this change, and cardinality is unchanged, so per-customer ordering is preserved. Consumers compare a per-entity monotonic `sequence` number and ignore an event whose sequence is not greater than the stored one; an out-of-order arrival is buffered for 60 seconds, then reconciled by sequence.

## 5. Timestamp semantics

Event time is the producer-authored `occurred_at` (UTC, ISO 8601 with offset). Ingest time is the broker append timestamp `appended_at`. Ordering never uses event time alone. Clock assumption: producer clocks may skew up to 5 minutes, so consumers never discard state on event time; they discard only on the `sequence` check. Late-arrival windows use event time, dedupe and replay use `appended_at`.

## 6. Delivery guarantee and idempotency

Delivery guarantee is at-least-once. Every consumer carries an idempotency basis: a durable ledger keyed by `event_id` plus handler version, written in the same transaction as the side effect, so a redelivered event is suppressed rather than double-applied. `event_id` is a producer-generated UUIDv7 and is stable across retries.

## 7. Replay and retention

Retention horizon is 30 days. Offset reset replays up to that horizon, in bounded batches of 5,000 events, against the ledger, so already-applied effects are skipped. Replay is version-aware: the consumer decodes v1 and v2 and backfills an absent `currency` as `null` with an explicit "unknown" marker during v1 replay. Duplicate suppression is verified after replay by comparing ledger row counts against expected effect counts.

## 8. Migration and rollout sequencing

1. Dual-publish `OrderCreated` v1 and v2 from `order-service` for 14 days.
2. Upgrade consumers to accept both versions (dual-read), with contract tests on retained v1 fixtures and new v2 events.
3. Cut-over per consumer, with a 24-hour rollback window.
4. Deprecation of v1 begins after the last consumer reports 100% v2 traffic; stated end date is 2027-03-01.

Schema registry: no registry is available for this topic. The compatibility rule above is written down and enforced by contract tests in CI instead; this gap is recorded as an accepted risk owned by the platform team.

## 9. Verification and open items

- Contract tests cover a v1 fixture without `currency` and a v2 fixture with it; both run in CI on every schema edit.
- Consumers must tolerate an unknown enum value in `status` by mapping it to `unknown` rather than failing the decode.
- Open question: analytics-etl backfill ordering. Owner: data platform. Due 2027-01-15.
