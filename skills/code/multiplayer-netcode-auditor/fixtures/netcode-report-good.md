# Netcode Audit — Player Movement Path

Authority model: the server is server-authoritative for all shared movement state;
the client is authoritative only for its own input intent, never for position.
Client messages that mutate shared state are movement, aim, and interaction intents.

## 1. Input validation (BLOCKER cleared)

Every movement intent is validated on the server before it touches state:

- Finiteness: NaN and infinite components are rejected before arithmetic.
- Magnitude clamp: per-tick delta is clamped to `max_speed_per_tick`.
- Input budget: no more than 3 accepted deltas per tick per session; bursts are dropped.
- Rejection behaviour: `reject_input` returns the authoritative position with no state write.

## 2. Prediction and reconciliation

The server sends a snapshot per tick carrying `ack_input_tick`, the last applied
input tick. On receipt the client reconciles by replaying every unacknowledged
input after that tick from the authoritative snapshot; local position is never
treated as truth. Correction error is smoothed over 6 frames so recovery is not a
visible teleport.

## 3. Interpolation and extrapolation

Interpolation buffers incoming snapshots and renders 100 ms behind the newest
snapshot, sized from observed jitter. Extrapolation is a fallback only: capped at
3 ticks, then the remote puppet holds still until a snapshot arrives and blends
back over 4 frames. There is no infinite extrapolation path in the code.

## 4. Disconnect and rejoin

Each session carries a monotonically increasing epoch token included in every
input and spawn message. The server rejects any input carrying an older epoch, so
delayed packets from a previous session cannot move the new character. Spawn
handling is idempotent on (player_id, session_key): a reconnect replaces the
existing puppet instead of creating a duplicate.

## 5. Lag-simulation evidence

The harness is deterministic and seeded; conditions are scheduled by server tick
rather than random sleeps, and each run logs the injected conditions with the
resulting `ack_input_tick`. Coverage: latency, jitter, packet loss, reordering,
and duplication. The harness is gated behind a debug flag and excluded from
production builds.

## 6. Findings ranked by player impact

1. High: raw client delta applied unclamped before the fix; a modified client could set arbitrary speed.
2. Medium: burst inputs not rate limited, letting a client burst-teleport within one tick.
3. Low: rejection path returned no diagnostic, slowing triage.

## 7. Unverified claims

- Runtime convergence under 250 ms latency is unverified: no live capture was
  supplied, only the deterministic harness plan.
- Interaction intent validation is unverified; the supplied diff covers movement only.
