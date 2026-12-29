---
name: combat-feedback-designer
description: "Design original combat moves with readable telegraphs, counterplay, hit feedback, difficulty tiers, and recovery windows. Use when shaping a specific attack, defensive response, or boss and encounter move set on paper. Do not use for game-loop code, damage formulas tied to RPG progression, or level layout."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Combat Feedback Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_combat_feedback.py` deterministic verifier, `references/combat-feedback-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Make each attack readable and fair to answer before tuning difficulty. Design a specific attack, defensive response, or boss/encounter move set on paper: telegraphs, counterplay, hit feedback, recovery, and a first-exposure fairness check.

## Inputs Expected

- Attack concept and combat fantasy: what the move is, what it tests, and what it rewards.
- Player defensive verbs and timing budget: dodge, block, parry, positioning, interrupt, and reaction time available.
- Target difficulty tier and encounter context: first exposure, repeat, room size, and what mixes with the move.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_combat_feedback.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the attack card, counterplay set, feedback and recovery table, difficulty tier, and paper tests with evidence and next actions.

## Execution Protocol

1. Define the attack's purpose in one sentence: what it tests and what it rewards; note missing timing data.
2. Specify the wind-up telegraph using at least two readable channels from different families (pose/motion, audio, color/light/marker), with numeric minimum duration read against the reaction budget.
3. Name the counterplay set: dodge, block, parry, positioning, or interrupt; ensure at least one universal first-exposure answer and one skilled answer, per strike in a combo.
4. Define hit feedback: contact moment, stagger duration, sound/visual cue, and what the player learns from the cue; mark unverified feel claims provisional.
5. Set recovery windows for attacker and defender with numeric values, and state how recovery changes on whiff, on block, and on a punished parry.
6. Assign a difficulty tier and a test matrix: first exposure, repeat, mixed with one other attack, plus a failure/recovery case such as an early parry.
7. Run a paper fairness check: can a player who sees the telegraph once answer it? If the answer relies on memorization, revise the telegraph or timing.

## Failure Modes / Anti-Patterns

- One tiny, silent, or same-family telegraph channel, or a delayed attack whose pause is silent instead of announced.
- No universal answer, so first exposure requires memorized or exact-frame play; or no skilled answer distinct from dodging.
- Timing described only as "fast" or "slow", with no numeric wind-up, impact, or recovery values.
- No recovery variant for whiff or block, so a missed or blocked attack costs the attacker nothing different.
- No difficulty tier, no first-exposure test, or a fairness claim presented as measured when it is only a paper check.
- Leaving `TBD`/`TODO`/`FIXME` placeholders in an attack card presented as final.

## Worked Example

Raw brief: "Stone knight overhead slam. Player has dodge and parry. Mid difficulty, first exposure in a wide room. Fair on first sight, punish a bad parry, reward a dodge into the open side. No code."

Attack card excerpt: Purpose: test patience and punish greedy early parries. Telegraph: 0.9s wind-up, knight raises both fists, a low stone-grind audio cue rises, and a pale dust ring marks the impact radius. Counterplay: universal dodge sideways/back; skilled parry at impact. Hit feedback: thud and dust burst at contact, 0.25s stagger on hit. Recovery: 0.7s after a hit, 1.1s on whiff or if blocked/parried, opening a punish. Difficulty tier: mid. First-exposure test: one viewing must be enough to dodge the ring.

Fixture check: given `fixtures/combat-feedback-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/combat-feedback-bad.md` (vague slam, TBD timing, no telegraph channels, no counterplay, no recovery, no difficulty tier) it emits `RESULT: FAIL` with blockers including `missing-telegraph`, `missing-timing`, `missing-universal-counterplay`, `missing-hit-feedback`, `missing-recovery-window`, `missing-difficulty-tier`, and a `placeholder` blocker, exit code 1.

## Output Contract

- Attack card: purpose, telegraph channels with numeric timing, and the danger area a first-time player can read.
- Counterplay list marking the universal answer and the skilled answer, per strike where a combo has several.
- Hit/stagger/recovery table including the whiff and block variants, with numeric values.
- Difficulty tier and a paper test matrix: first exposure, repeat, mixed with one other attack, and a failure/recovery case.
- Provisional assumptions labelled plainly (unknown verbs, uncalibrated tier, unmeasured feel), each with the check that would settle it.

## Verification Before Finishing

- Run `python scripts/audit_combat_feedback.py <combat-feedback-spec.md> --format text --dry-run` on the draft attack card and confirm exit code 0 (purpose present, at least two telegraph channels, numeric timing, universal and skilled counterplay, hit feedback, recovery with whiff/block variant, difficulty tier, first-exposure test, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_combat_feedback.py`, `references/combat-feedback-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/combat-feedback-good.md`, `fixtures/combat-feedback-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate (revise the card before tuning or implementation depends on it) if the telegraph has fewer than two readable channels, if no universal counterplay exists, if recovery or its whiff/block variant is unspecified, or if the fairness check shows the answer relies on memorization.

If timing or control data is unavailable, label feedback and difficulty provisional rather than blocking, and name the check that would settle them; never present a paper fairness check as a playtest result.

**Degraded mode:** if player verbs are unknown, design against baseline dodge and block and flag the assumption; if no difficulty tier is given, propose a relative tier with a calibration test; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied brief and current attack card before continuing.

## Gotchas

- A large damage number is not readability: the cue, its timing, and the safe answer are the design, not the damage.
- Recovery that differs only by animation feel is not a recovery window; the whiff and block values belong on the card as numbers.
