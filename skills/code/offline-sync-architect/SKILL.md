---
name: offline-sync-architect
description: Design an offline-first synchronization model for editable data, including resumable local operations, stable operation identity, conflict semantics, version and tombstone policy, retry, and user-visible progress and recovery. Use when clients can edit while disconnected and must reconcile with a server without duplicates or lost updates. Do not use for generic PWA asset precaching, service-worker cache strategy, or browser storage performance tuning.
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Offline Sync Architect

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_offline_sync.py` deterministic verifier, `references/offline-sync-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Design resumable, idempotent offline edit synchronization with explicit conflict and recovery semantics.

## Use When / Do Not Use For

Use when:

- A client can edit records while disconnected and must reconcile with a server without duplicates, lost updates, or resurrected deletes.
- You need to specify operation identity, base-version checks, conflict policy, tombstone retention, and a resumable sync state machine.
- A sync bug must be diagnosed against a written contract (duplicate rows after timeout, stale overwrite, batch replay after crash).
- Sync progress, conflict handling, and dead-letter recovery must be made user-visible and testable.

Do not use for:

- Generic PWA asset precaching, service-worker cache strategy, or CDN cache tuning.
- Browser storage performance tuning (IndexedDB read latency, local index sizing).
- Database transaction-isolation review or generic race-condition audits outside offline reconciliation.
- Legal or regulated data-handling review; route that to the owning review process.

## Inputs Expected

- Editable entities, their invariants, relationships, and delete semantics.
- Identity, base-version, and server change-tracking model, plus what the server currently exposes.
- Offline edit, conflict-resolution, retry, crash-recovery, and progress requirements.
- Any measured throughput or battery data actually supplied; absence is recorded, never filled in.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_offline_sync.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance, distinguish observations from assumptions, and confirm the requested output against its constraints.
- `emit_report` to deliver the decisions, findings, or proposed work with evidence and next action.

## Execution Protocol

1. Define local entity identity with client-generated stable IDs, the server base version carried by each edit, and which operations are allowed or deferred offline.
2. Create an immutable operation envelope containing operation ID or idempotency key, entity ID, base version, dependencies or order, and payload; persist it before upload and reuse the key on every retry.
3. Choose a conflict policy per entity or field: field-level merge, server priority, client priority with an audit trail, or explicit manual resolution; define deterministic tie-breakers and never silently overwrite concurrent deletes or incompatible state transitions.
4. Specify version and tombstone rules: monotonic server versions or an ordered change cursor, delete tombstones with a stated retention window and compaction rule, and explicit rejection or translation of stale-base edits.
5. Design the resumable sync state machine with queued, in-flight, acked, conflicted, and dead-letter states; persist per-operation acknowledgements and cursors atomically with the batch receipt, and make retries bounded and idempotent with backoff and jitter.
6. Define progress, recovery, and verification: item-level status, retry and conflict UI, restart reconciliation against the server cursor, duplicate-delivery tests, and no unmeasured battery or performance claims.
7. Record open decisions with owners and the evidence still pending; state plainly which parts are assumptions.

## Failure Modes / Anti-Patterns

- Uploading a whole record keyed on attempt number: retries create duplicates because there is no operation ID or idempotency key.
- Ordering writes by client or server timestamps (`updated_at`) only: concurrent edits are silently overwritten and retries cannot be deduplicated.
- Applying a stale-base operation unconditionally: a queued edit clears a delete flag and resurrects the record.
- One cursor stored only after the entire batch acknowledges: every restart replays the whole batch and progress is batch-shaped.
- Auto-merging incompatible state transitions (completed versus cancelled): one user's decision disappears with no trace.
- Tombstones with no retention window or compaction rule: retention and storage growth are undefined, and short windows let long-offline clients resurrect deletes.
- Infinite retry with no dead-letter state: one poisoned operation stalls the queue forever.
- Leaving `TBD`/`TODO` placeholders, or deferring conflict handling to "newest write wins" in a design presented as complete.

## Worked Example

Raw brief: "Technicians edit job notes offline. We push the whole note on reconnect, retry on timeout, and the server has updated_at. Two devices can edit the same note."

Design excerpt: each edit persists an operation with an operation ID used as the idempotency key, entity ID, and the base server version; the server deduplicates the key and rejects stale base versions. Notes use field-level merge, while completed versus cancelled is surfaced as a conflict for manual resolution. Deletes write a tombstone with a 30-day retention window and a compaction rule. The state machine is queued, in-flight, acked, conflicted, dead-letter, with per-operation acknowledgements persisted atomically so a restart resumes at the first unacked item, and bounded retries with backoff. Progress is reported per operation with a conflict resolution path and restart reconciliation.

Fixture check: given `fixtures/sync-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/sync-bad.md` (whole-note upload, updated_at ordering, newest-write-wins with `TBD`, delete flag cleared on upload, spinner-only status) it emits `RESULT: FAIL` with the `missing-operation-identity`, `missing-base-version`, `missing-conflict-policy`, `missing-tombstone-policy`, `missing-tombstone-retention`, `missing-sync-state-machine`, `missing-progress-recovery`, and `placeholder` blockers, exit code 1.

## Output Contract

- Sync state machine and operation envelope with identity, idempotency, base version, and ordering fields.
- Conflict policy table by entity or field, including delete-versus-edit and incompatible state transitions.
- Tombstone, version, and cursor policy with an explicit retention window and compaction rule.
- Resume, retry, backoff, dead-letter, progress, and recovery requirements.
- Open decisions with owners and evidence still pending, stated as open rather than asserted.

## Verification Before Finishing

- Run `python scripts/audit_offline_sync.py <design.md> --format text --dry-run` on the draft and confirm exit code 0 with `RESULT: PASS` (operation identity, base version, conflict policy, tombstone policy and retention, sync state machine, progress and recovery all present, no unresolved placeholders, no byte-order mark).
- Re-run with `--format json` for the machine-readable finding list when reporting to a tool or pipeline.
- Smoke-test the verifier against both fixtures: `fixtures/sync-good.md` must exit 0 and `fixtures/sync-bad.md` must exit 1.
- Confirm every path cited here exists on disk: `scripts/audit_offline_sync.py`, `references/offline-sync-rubric.md`, `fixtures/sync-good.md`, `fixtures/sync-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate

- Stop and escalate when the business rule for a state transition is missing and the deliverable would have to guess it; present the candidate policies as open decisions instead of choosing silently.
- Stop and defer when the request is PWA asset caching, CDN or cache performance tuning, or legal and regulated data-handling review; name the correct owner.
- Escalate when the server contract cannot support deduplication at all (for example, no idempotency key and no version check) and the design cannot be made safe without a server change.
- Do not require server internals that were not supplied; define the contract the server must satisfy instead.

## Degraded-Mode Fallback

- For a prototype, propose a minimal persisted operation log with idempotent uploads, explicit conflict responses, and tombstones with a stated retention window; note the upgrade path to field-level merge or manual resolution.
- If the server API is unknown, specify the required request and response contract for operation deduplication, base-version checks, conflict payloads, and change cursors.
- If the tombstone retention horizon is unknown, state the maximum offline period assumption that the window depends on and flag it as an open decision.
- If an artifact, test, or measurement is unavailable, state that evidence is pending; do not claim a live or empirical result.
- After lost session context, re-read the supplied source, the existing operation envelope, and current conflict decisions before continuing.

## Reference

- `references/offline-sync-rubric.md` - blocker checks, severity classes (BLOCKER/WARN/INFO), and edge cases the verifier enforces.
- [MDN: Progressive web app caching](https://developer.mozilla.org/en-US/docs/Web/Progressive_web_apps/Guides/Caching) - browser resource caching and offline availability as a distinct concern from domain synchronization.
