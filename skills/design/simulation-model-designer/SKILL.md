---
name: simulation-model-designer
description: Design management or sandbox simulation systems on paper - state, stocks and flows, actor behavior, time horizon, and invariant/playtest failure criteria - before any engine code exists. Use when modeling an original economy, settlement, production loop, or sandbox system for a game and defining how it can be paper-tested. Do not use for engine code, tick-loop implementation, pathfinding, live financial forecasts, or regulated investment advice.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Simulation Model Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_simulation_model.py` deterministic verifier, `references/simulation-model-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Define a simulation's state, stocks/flows, actor behavior, time horizon, and failure criteria on paper so it can be tested before implementation. Use when modeling an original economy, settlement, or production loop for a game. Do not use for engine code, live financial forecasts, or regulated investment advice.

## Inputs Expected

- Simulation fantasy, actors, and player decisions/levers.
- Target time horizon, pacing intent, and tick meaning if known.
- Known resources, conversion ideas, constraints, or missing mechanics.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_simulation_model.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the paper model: state table, stock/flow map, actor rules, horizon, invariants, failure criteria, paper trace, and tuning levers.

## Execution Protocol

1. List state variables and units in a state table, marking player-visible vs hidden and giving initial values.
2. Draw stocks and flows for each resource, naming sources, sinks, and conversion rules; check conservation or intentional loss.
3. Define actor behavior as bounded rules using local state only, with a fallback action and no omniscient decisions.
4. Set the time horizon and tick meaning, and state pacing expectations without claiming measured balance.
5. Write invariants such as non-negative stocks and bounded queues, and identify failure criteria that would make a playtest invalid.
6. Walk a 3-5 step paper trace with one player action and one shock; record the resulting state and any broken invariant.
7. List tuning levers, playtest questions, and missing evidence; do not present forecasts as validated.

## Failure Modes / Anti-Patterns

- A stock with a sink but no source (or vice versa), or silent creation/destruction breaking conservation.
- Omniscient actors with no local-state bound, cap, or fallback, draining one market or looping forever.
- No units, initial values, or visibility on state variables, so no trace can be checked.
- No time horizon/tick meaning, invariants, or failure criteria, so "balanced" is an unfalsifiable assertion.
- Treating a broken invariant in the paper trace as a balance result instead of an invalid playtest.
- `TBD`/`TODO` placeholders, percentages with no base, or engine code smuggled into a paper model.

## Worked Example

Raw brief: "Model a 20-turn village grain sim. Farmers, millers, bakers; player sets tax and granary reserve. State: grain, flour, bread, trust. Winter shock at turn 12. No engine code."

Model excerpt: State table gives grain, flour, bread (sacks/loaves, player-visible, initial values) and trust (0-100). Stocks and flows: farmers source 10 grain/turn; millers convert 5 grain to 4 flour; bakers convert 4 flour to 8 bread; villagers sink 6 bread/turn. Actor rules are bounded and local: mill if grain >= 5 else idle (fallback). Time horizon: 20 turns, one tick per turn. Invariants: no negative stock, trust within 0-100. Failure criteria: bread at 0 for two consecutive turns invalidates the playtest. Paper trace includes tax 2 at turn 1 and the winter shock at turn 12 halving inflow, with millers idling on fallback.

Fixture check: given `fixtures/model-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/model-bad.md` (no state table, no stocks/flows, no actor rules, no horizon, no invariants, no paper trace, plus a placeholder) it emits `RESULT: FAIL` with `missing-state-table`, `missing-stocks-flows`, `missing-actor-rules`, `missing-time-horizon`, `missing-invariants`, `missing-paper-trace`, and `placeholder` blockers, exit code 1.

## Output Contract

- State table with units, visibility, and initial values.
- Stock/flow map with sources, sinks, conversions, and conservation stated per resource.
- Bounded actor rules using local state only, each with a fallback action; player levers listed separately.
- Time horizon and tick meaning, with pacing labeled as unmeasured assumption.
- Invariants, failure criteria, and paper-trace results (one player action, one shock, broken invariants noted).
- Tuning levers and playtest questions; missing evidence listed plainly.

## Verification Before Finishing

- Run `python scripts/audit_simulation_model.py <model.md> --format text --dry-run` on the draft model and confirm exit code 0 (state table with units/visibility, stocks and flows with sources/sinks, bounded local actor rules with fallback, time horizon, invariants, failure criteria, paper trace, tuning levers, no unresolved placeholders, no UTF-8 BOM).
- Re-run `python scripts/audit_simulation_model.py <model.md> --format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_simulation_model.py`, `references/simulation-model-rubric.md`, `fixtures/model-good.md`, `fixtures/model-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if the brief demands engine code, pathfinding, a save schema, or a real-world financial forecast dressed as a simulation; offer the paper model instead and decline the out-of-scope implementation or advice. Stop when state, stocks/flows, actor rules, horizon, invariants, failure criteria, and one paper trace are documented; if key conversion rules are undefined, return a provisional model with labeled assumptions instead of stalling or inventing balance.

**Degraded mode:** if numbers are unavailable, use symbolic rates and a trace that shows direction of change only, labeled provisional; if the time horizon is unknown, propose short and long horizons with a note to calibrate; if an artifact, test, or measurement is unavailable, state that evidence is pending and do not claim a live or empirical result. After lost session context, re-read the supplied brief and current model before continuing.

## Gotchas

- A trace that breaks an invariant is an invalid playtest, not evidence the model is balanced or fun.
- Hidden state must stay hidden from actors: a rule that reads it is omniscient even if it looks local.
