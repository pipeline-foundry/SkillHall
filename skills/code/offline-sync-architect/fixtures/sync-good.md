# Offline Sync Design - Field Notes Sync

Entity: job note, owned by one technician, editable offline on a mobile client.

## Operation Identity

Every offline edit persists an immutable operation before upload, carrying an
operation ID used as the idempotency key, the entity ID, the base server
version read by the client, and the edited field payload. A retry reuses the
identical key, so the server deduplicates duplicates instead of inserting a
second row.

## Version and Tombstone Policy

The server keeps a monotonic server version per note and an ordered change
cursor per technician. Each operation states the base version it targets. A
stale-base operation is rejected and returned as a conflict rather than
applied unconditionally. Deletes write a tombstone with a 30-day retention
window sized to the longest offline period and a compaction rule that purges
tombstones only after that window.

## Conflict Semantics

Notes use field-level merge per text field. Status transitions are not merged:
a completed versus cancelled pair is surfaced as a conflict for manual
resolution. Delete-versus-edit is resolved by rule - the tombstone wins unless
the operator explicitly restores the note - and never by arrival order.
Tie-breakers on text fields use the highest server version, then the
lexicographically smallest operation ID.

## Resumable Sync State Machine

Each operation is queued, in-flight, acked, conflicted, or dead-letter, with
named transitions between them. Acknowledgements are persisted per operation
and atomically with the batch receipt, so a mid-batch crash resumes at the
first unacked operation instead of replaying the batch. Retries are bounded to
five attempts with exponential backoff and jitter, then route to dead-letter.

## Progress and Recovery

Progress is reported per operation, and queued, syncing, conflicted, and
failed states are visible in the interface. A conflicted item opens a
resolution screen; a dead-lettered item shows its error with retry or discard.
On restart the client reconciles with the server change cursor rather than
assuming the batch failed.

## Open Decisions

- Retention window review if the maximum offline period grows past 30 days.
- Whether restore-after-delete needs a second confirmation step.
