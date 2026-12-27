---
name: multiplayer-netcode-auditor
description: "Audit real-time multiplayer netcode deliverables for authority model, server-side input validation, prediction and reconciliation, interpolation and bounded extrapolation, disconnect and rejoin epochs, and deterministic lag-simulation evidence. Use when reviewing game network state synchronization, authoritative input paths, snapshot acknowledgment, or reconnect behavior in gameplay code. Do not use for transport or codec implementation, for MMO persistence architecture, for anti-cheat kernel drivers, or for shader and rendering performance work."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "multiplayer,netcode,authority,reconciliation,lag-simulation"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Multiplayer Netcode Auditor

Audit a netcode deliverable — an audit report, review note, or remediation spec — against the
deterministic checks of `references/netcode-audit-rubric.md` and the verifier
`scripts/audit_netcode_spec.py`.

Honest status: Layer-1 static contract with verifier-backed depth. The verifier proves that named
concepts and evidence markers are present or absent in a written deliverable. It cannot prove that
the described server behavior is what the shipped code does. Empirical effectiveness is unmeasured;
this revision carries no empirical verification badge.

## Use when

- Reviewing a diff or module that handles client input, movement, or shared gameplay state.
- Auditing whether a netcode review report actually names the authority model per entity.
- Checking prediction and reconciliation write-ups for a snapshot acknowledgment tick and input replay.
- Reviewing interpolation, extrapolation caps, and playout delay under jitter and packet loss.
- Diagnosing duplicate puppets, ghost movement, or stale input after a reconnect.
- Evaluating whether claimed lag testing is deterministic, seeded, and covers more than latency.

## Do not use for

- Transport, packet codec, or serialization implementation work.
- MMO persistence, account, or database schema architecture.
- Anti-cheat kernel drivers or platform attestation.
- Rendering, shader, or asset-pipeline performance review.
- Multiplayer lobby, matchmaking, or economy design with no state-sync decision.

## Inputs Expected

- The netcode deliverable under audit: audit report, review note, or remediation spec.
- The netcode source, diff, or symbol references the deliverable cites.
- State schema, tick model, and latency configuration.
- Lag-simulation, reconnect, or packet-loss logs, or an explicit statement that none exist.
- Authority and protocol notes.

## Abstract Capability Contract

- `read_target` to inspect the deliverable, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_netcode_spec.py` and record real output, or state which checks remain pending.
- `verify_state` to preserve provenance and separate observations from assumptions.
- `emit_report` to deliver ranked findings with evidence and the next action.

## Execution Protocol

1. Read the deliverable and list what it claims to have verified versus what it asserts.
2. State the authority model per entity; identify which client messages mutate shared state.
3. Trace each client input to server validation: finiteness, magnitude clamp, per-tick input budget, rejection behavior.
4. Review prediction and reconciliation: the snapshot acknowledgment tick, replay of unacknowledged inputs, bounded and smoothed error correction.
5. Review interpolation and extrapolation: playout delay sized to jitter, an explicit extrapolation tick cap, hold-and-blend on underrun.
6. Check disconnect and rejoin: monotonically increasing session epoch on input and spawn messages, older-epoch rejection, idempotent spawn by player and session key.
7. Verify lag simulation is deterministic and seeded, scheduled by tick, covering latency, jitter, loss, reordering, and duplication.
8. Run `python scripts/audit_netcode_spec.py <deliverable> --format text --dry-run` and reconcile its blockers against your own reading; neither replaces the other.
9. Report findings ranked by player impact with file or symbol evidence, and list unverified runtime claims separately.

## Failure Modes / Anti-Patterns

- No authority model stated, so every downstream validation verdict is unfalsifiable.
- A client-side clamp presented as server-side authoritative validation.
- Reconciliation described without the acknowledged input tick, leaving replay order undefined.
- Unbounded or infinite extrapolation used as steady state during packet loss.
- Reconnect that spawns a second puppet or accepts input from the previous session epoch.
- "Tested under lag" claimed with no seeded, reproducible injector output, or a latency-only harness.
- Trust-the-client reasoning presented as a design decision.
- Unresolved `TBD` / `TODO` / `FIXME` text in a deliverable presented as complete.

## Worked Example

Raw brief: "Our client sends a movement delta each frame and the server applies the raw value directly. Reconnect sometimes leaves two puppets and old input still moves the new one."

Deliverable excerpt in `fixtures/netcode-report-good.md`: the server is server-authoritative for shared movement; each intent is checked for finiteness, clamped to the per-tick maximum, and rate limited to a per-tick input budget with explicit rejection; snapshots carry `ack_input_tick` and the client reconciles by replaying unacknowledged inputs rather than trusting local position; interpolation renders 100 ms behind the newest snapshot with extrapolation capped at 3 ticks before hold-and-blend; each session carries a monotonically increasing epoch token and spawn is idempotent on player and session key so a reconnect replaces the puppet; the lag harness is deterministic and seeded by tick and covers jitter, loss, reordering, and duplication.

Fixture check: `fixtures/netcode-report-good.md` yields `RESULT: PASS` with exit code 0. `fixtures/netcode-report-bad.md` yields `RESULT: FAIL` with `missing-input-validation`, `missing-reconciliation`, `missing-acknowledgment-tick`, `missing-interpolation`, `missing-session-epoch`, `missing-idempotent-spawn`, `missing-deterministic-lag-harness`, `missing-seeded-injector`, `trust-the-client`, `unbounded-extrapolation`, and `placeholder` blockers, exit code 1.

## Output Contract

- Authority and validation verdict per input path, with file or symbol evidence.
- Findings ranked by player impact, each with a minimal fix.
- Interpolation, extrapolation, and reconciliation assessment with the tick model named.
- Reconnect verdict: epoch handling and spawn idempotence, stated explicitly.
- Lag-simulation test matrix: latency, jitter, loss, reordering, duplication, with seeds and pass criteria.
- Unverified claims and missing evidence listed separately from confirmed findings.

## Verification Before Finishing

- Run `python scripts/audit_netcode_spec.py skills/code/multiplayer-netcode-auditor/fixtures/netcode-report-good.md --format text --dry-run` and confirm `RESULT: PASS` with exit code 0.
- Run `python scripts/audit_netcode_spec.py skills/code/multiplayer-netcode-auditor/fixtures/netcode-report-bad.md --format text --dry-run` and confirm `RESULT: FAIL` with exit code 1.
- Run the repo linter from the SkillHall root: `python lint_skill.py --strict-quality skills/code/multiplayer-netcode-auditor` (file at the repository root `lint_skill.py`) and confirm `STATUS: PASS (blockers=0, warnings=0)` with `depth_tier=verifier-backed`.
- Re-run the verifier with `--format json` for a machine-readable finding list.
- Confirm every cited path exists: `scripts/audit_netcode_spec.py`, `references/netcode-audit-rubric.md`, `fixtures/netcode-report-good.md`, `fixtures/netcode-report-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate

- STOP and escalate if the netcode source or diff for the claimed scope is missing: return a provisional audit naming the evidence requested, and mark runtime claims unverified.
- STOP if the authority model is undocumented or self-contradictory: request clarification instead of inferring hidden server behavior.
- STOP if the only evidence is a client build: audit client assumptions and flag server validation as unverified.
- ESCALATE, do not patch, when the deliverable asserts client-trusted state or unbounded extrapolation as intended design.
- Never present a provisional audit as a passing one; never claim a live or empirical result that was not produced.

## Degraded-Mode Fallback

- No runtime logs: deliver a deterministic seeded lag-test plan and mark all runtime claims unverified.
- Client code only: audit client assumptions, list the server-side checks that remain unverified.
- Unreadable or absent deliverable: emit the audit as a checklist of required sections with evidence pending per section.
- Verifier unavailable: state that the deterministic check is pending, fall back to a manual pass against `references/netcode-audit-rubric.md`, and label the result unverified.
- After lost session context, re-read the deliverable and the current findings before continuing a stateful pass.

## Gotchas

- A passing verifier run means the deliverable names the required concepts; it does not mean the code implements them. Read the cited symbols.
- "Server authoritative" written once in a header does not cover every entity; check per entity and per input path.
- An extrapolation cap expressed in wall-clock milliseconds drifts under load; require a tick count.
- Latency-only lag coverage hides reordering and duplication bugs, which are the reconnect defects players actually see.
