# Transaction Isolation Audit - On-Call Roster

invariant: at least one on-call engineer per shift
read_set: shift_assignments where shift_id = 7
write_set: shift_assignments (update on_call flag)
isolation_level: SERIALIZABLE
lock_strategy: predicate lock on shift_id plus unique constraint (shift_id, on_call)
retry_strategy: bounded 3 attempts with exponential backoff and fresh read on SQLSTATE 40001
idempotency_guard: unique constraint on (shift_id, effective_at), dedup by request_id
side_effects_inside_retry: none (outbox after commit)
interleaving_schedule: T1 read on-call count (1); T2 read on-call count (1); T1 update; T2 update blocked; T1 commit; T2 retry sees count 1 and blocks
verification_plan: concurrent test with two sessions, assert on-call count >= 1, expect 40001 on T2

Anomaly matrix:
| anomaly | verdict | evidence |
| :--- | :--- | :--- |
| lost_update | prevented | serializable conflict detection |
| dirty_read | prevented | no uncommitted reads |
| non_repeatable_read | prevented | serializable snapshot |
| phantom | prevented | predicate locking on shift_id |
| write_skew | prevented | serializable predicate lock |
