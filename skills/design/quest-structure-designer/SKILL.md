---
name: quest-structure-designer
description: "Designs original quest objectives, optional branches, prerequisites, failure and recovery paths, pacing, and reward links from a supplied game premise and constraints. Use when a team needs an implementable quest skeleton with clear state transitions; do not use for dialogue graph auditing or overarching narrative arcs."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Quest Structure Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_quest_structure.py` deterministic verifier, `references/quest-structure-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Turn a supplied premise and constraints into an implementable quest structure with state transitions, optional branches, failure recovery, pacing, and reward links before implementation or playtest depends on it.

## Use When / Do Not Use For

- **Use when** designing an original quest skeleton from a premise and constraints: objectives, prerequisites, state transitions, optional branches, failure and recovery, pacing beats, and reward links on paper.
- **Do not use for** dialogue graph auditing, overarching narrative arcs, dialogue line writing, live economy tuning against telemetry, playtest coordination, accessibility certification, or quest state-machine code implementation.

## Inputs Expected

- Supplied game premise, player fantasy, quest goal, target session length, content limits, available mechanics, and tone/platform constraints.
- Explicit gaps where lore, abilities, durations, or reward economy values are unknown.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_quest_structure.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance, distinguish observations from assumptions, and confirm the requested output against its constraints.
- `emit_report` to deliver the state table, branch and recovery maps, pacing beats, and reward links with evidence and next actions.

## Execution Protocol

1. Restate the supplied premise and constraints, and mark unknowns as provisional assumptions rather than inventing lore, mechanics, or economy values.
2. Define the primary objective, its observable completion condition, prerequisites, and entry locks.
3. Build a state table or linked state-transition map with explicit entry and exit conditions for each state (at least three enumerated pacing beats or stages and at least two transition links).
4. Add at least one optional branch with an explicit unlock, payoff, effect on the main path, and a rejoin point that does not skip required beats.
5. Pair every failure state and fail condition with a recovery route: retry, alternate approach, or partial progress; state explicitly how dead ends and soft-locks are prevented, including fallback when both recovery options fail.
6. Sequence pacing beats with numeric time estimates from supplied benchmarks or clearly labelled provisional estimates; link rewards to challenge and risk, and check for duplicate farming or repeatable reward exploits.
7. Run `scripts/audit_quest_structure.py` on the spec, resolve every blocker, and hand off assumptions and open questions with owners.

## Failure Modes / Anti-Patterns

- No observable completion condition, no bounded duration or mechanics, or invented lore, abilities, or economy values presented as supplied facts.
- An objective with no entry/exit condition, a state with no exit, or a transition map of unlinked sentences with fewer than three enumerated beats.
- An optional branch with no unlock trigger, no payoff, or no rejoin; a branch that bypasses the primary objective or strands the player.
- "Quest fails and cannot be retried"; failure with no recovery route; checkpoint retry that discards all progress without a path back.
- Pacing asserted as "good pacing" without numeric beat durations; rewards unlinked to risk, or repeatable rewards that enable duplicate farming.
- Leaving `TBD`/`TODO`/`FIXME` placeholders or a UTF-8 BOM in a spec presented as final.

## Worked Example

Raw brief: "20-minute quest: the blacksmith's forge goes cold before dawn. The player can gather coal and repair bellows. Include an optional branch, failure recovery, and rewards."

Spec excerpt: Primary objective is relighting the forge, with an observable completion condition of a visible flame and the anvil flag set when coal is delivered and bellows worked. Prerequisite is accepting the blacksmith's contract and inspecting the cold forge. State table links S1 Briefing -> S2 Coal Search -> S3 Return -> S4 Resolution with entry and exit conditions per state. Optional branch repairs the bellows (unlocked by asking the apprentice about the rattling noise), pays off in faster relighting and a cosmetic, and rejoins at S3. Failure state Coal Lost (mine collapse, no coal carried) recovers via the apprentice's spare coal, forfeiting the cosmetic, or a checkpoint restart at the mine entrance; no dead end exists because a reduced delivery with no unique reward remains if both fail. Beats: 3 min setup, 10 min mine, 5 min return, 2 min resolution. Reward link: one-time gear upgrade for the high-risk mine beat, cosmetic at low-risk tier, no duplicate farming because the coal cache does not respawn.

Fixture check: given `fixtures/quest-structure-good.md` the audit emits `RESULT: PASS`, exit code 0 (0 blockers, 0 advisories). Given `fixtures/quest-structure-bad.md` (rough draft with TBD/TODO/FIXME, no state table, branch, recovery, pacing, or reward links) it emits `RESULT: FAIL` with `placeholder`, `missing-premise-constraints`, `missing-primary-objective`, `missing-completion-condition`, `missing-prerequisites`, `missing-state-table`, `missing-branch-unlock`, `missing-recovery-route`, `insufficient-beats`, and other blockers, exit code 1.

## Output Contract

- Brief constraints: premise, player fantasy, target session length, content limits, mechanics, tone/platform bounds, and labelled assumptions.
- Primary objective, observable completion condition, prerequisites, and entry locks.
- State table or linked state-transition map with explicit entry and exit conditions for every state (at least three enumerated beats and two transition links).
- Optional branch with unlock condition, payoff, effect on the main path, and rejoin point.
- Failure and recovery map covering every specified fail state, with an explicit no-dead-end/soft-lock check.
- Paced beat list with numeric durations, reward links with a duplicate-farming check, and open questions with owners.

## Verification Before Finishing

- Run `python scripts/audit_quest_structure.py <quest-spec.md> --format text --dry-run` on the draft spec and confirm exit code 0 (BOM-free UTF-8, no placeholder, state table and branch/recovery maps complete, no-dead-end check present, reward links and farming check present).
- Re-run with `--format json` for a machine-readable finding list; `WARN` advisories are non-blocking but must be resolved before calling the quest final.
- Confirm every path cited here exists on disk: `scripts/audit_quest_structure.py`, `references/quest-structure-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/quest-structure-good.md`, `fixtures/quest-structure-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate (revise the spec before implementation or playtest depends on it) if the verifier reports any blocker, if a state has no exit or a branch has no rejoin, if a failure state has no recovery route, or if the design soft-locks when both retry and alternate approach fail.

If requirements conflict, surface the tradeoff and choose the conservative structure with a named open question; stop and defer if the request becomes dialogue auditing, narrative arc writing, code implementation, or compliance certification.

**Degraded mode:** if the premise, target duration, or reward economy is incomplete, publish a provisional single-path core skeleton plus one optional hook, marking pacing and reward roles as provisional without inventing economy values; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied brief and current state decisions before continuing.

## Gotchas

- "There is a branch" is not a branch specification; it needs an unlock, a payoff, an effect on the main path, and a rejoin that does not skip required beats.
- Referencing recovery in passing does not prevent a soft-lock; trace the failure when the primary recovery and the alternate approach both fail and name the reduced-reward fallback.
