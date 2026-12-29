---
name: level-flow-designer
description: "Design an original playable level's spatial flow from a written brief: routes, landmarks, encounter cadence, optional paths, and checkpoint recovery. Use when the task is to lay out a new level or rework its traversal and pacing on paper. Do not use for combat move feel, opponent AI policy, or engine/spatial code implementation."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Level Flow Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_level_flow.py` deterministic verifier, `references/level-flow-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Turn a level brief into a readable, testable spatial flow plan with routes, landmarks, encounter cadence, and checkpoint recovery before any spatial code or tuning begins.

## Inputs Expected

- Level brief: fantasy, setting, target playtime, must-see beats, forbidden content, and constraints.
- Player verbs and abilities, encounter roster, and any checkpoint or difficulty assumptions.
- Explicit gaps where movement, timing, or roster details are unknown.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_level_flow.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance, distinguish observations from assumptions, and confirm the requested output against its constraints.
- `emit_report` to deliver the zone flow, route map, checkpoint plan, and paper-playtest checklist with evidence and next actions.

## Execution Protocol

1. Extract briefing constraints: verbs, target duration, must-see beats, and forbidden content; mark unstated assumptions as provisional.
2. Draft a one-line player journey across 3-5 named zones, naming each zone's landmark, primary verb, and encounter beat; enumerate the zones explicitly.
3. Draw a text route map with linked arrows showing the critical path, at least one optional path, every join and rejoin, dead ends, and line-of-sight reveals; ensure the optional path rejoins rather than skipping required beats.
4. Place encounters on a cadence such as teach, test, twist, rest: name teach, test, and at least one of twist or rest, and introduce each new idea before combining it.
5. Mark each checkpoint with its recovery rationale and the exact state a retry restores (safe platform, hazard reset, defeated-enemy state, puzzle/valve state).
6. Stress-test three failures: lost player, bypassed encounter, and checkpoint stranded before a hazard; revise the plan when a case fails.
7. Deliver the plan with assumptions, open questions carrying owners, and a paper-playtest checklist; never present an unrun paper check as a playtest result.

## Failure Modes / Anti-Patterns

- Zones described only as "start, middle, end", or fewer than 3 enumerated zones; no named landmark visible from multiple zones.
- A branch with no rejoin, or an optional route that bypasses a mandatory encounter or checkpoint; route map prose with no linked arrows.
- Combined encounters before the new verb is taught, nonstop fights with no rest beat, or cadence asserted as "good pacing" without naming beats.
- Checkpoint placed on a collapsing span or inside a hazard, restoring the player into repeated falls; retry state or recovery rationale unspecified.
- Missing lost-player, bypassed-encounter, or stranded-checkpoint stress tests; missing assumptions, open questions, or paper-playtest checklist.
- Leaving `TBD`/`TODO`/`FIXME` placeholders or a UTF-8 BOM in a flow plan presented as final.

## Worked Example

Raw brief: "Flooded clocktower, 12-minute climb, player has short-range grapple and dodge; enemies are slow armored guards. Must include a rest beat, one optional path, and checkpoints after any three-minute hazard. No copied level."

Spec excerpt: Zone 1 Flooded Undercroft teaches grapple on fixed rings (landmark: submerged gear teeth); Zone 2 Gear Gallery tests it against two slow guards while a side bell rope opens an optional shortcut to the balcony, rejoining at Zone 3 Belfry Rest; Zone 4 Spire Trial combines grapple and dodge. Text route map links Zone 1 -> Zone 2 -> Zone 3 -> Zone 4 with the balcony branch rejoining before the rest checkpoint and a sightline to the turning gear. Checkpoints sit on solid landings before each three-minute hazard and restore the last safe platform, intact bridge, defeated-guard state, and valve state. Stress tests cover lost player (gear sightline), bypassed encounter (rejoin after the guards), and checkpoint stranded (bridge resets intact, fallback to prior zone entrance).

Fixture check: given `fixtures/level-flow-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/level-flow-bad.md` (rough draft, TBD save timing, no zones, no route map, no recovery plan) it emits `RESULT: FAIL` with `placeholder`, `missing-brief-constraints`, `missing-zone-flow`, `missing-critical-path`, `missing-optional-path`, `missing-checkpoint`, `missing-recovery-rationale`, `missing-lost-player-test`, `missing-bypass-test`, `missing-stranded-checkpoint-test`, `insufficient-zones`, `missing-route-links`, and `missing-cadence-beats` blockers, exit code 1.

## Output Contract

- Brief constraints: fantasy, target playtime, player verbs, must-see beats, forbidden content, and provisional assumptions.
- Zone-by-zone flow table with at least 3 enumerated zones, each carrying a landmark, primary verb, and encounter beat.
- Text route map with linked arrows showing critical and optional paths, joins/rejoins, dead ends, and sightlines.
- Encounter cadence naming teach, test, and twist or rest, plus the rule that new ideas are introduced before combination.
- Checkpoint list with placement, recovery rationale, and exact restored retry state, plus a fallback when a hazard cannot reset.
- Three stress-test outcomes (lost player, bypassed encounter, stranded checkpoint), assumptions, open questions with owners, and a paper-playtest checklist.

## Verification Before Finishing

- Run `python scripts/audit_level_flow.py <level-flow-spec.md> --format text --dry-run` on the draft spec and confirm exit code 0 (no blockers: BOM-free UTF-8, no placeholder, zones and routes mapped, cadence and checkpoint recovery stated, three stress tests recorded).
- Re-run with `--format json` for a machine-readable finding list; `WARN` advisories are non-blocking but must be resolved before calling the flow final.
- Confirm every path cited here exists on disk: `scripts/audit_level_flow.py`, `references/level-flow-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/level-flow-good.md`, `fixtures/level-flow-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate (revise the flow before paper playtest or implementation depends on it) if the verifier reports any blocker, if an optional path skips a required beat or checkpoint, if a checkpoint restores the player into an unreset hazard, or if the new verb is combined before it is taught.

If movement abilities or target playtime are missing, design against baseline walk/jump and a relative zone cadence, flag the assumption, and name the check that would settle it; never present a paper check as a measured playtest result.

**Degraded mode:** if zone, roster, or timing details are incomplete, publish a provisional flow listing the missing confirmation per zone instead of inventing abilities or durations; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied brief and current flow decisions before continuing.

## Gotchas

- A scenic landmark seen in only one zone is decoration, not an orientation landmark; it must be visible from multiple zones or tie into a sightline back to the main route.
- "The player can always find their way" is not a lost-player stress test; trace the actual path a disoriented player takes and name the cue that redirects them.
