# Offline State Audit Rubric

Deterministic rubric for auditing an existing mobile offline data flow. Each row is a BLOCKER, WARN or INFO condition. `scripts/audit_offline_state.py` enforces every BLOCKER row against the delivered report.

## Severity Legend

- BLOCKER: the packet is incomplete or unsound; it may not be delivered.
- WARN: the packet is deliverable but a claim is unproven or a risk is unnamed.
- INFO: a note that improves reviewability without changing the verdict.

## Blocker Checks

| ID | Condition | Failure mode when absent |
| --- | --- | --- |
| `missing-interruption-windows` | Report covers background transition, process death, rotation/configuration change and network drop | A lost-write window ships undiagnosed |
| `missing-retry-policy` | Report states bounded backoff, jitter and an attempt cap | Unbounded retry amplifies load and duplicates |
| `missing-idempotency` | Report requires one client key per queued item plus dedupe of acknowledgements | Timeout replay duplicates the write |
| `missing-render-time-expiry` | Expiry is decided at render using a recorded fetch timestamp, not only at fetch | Stale cache renders as current |
| `missing-conflict-resolution` | Offline edit against server state has a merge rule and no silent overwrite path | User's local edit vanishes |
| `missing-recovery-ux` | Every non-terminal state names a visible message and an exit action | Pending or paused state becomes a dead end |
| `missing-severity-labels` | Findings carry P1/P2/P3 or equivalent severity | Fix order is guesswork |
| `missing-scope-constraint` | Report states that no redesign or backend scope is authorized | Audit drifts into unauthorized work |
| `placeholder` | No `TBD`, `TODO` or `FIXME` remains | Unfinished text ships as a finding |
| `encoding` | File is UTF-8 without BOM | Tooling misreads the packet |

## Warning and Info Rows

- WARN `persisted-queue`: the queue is persistent, not RAM-only. A memory-only queue is a P1 finding in the body, not a report defect.
- WARN `ack-ordering`: the item is marked sent only after the server acknowledges it.
- WARN `evidence-provenance`: each finding cites a file, symbol or screen, or declares an evidence gap.
- WARN `assumption-labelling`: every provisional assumption is labelled as such next to the claim it supports.
- INFO `toctou-note`: a check-then-write window between validation and commit is noted even when it is accepted.

## Anti-Patterns

- Fetch-time-only TTL evaluation presented as complete staleness handling.
- "Retry until success" with no attempt cap, backoff or jitter.
- Optimistic UI that reports success before the local write is durable.
- Cache eviction on logout that also deletes unsynced user writes.
- Treating a backgrounded app as if it will resume in the same process.
- A recovery banner with no action, so the only exit is reinstalling.
- Reporting an architecture recommendation as a finding.
- Quoting metrics, crash rates or test results that were never observed.

## Edge Cases

- App killed between local write and queue enqueue: the write exists but is never synced.
- App killed between send and acknowledgement: the server wrote, the client does not know.
- Clock skew across timezones or manual clock changes breaks TTL and conflict ordering.
- Device rotation mid-upload restarts the activity and duplicates the upload.
- Server-side deletion while the device is offline conflicts with a local edit of the same row.
- Multi-device edits to one record arrive out of order at the server.
- Storage quota exhaustion fails the local write silently.
- Migration between schema versions drops pending queue rows.

## Review Prompts

- Which single code path, if interrupted at the worst line, loses the most user work?
- Can the user always tell what is synced, what is pending, and what was rejected?
- Is every retry either idempotent or provably not repeated?
- Does any merge rule discard a local edit without telling the user?
- Does the report stay inside the authorized flow?