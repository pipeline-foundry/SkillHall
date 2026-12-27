# Multiplayer Netcode Audit Rubric

## 1. Authority Model

- State the authority model per entity: which state is server-authoritative, which is client-authoritative, and which client messages mutate shared state.
- Client movement, aim, and action messages are requests. A deliverable that treats a client payload as final state is a blocker.
- Concrete failure mode: the audit names no authority model, so every downstream validation verdict is unfalsifiable.

## 2. Input Validation

- Trace every client input to server validation: finiteness (no NaN/Inf), magnitude clamp, per-tick input budget, and explicit rejection behaviour for out-of-range or burst input.
- Validation must be server-side. A client-side clamp presented as authoritative validation is a blocker.
- Concrete failure mode: raw deltas applied unclamped, letting a modified client set arbitrary speed or teleport.

## 3. Prediction and Reconciliation

- The server acknowledges the last applied input tick in each snapshot.
- The client replays unacknowledged inputs from the acknowledged snapshot instead of trusting local position.
- Error correction is bounded and smoothed over frames; a correction that teleports the local player is a recorded defect.
- Concrete failure mode: reconciliation described without the acknowledgment tick, leaving replay order undefined.

## 4. Interpolation and Extrapolation

- Interpolation buffers snapshots and renders behind the newest snapshot, with playout delay sized to observed jitter.
- Extrapolation is a short fallback with an explicit tick cap and a blend-back when a snapshot arrives.
- Unbounded or infinite extrapolation is a blocker: it fabricates state that was never authoritative.
- Concrete failure mode: extrapolation used as steady state during loss, producing sliding or teleporting remote players.

## 5. Disconnect and Rejoin

- Every session carries a monotonically increasing epoch token; input and spawn messages carry it and the server rejects older epochs.
- Spawn handling is idempotent by player and session key, so a reconnect replaces or reuses the puppet instead of duplicating it.
- Pending inputs are cleared on disconnect and stale input from a previous session is rejected.
- Concrete failure mode: duplicate puppets and ghost movement from a rejoin that reuses the previous session state.

## 6. Lag-Simulation Evidence

- The harness is deterministic and seeded, scheduled by tick rather than random sleeps.
- Coverage includes latency, jitter, packet loss, reordering, and duplication; a latency-only harness is not evidence.
- The run records injected conditions alongside input acknowledgment ticks, and the harness is gated out of production builds.
- Concrete failure mode: "tested under lag" claimed with no seeded, reproducible injector output.

## 7. Deliverable Quality

- Findings ranked by player impact, each with file or symbol evidence.
- Unverified runtime claims listed separately from verified static findings.
- No `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` text in a deliverable presented as complete.

## Severity Classes

| Class | Criteria | Gate behaviour |
| :--- | :--- | :--- |
| BLOCKER | Missing authority model, input validation, reconciliation, interpolation, epoch/idempotent rejoin, or deterministic lag evidence; unbounded extrapolation; "trust the client" reasoning; unresolved placeholders; UTF-8 BOM | Fail closed: audit not accepted |
| WARN | Missing impact ranking, missing code-location evidence, unverified claims not separated, lag coverage gaps (jitter, loss, reordering, duplication) | Acceptable only with the gap named explicitly |
| INFO | Suggested test-matrix columns, extra instrumentation ideas | Record, never block |

## Edge Cases

- Client-only source supplied: audit client assumptions and flag server validation as unverified.
- Physics or character controller owned by an engine plugin: name the plugin boundary and mark validation inside it unverified.
- Listen-server or peer-to-peer topology: authority is per-entity and can migrate, so the migration rule is required.
- Rollback or genre-specific rewind: the reconciliation budget must be bounded by tick window, not wall clock.
- Lost session context: re-read the supplied source and current decisions before continuing any stateful pass.
