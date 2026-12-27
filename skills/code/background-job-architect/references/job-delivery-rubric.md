# Background Job Delivery Rubric

## Table of Contents

- [1. Enqueue and Identity](#1-enqueue-and-identity)
- [2. Lease, Failure, and Retry](#2-lease-failure-and-retry)
- [3. Poison, Replay, and Observability](#3-poison-replay-and-observability)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Enqueue and Identity

- Every job type names its producer: which transaction or event enqueues it, and whether the enqueue is inside or outside the business transaction. A job enqueued before the commit can be published for data that later rolls back.
- Every job carries a stable idempotency or deduplication key (business identity plus revision), not a random UUID minted per attempt. Random ids make every retry a new work item.
- At-least-once delivery is the default assumption; exactly-once is a property to be designed in the consumer, never assumed from the broker.

## 2. Lease, Failure, and Retry

- The contract states a lease or visibility timeout and the heartbeat that renews it. A worker that performs a 10-minute task under a 30-second visibility timeout will be duplicated by design.
- Acknowledging or deleting the message before the work completes converts a crash into lost work; the ack belongs after the side effect is durable.
- Retry policy is bounded: maximum attempts, exponential backoff, and jitter. Fixed-delay retries without jitter retry every failed worker at the same instant and re-create the outage that caused the failure.
- The maximum attempt count is a real number with a rationale (5 attempts is common; 200 is a configuration mistake), and the terminal action is named: dead-letter, park, or drop with an alert.

## 3. Poison, Replay, and Observability

- A poison message (payload that always fails, for example a schema violation) is routed to a dead-letter queue immediately rather than consuming the full retry budget and blocking the partition.
- Replay is a documented operation: who can trigger it, what identity is reused, and how the consumer prevents double effects on re-drive.
- Observability covers queue depth, oldest-message age, attempts distribution, and dead-letter growth, with alert thresholds. "An engineer can look at the queue" is not observability.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No enqueue path; no idempotency key; no lease or visibility timeout; unbounded retry; no dead-letter destination | Block the job from production traffic |
| WARN | Backoff stated without jitter; retry cap implausible (over 25); replay procedure undocumented; alert thresholds missing | Resolve before enabling the queue in production |
| INFO | Dashboard link absent; metric names not listed; worker concurrency unstated | Track to closure |

## 5. Anti-Patterns

- `fire and forget` dispatch with no persistence: a process crash silently drops the job.
- `retry forever` on a payload that can never succeed, so one message blocks a partition indefinitely.
- Delete-on-read before processing, which turns a worker crash into data loss.
- Deduplication on a random per-attempt id, which defeats deduplication entirely.
- Fixed delay retry across thousands of workers, producing a synchronized retry stampede.
- Placeholders (`TBD`, `TODO`, `FIXME`) in the operator section of a live queue.

## 6. Edge Cases

- Scheduled or delayed jobs: the schedule key must include the intended fire time, or a reschedule collides with the original.
- Fan-out jobs: parent completion must not depend on children that were dead-lettered.
- Long-running jobs: lease duration must exceed the p95 task duration, or use explicit heartbeats.
- Multi-tenant queues: a poison message for one tenant must not starve others; per-tenant fairness or partition isolation is required.
- Replay after a schema change: the re-drive tool must handle old payload versions explicitly.
