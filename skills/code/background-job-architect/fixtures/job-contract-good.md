# Invoice Email Delivery Contract

## Enqueue path

The API handler enqueues an `invoice.email` job after the invoice transaction commits. The producer writes a deduplication key `invoice:{invoice_id}:{revision}` into the outbox row, so retried HTTP requests publish the same job once.

## Lease and visibility timeout

A worker leases one job with a 120-second visibility timeout and renews the lease with a heartbeat every 30 seconds while sending. If the worker dies, the lease expires and the message becomes visible again for another consumer.

## Retry policy

Failures raise an exception, the message is negatively acknowledged, and it returns to the queue. Retries use exponential backoff starting at 5 seconds with full jitter, capped at 10 minutes. Maximum attempts is 5; after the fifth failure the job is routed to the dead-letter queue.

## Poison messages

A message whose payload fails schema validation is parked immediately in the dead-letter queue with the validation error attached, so it cannot block the partition for other invoices.

## Replay and re-drive

Operators replay dead-lettered jobs through a re-drive tool that re-enqueues the original payload with the same idempotency key; the email sender deduplicates on `invoice_id` and `revision`, so a replayed job does not send twice.

## Observability

Metrics: queue depth, oldest-message age, attempts histogram, dead-letter count. An alert fires when dead-letter count increases by more than 5 in 10 minutes or oldest-message age exceeds 15 minutes. The dashboard shows worker lag per queue.
