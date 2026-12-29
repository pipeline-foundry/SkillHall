---
name: gameplay-systems-designer
description: "Design original repeatable gameplay loops, player verbs, consequential decisions, state transitions, feedback and prototype slices for action, platformer, strategy and simulation games. Use when defining a playable prototype, choosing genre mechanics, or designing observable playtest questions. Do not use for frame-loop code audits, RPG-specific progression curves, narrative or dialogue writing, marketing, monetization, or reproducing existing game assets."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "design"
  tags: "gameplay,game-design,mechanics,prototype,playtest"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Gameplay Systems Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_gameplay_systems.py` deterministic verifier, `references/gameplay-systems-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Design original repeatable gameplay loops, player verbs, consequential decisions, state transitions, feedback, and a prototype slice with observable playtest criteria.

## Inputs Expected

- Required: genre/tone context, target session or loop duration, player fantasy or intended feeling, at least one hard constraint (scope, platform feel, or production limit), and a playtest success question.
- Optional: original inspirations (not for reproduction), existing state model, telemetry or playtest access.

## Abstract Capability Contract

- `read_target` to parse the brief and identify missing required inputs, constraints, and success question.
- `run_verifier` to execute `scripts/audit_gameplay_systems.py` and record deterministic findings or pending checks.
- `verify_state` to separate design proposal from unmeasured claims and label every assumption.
- `emit_report` to deliver Brief, Core loop, Player verbs, Decisions, State transitions, Feedback/progression, Prototype slice, Playtest success criteria, Risks, and Open questions with a verifier verdict.

## Execution Protocol

1. Restate only supplied constraints and the success question; label assumptions as `[assumption]`. If genre context, target duration, a hard constraint, or the success question is missing, STOP and ask for it.
2. Define the repeatable loop as a short cycle: player goal -> verb -> world/system response -> decision -> state change -> return to goal. State the loop period and exit condition.
3. List the few player verbs required by the slice with purpose, input feel, and counterplay or risk; map each verb to a decision.
4. Name meaningful decisions as trade-offs (risk/reward, tempo, resource, positioning, information). When a decision is meant to be meaningful, test it for dominance using player knowledge and context.
5. Specify state transitions as a table of before state, trigger, after state, and observable feedback. Call out progression as mastery or unlocks without forcing an RPG stat spreadsheet.
6. Add a prototype slice: the smallest playable scene with at least one loop repetition, a decision, a state change, and a feedback cue.
7. Define playtest success criteria as observable player signals (players explain the goal, choose differently across runs, adapt after failure, recover without asking what happened). Reject vanity metrics.
8. Preserve genre and artistic freedom: present options as rationales, not decrees; do not prescribe a copied art style, level, or asset.
9. Run `scripts/audit_gameplay_systems.py` on the finished spec and fix every blocker before returning it.
10. Review stated constraints and evidence. Run only supplied playtest checks; otherwise use degraded mode and mark outcomes `[unmeasured]`.

## Failure Modes / Anti-Patterns

- Missing loop period or exit condition, leaving the loop unbounded.
- Verbs with no cost or counterplay, or decisions lacking a trade-off.
- Unchecked dominant strategy presented as a meaningful decision.
- State transitions without observable feedback cues.
- Playtest criteria stated as vanity metrics or fabricated measured results.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in a deliverable spec, or saving a UTF-8 BOM.
- Claiming measured player outcomes without evidence; a DEGRADED report without `[unmeasured]`.

## Worked Example

Raw brief: "Design an original repeatable traversal loop for a 10-minute-session action game. Constraint: one-button feel and no copied title mechanics. Success question: do players choose a riskier route on a second run?"

Spec excerpt: Brief restates action genre, 10-minute sessions, one-button constraint, and success question. Core loop: scan anchor -> aim and release swing -> land tap -> choose next anchor -> repeat; loop period 20-30s, exit at route end or hazard reset. Player verbs: Anchor, Swing, Land each with risk. Decisions: safe short arc versus riskier long arc; greedy high anchor versus low anchor, each with a dominance check. State transitions table lists before, trigger, after, and feedback cues (arc trail, dust puff, red flash). Feedback/progression: route mastery via markers, no stat spreadsheets. Prototype slice: one room, three anchors, one hazard, one shortcut. Playtest criteria: players attempt the riskier route and explain the trade-off; players recover and reposition without asking what happened.

Fixture check: given `fixtures/loop-spec-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/loop-spec-bad.md` (TBD placeholder, missing core loop period/exit, one verb, no trade-off, no state transition table, unobservable playtest criterion) it emits `RESULT: FAIL` with blockers such as `placeholder`, `brief-missing-genre`, `core-loop-missing-period-exit`, `player-verbs-too-few`, `decisions-missing-tradeoff`, `state-transitions-missing-table`, and `missing-verifier-verdict`, exit code 1.

## Output Contract

- Markdown sections: Brief, Core loop, Player verbs, Decisions, State transitions, Feedback/progression, Prototype slice, Playtest success criteria, Risks, Open questions.
- Include a Constraints table, text loop diagram, verb/decision table, state-transition table with feedback, prototype slice scope, and playtest criteria.
- Mark unmeasured claims as `[unmeasured]` and assumptions as `[assumption]`.
- End with `Verifier: PASS|STOP|DEGRADED` and a one-line reason.
- A PASS only means the supplied constraints and design contract were reviewed; it does not establish that the game is enjoyable or empirically balanced. Never fabricate playtest results.

## Verification Before Finishing

- Run `python scripts/audit_gameplay_systems.py <spec.md> --format text --dry-run` on the deliverable spec and confirm exit code 0 and `RESULT: PASS` with no blockers (Brief inputs, Core loop period/exit, Player verbs, Decisions trade-off, State transitions table with feedback, Feedback/progression, Prototype slice, Playtest criteria, verdict line, no unresolved placeholders or UTF-8 BOM).
- Re-run with `python scripts/audit_gameplay_systems.py <spec.md> --format json --dry-run` for a machine-readable finding list.
- Check against `references/gameplay-systems-rubric.md` and confirm every cited path exists on disk: `scripts/audit_gameplay_systems.py`, `references/gameplay-systems-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/loop-spec-good.md`, `fixtures/loop-spec-bad.md`.

## Stop / Escalate / Degraded Mode

STOP if genre context, target duration, at least one hard constraint, or the playtest success question is missing. STOP if the request asks for code, a code audit, monetization, marketing, RPG progression spreadsheets, or reproduction of an existing title's assets or levels. Escalate to the user when constraints conflict (for example, loop length versus required content depth) or when a decision cannot be confirmed non-dominant.

**Degraded mode:** when playtests or telemetry are unavailable, produce a proxy playtest plan, explicitly mark outcomes `[unmeasured]`, and end with `Verifier: DEGRADED`; state which assumptions need validation and never claim empirical effectiveness. When only a partial brief exists, produce a bounded design sketch tagged `[unvalidated]` and list the exact missing inputs before any recommendation. After lost session context, re-read the brief and current design decisions before continuing.

## Gotchas

- A fun-sounding verb list is not a design until each verb has a cost and maps to a decision.
- "Safe versus risky" is only a real decision if the riskier line retains a visible payoff and the safer line is not strictly better.
- Fixture markers and oracle content must never be copied into a deliverable; design original systems from the supplied brief.
