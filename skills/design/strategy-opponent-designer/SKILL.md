---
name: strategy-opponent-designer
description: "Design and audit paper opponents for strategy games: bounded decision policies, information fairness, counterplay, and difficulty tests for a rival, faction, or strategic adversary. Use when creating a new AI rival, faction, or strategic adversary, or reviewing an opponent policy for readability and fairness. Do not use for implementation AI or pathfinding code, tech-tree and unit-progression design, or advice on real-world strategy, markets, or military operations."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Strategy Opponent Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_strategy_opponent.py` deterministic verifier, `references/strategy-opponent-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Design or audit a paper opponent for a strategy game: a rival, faction, or strategic adversary with a bounded decision policy, an information-fairness map, mapped counterplay, bounded difficulty levers, and scenario tests, before any implementation begins.

## Inputs Expected

- Opponent fantasy, strategic goal, win condition, bounded action set, and action budget.
- Player options, decision inputs (visible state, remembered events, hidden state), and the information model.
- Target difficulty tier, match length, and any granted hidden-information exceptions.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_strategy_opponent.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the opponent spec, policy table, fairness and counterplay map, difficulty levers, and scenario tests with evidence and next actions.

## Execution Protocol

1. State the opponent's strategic goal, win condition, and bounded action budget in one line; flag unknown rules.
2. List decision inputs: visible state, remembered events, and hidden state; forbid peeking at hidden information unless explicitly granted.
3. Write 3-5 priority rules or a small policy table: trigger, condition, action, and a fallback when no rule fires; add a bounded commitment or lockout so the policy cannot loop forever.
4. Check information fairness: mark what the player can infer, what stays hidden, and how the opponent signals intent before a swing move.
5. Map counterplay for each policy rule; ensure at least two distinct player answers and a failure case where the opponent overextends.
6. Assign difficulty via bounded levers such as horizon, risk tolerance, and reaction delay, not cheating resources; state a first-match readability test.
7. Provide three scenario tests: opening, midgame, and losing; add a regression check for stalemates or loops.

## Failure Modes / Anti-Patterns

- No strategic goal, bounded actions, or action budget: an unbounded opponent that can always answer everything.
- Hidden-information peek (targeting the weakest hidden unit, reading opponent-only state) without an explicit grant and a player-visible tell.
- No priority rules, policy table, or fallback, so the policy stalls or improvises when no trigger fires.
- No counterplay map, or a single frame-perfect counter, making the opponent unreadable or unbeatable.
- Difficulty raised by extra resources, free moves, or hidden peeks instead of bounded levers.
- No opening/midgame/losing scenario tests, or no loop/stalemate regression check, leaving oscillation undetected.
- Leaving `TBD`/`TODO` placeholders or assumed rules in a spec presented as final.

## Worked Example

Raw brief: "Design a rival merchant guild for a 20-minute trade-route game. It can undercut, blockade, or propose a truce. Mid difficulty, must be readable and not cheat."

Spec excerpt: Strategic goal: control two of three trade routes (win condition); bounded actions are undercut, blockade, or propose a truce, with an action budget of two moves per round. Decision inputs: visible state (route ownership, escorts, last-round prices) and remembered events (one broken truce); hidden state (contracts, cash) is never read. Priority rules (policy table): blockade an undefended route, undercut by 10% after two undercuts, propose a truce when losing two routes. Fallback: undercut the cheapest route. The guild signals intent by announcing a blockade one round early. Counterplay: escort, contract, or alliance, plus an overextension failure when blockading without reserves. Difficulty levers: horizon, risk tolerance, and truce memory, never added resources; first-match readability test included. Scenario tests: opening, midgame, and losing, with a no-loop regression check at zero cash.

Fixture check: given `fixtures/opponent-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/opponent-bad.md` (vague reactive captain, no goal, policy, fairness map, counterplay, difficulty, or tests) it emits `RESULT: FAIL` with `missing-strategic-goal`, `missing-bounded-actions`, `missing-information-model`, `missing-policy-rules`, `missing-fallback`, `missing-counterplay`, `missing-difficulty-levers`, and `missing-scenario-tests` blockers, exit code 1.

## Output Contract

- Opponent spec header: strategic goal, win condition, bounded action set, and action budget stated in one line.
- Policy table with priority rules (trigger, condition, action), fallback, and anti-loop commitment.
- Information fairness map (visible, remembered, hidden; intent signals) and counterplay map with an overextension failure case.
- Difficulty levers by tier without resource cheating, plus a first-match readability test.
- Three scenario tests (opening, midgame, losing) and a stalemate/loop regression check.

## Verification Before Finishing

- Run `python scripts/audit_strategy_opponent.py <opponent.md> --format text --dry-run` on the draft spec and confirm exit code 0 (strategic goal and bounded actions present, decision inputs and hidden-state limits explicit, policy rules with fallback, counterplay and difficulty levers named, scenario tests defined, no unresolved placeholders).
- Re-run with `python scripts/audit_strategy_opponent.py <opponent.md> --format json --dry-run` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_strategy_opponent.py`, `references/strategy-opponent-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if the strategic goal, bounded action set, rules, or information model are missing, if the policy requires reading hidden information without an explicit grant, or if difficulty depends on added resources; publish a provisional spec with explicit assumptions instead of inventing rules, and never present hidden peeks or resource bonuses as difficulty levers.

If the action set is unknown, use abstract actions such as expand, defend, and feint, marked for mapping to concrete verbs; if the difficulty tier is absent, define relative levers and a calibration test rather than absolute balance numbers.

**Degraded mode:** if game rules, player options, or difficulty targets are incomplete, publish a provisional policy listing each missing input as an assumption instead of claiming measured balance; if an artifact or test result is unavailable, state that evidence is pending. After lost session context, re-read the supplied brief and current decisions before continuing.

## Gotchas

- A policy that peeks at hidden state is cheating however strong its win rate looks; fairness is a property of the input list, not of outcomes.
- Difficulty by resources feels easy to tune and reads as fraud in play; bounded levers (horizon, risk, delay) scale challenge without breaking the fairness map.
