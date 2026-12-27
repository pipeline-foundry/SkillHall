---
name: mobile-offline-state-auditor
description: Audit an existing mobile app's local and offline data flow for lost writes, duplicate retries, stale cache, silent conflict overwrites and dead-end recovery states, and deliver a prioritized findings packet. Use when reviewing mobile feature code, offline state-flow specifications or bug reports for persistence and interrupted-recovery defects. Do not use for greenfield offline architecture planning, backend distributed-consistency audits, or cross-platform path and schema portability reviews.
license: MIT
compatibility: "Python 3.10+; read-only Markdown audit target"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Mobile Offline State Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_offline_state.py` deterministic verifier, `references/offline-state-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Audit an already-shipped mobile offline flow and report concrete defects with evidence. This skill reviews; it does not redesign.

## Use When

- A mobile feature loses a draft, upload or mutation when the app is backgrounded, killed, rotated or drops off network.
- A retry or sync queue is suspected of duplicating writes after a timeout.
- Cached data renders as current after its TTL has passed.
- Offline edits collide with server changes and the outcome is unclear.
- A spinner or pending row has no exit, leaving the user in a dead end.

## Do Not Use For

- Choosing an offline-first architecture for a new app (no existing flow to audit).
- Backend replica consistency, log replication or distributed transaction audits.
- Cross-platform storage path, MediaStore/UIDocument portability reviews.
- Writing the fix implementation or the release postmortem.

## Inputs Expected

- The mobile feature code or its state-flow specification, with file or screen references.
- Suspected defect reports, reproduction steps or logs.
- The offline data contract if one exists: cache keys, TTLs, queue persistence, retry and conflict rules.
- Existing recovery UI copy or screenshots.

## Abstract Capability Contract

- `read_target` to inspect the delivered code, specification and binding constraints.
- `run_verifier` to execute `scripts/audit_offline_state.py` and record deterministic findings or pending checks.
- `verify_state` to keep observations separate from assumptions and to hold provenance per finding.
- `emit_report` to deliver prioritized findings, the interruption matrix and recovery UX states with evidence.

## Execution Protocol

1. Map every local write, cache key and sync-queue entry to the user action that produces it; record file and symbol references.
2. Enumerate interruption windows: background transition, process death, configuration change or rotation, network drop, force-stop. For each, state whether a pending marker survives.
3. Inspect the retry policy for bounded backoff with jitter, an attempt cap, and a queue that is persisted before send.
4. Inspect idempotency: one client key per queued item, dedupe of acknowledgements, and sent-only-after-ack ordering.
5. Evaluate cache expiry at render time, not only at fetch time; state what the user sees when data is expired and offline.
6. Review conflict rules for offline edits against server state and confirm no path silently overwrites the user's work.
7. Enumerate recovery UX states with a trigger and an exit action for each: saved offline, pending, paused, retrying, discard.
8. Assign each finding a severity (P1 blocks data integrity, P2 blocks user trust, P3 is cosmetic) and cite its evidence.
9. Run the verifier against the finished deliverable and resolve every blocker before delivery.

## Failure Modes and Anti-Patterns

- Coverage gap: an interruption window is named in the defect but has no verdict in the report.
- Unbounded retry: retries loop without attempt cap, backoff or jitter, amplifying load and duplicates.
- Memory-only queue: the pending queue lives in RAM and evaporates on process death.
- Write-after-ack inversion: the item is marked sent before the server acknowledges it.
- Fetch-time-only expiry: TTL is checked on fetch, so the render path shows stale data as fresh.
- Silent overwrite: last-write-wins applied without surfacing the discarded local edit.
- Dead-end recovery: a pending or paused state with no retry, discard or cancel action.
- Redesign creep: findings drift into proposing a new architecture the request did not authorize.
- Unresolved placeholders left in the delivered report.

## Worked Example

Raw input: "Editor auto-saves every 2s to local storage. If the app is backgrounded mid-save the completion callback may not run. The list reloads cache after relaunch. The retry queue posts without an idempotency key. TTL is 24h but the UI never checks age."

Delivered findings: `[P1]` the last edit is lost when background transition cancels the save with no pending marker, so relaunch renders an unsaved draft as saved; write the draft and mark it sync-pending before the lifecycle pause. `[P1]` the queue lacks an idempotency key, so replay duplicates the note; add a per-item client key and dedupe acknowledgements by key. `[P2]` TTL is enforced at fetch only; check `fetched-at` at render and label the entry as an offline copy with its age. Interruption matrix: background transition, process death and network drop x pending marker survived = no / yes / no. Recovery UX: saved offline (auto), pending sync (on enqueue), retry now (exit: retry), discard (exit: removes local row). Scope constraint: no new architecture; the fix stays inside this flow.

Fixture check: `fixtures/offline-state-good.md` yields `RESULT: PASS`, exit code 0. `fixtures/offline-state-bad.md` yields `RESULT: FAIL` with `missing-interruption-windows`, `missing-retry-policy`, `missing-idempotency`, `missing-render-time-expiry`, `missing-conflict-resolution`, `missing-recovery-ux`, `missing-severity-labels`, `missing-scope-constraint` and `placeholder` blockers, exit code 1.

## Output Contract

- Prioritized findings, each with a P1/P2/P3 label, a code or screen reference, evidence and a confidence note.
- Interruption and retry verification matrix: window x (pending marker survived, duplicate risk, verdict).
- Recovery UX state list: state, trigger, user-visible message, exit action.
- Explicit scope constraints that must not change, such as no redesign and no backend work.
- Evidence gaps listed separately from confirmed findings, with the exact artifact or check needed to close each one.

## Verification Before Finishing

- Run `python scripts/audit_offline_state.py <deliverable.md> --format text`; the result line must read `RESULT: PASS` with exit code 0.
- Run the same target with `--format json` and confirm `blockers` is 0 in the payload.
- Confirm the deliverable satisfies every blocker check in `references/offline-state-rubric.md`, naming each section it covers.
- Confirm no `TBD`, `TODO` or `FIXME` placeholder and no UTF-8 BOM remains in the deliverable.
- If the verifier cannot run, say so and mark the packet unverified instead of claiming a pass.

## STOP and Escalation

- Stop once every in-scope offline path has either a finding or a recorded evidence gap.
- Stop and escalate to the requester when the data contract is absent, when the code cannot be read, or when a P1 defect implies data loss that needs an owner decision before delivery.
- Stop and escalate when the request asks for a redesign, a backend audit or an implementation patch; those are out of scope, so hand back the audit and name the boundary.
- Do not expand scope silently. Do not label an unsigned or partially verified packet as verified.

## Degraded-Mode Fallback

- If code is unavailable, audit the supplied state-flow specification and mark every code-level claim unverified.
- If the TTL, retry policy or queue persistence is unspecified, state provisional assumptions explicitly and list the exact contract item to confirm.
- If a measurement, test run or log is unavailable, record the evidence as pending; never report an empirical result that was not observed.
- If the verifier is missing or fails to start, fall back to a manual checklist pass over `references/offline-state-rubric.md` and mark the packet as manually checked only.
- After a lost session context, re-read the supplied source and the recorded decisions before continuing.