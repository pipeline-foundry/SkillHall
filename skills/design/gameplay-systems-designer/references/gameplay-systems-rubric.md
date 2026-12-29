# Gameplay Systems Rubric

## 1. Brief and Scope Contract

- Required inputs: genre context, target session or loop duration, at least one hard constraint, and a playtest success question.
- A deliverable must restate only supplied constraints and label assumptions explicitly as `[assumption]`.
- Out of scope: implementation code, frame-loop performance audits, RPG progression spreadsheets, narrative or dialogue writing, marketing, monetization, and reproduction of existing title assets.
- Concrete failure mode: a draft that invents missing constraints or treats aspiration as an accepted brief.

## 2. Core Loop Rules

- Define a repeatable cycle: player goal -> verb -> world/system response -> decision -> state change -> return to goal.
- State the loop period and an explicit exit condition.
- Reject loops that list activities without a decision point or without a return path to the goal.
- Concrete failure mode: a linear tutorial sequence presented as a repeatable loop.

## 3. Player Verbs and Meaningful Decisions

- List the few verbs required by the prototype slice, each with purpose, input feel, and counterplay or risk.
- Map each verb to at least one decision; decisions must name a trade-off (risk/reward, tempo, resource, positioning, information).
- Test named decisions for dominance, including player knowledge and context; free, strictly better options are not decisions.
- Concrete failure mode: a verb list with no opposing cost, or three decisions that collapse to "always pick the safe option".

## 4. State Transitions and Feedback

- Specify transitions as before state, trigger, after state, and observable feedback, in a table of at least three rows.
- Feedback must be perceptible in play: visual, audio, timing, marker, prompt, or summary.
- Call out progression interactions as mastery or unlocks without forcing an RPG stat spreadsheet.
- Concrete failure mode: state changes that exist only in the designer's head with no player-visible cue.

## 5. Prototype Slice and Playtest Criteria

- Prototype slice is the smallest playable scene with at least one loop repetition, a decision, a state change, and a feedback cue.
- Playtest success criteria are observable player signals: players can explain the goal, choose differently across runs, adapt after failure, or recover without asking what happened.
- Reject vanity metrics or fabricated measurements; when playtests are unavailable, mark outcomes `[unmeasured]` and provide a proxy plan.
- Concrete failure mode: criteria that cannot be observed in a single playtest session.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing Brief inputs, Core loop with period/exit, Player verbs, Decisions with trade-off, State transitions table with feedback, Feedback/progression, Prototype slice, Playtest criteria, or Verifier verdict; UTF-8 BOM; unresolved placeholder; `Verifier: STOP`; DEGRADED without `[unmeasured]` | Fail-closed: exit 1, do not ship the spec |
| WARN | Missing Risks/Open questions section; playtest criteria using only vanity metrics | Report as advisory, exit 0 if no blockers |
| INFO | Stylistic suggestions, option rationales, genre-preserving alternatives | No gate effect |

## 7. Failure Modes and Anti-Patterns

- Missing loop period or exit condition, making the loop unbounded.
- Decisions with no trade-off or an unchecked dominant strategy.
- State transitions with no observable feedback.
- Playtest claims stated as measured results without evidence.
- Placeholders (`TBD`, `TODO`, `FIXME`, `XXX`, `PLACEHOLDER`) left in a spec presented for review.
- Prescribing a copied level, asset, or art style instead of original options.

## 8. Edge Cases

- Playtest or telemetry unavailable -> degraded mode: proxy playtest plan, mark `[unmeasured]`, end with `Verifier: DEGRADED`.
- Partial brief -> bounded design sketch tagged `[unvalidated]`, list exact missing inputs, stop rather than invent them.
- Conflicting constraints (loop length versus content depth) -> escalate to the user before proposing a slice.
- Lost session context -> re-read the brief and current design decisions before continuing.
