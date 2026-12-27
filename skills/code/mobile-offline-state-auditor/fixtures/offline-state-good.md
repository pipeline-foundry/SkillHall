# Offline State Audit - Draft Note Editor

Target: existing note editor flow in the mobile app. Read-only review of the delivered feature code plus the state-flow specification. No new architecture is proposed; the audit stays inside this flow.

## Findings (prioritized)

[P1] Draft is not persisted before lifecycle pause. Evidence: `EditorViewModel.onSaveTick` writes to the local store, but `onPause` can cancel the write before the pending marker is set. Interruption window: background transition during an active save. Verdict: last edit can be lost, and relaunch renders the older cache row as saved.

[P1] The sync queue has no idempotency key. Evidence: `QueueItem` has no client request key, and the replay path resends on timeout. Duplicate writes are possible after a 30s timeout that the server actually committed.

[P2] TTL is enforced only at fetch. Evidence: `Repository.refresh` drops expired rows, but `ListScreen` renders the cache without reading `fetched-at`. An expired entry is shown as current instead of an offline copy with its age.

[P3] The pending row has no visible timestamp, so users cannot tell how old a queued edit is.

## Interruption and Retry Verification Matrix

| Window | Pending marker survives | Duplicate risk | Verdict |
| --- | --- | --- | --- |
| Background transition mid-save | no | medium | P1, write draft before pause |
| Process death after enqueue | yes | high | P1, needs idempotency key |
| Rotation / configuration change | yes | medium | P2, upload restarts |
| Network drop during POST | yes | high | P1, bounded backoff plus dedupe |

Retry policy: bounded exponential backoff with jitter, attempt cap of 5, queue persisted before send, item marked sent only after server acknowledgement. Evidence gap: the jitter constant is not readable from the shipped build.

## Conflict Resolution

Server changes win only after the user is shown the local edit. Merge rule: field-level merge per attribute, with a conflict banner when the same field changed on both sides. No silent overwrite path is permitted; last-write-wins is rejected for text fields.

## Recovery UX States

| State | Trigger | Message | Exit action |
| --- | --- | --- | --- |
| Saved offline | local write committed | "Saved offline" | none needed |
| Pending sync | item enqueued | "Pending sync" | retry now |
| Paused | network policy blocks send | "Waiting for Wi-Fi" | retry now, discard |
| Rejected | server refused the write | "Could not save" | copy text, discard |

## Scope Constraints

- No redesign and no backend change are authorized by this request.
- Findings stay inside the existing flow; remediation ownership is listed per finding.

## Evidence Gaps

- Jitter constant is not observable from the shipped build; confirm from the config source.
- Field-level merge rules are described in the specification but not covered by a test yet.