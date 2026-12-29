# Strategy Opponent Rubric

## Table of Contents

- [1. Bounded Policy Rules](#1-bounded-policy-rules)
- [2. Information Fairness Checks](#2-information-fairness-checks)
- [3. Counterplay and Difficulty Rules](#3-counterplay-and-difficulty-rules)
- [4. Scenario Test Rules](#4-scenario-test-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Bounded Policy Rules

- Strategic goal and win condition stated in one line; bounded action set and action budget (moves per round or turn) named explicitly.
- 3-5 priority rules or a small policy table: trigger, condition, action; fallback action when no rule fires.
- Anti-loop commitment: bounded retries, lockouts, or a reset condition so alternating moves cannot oscillate forever.
- `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` anywhere in the spec: the gate fails.
- Concrete failure modes: unbounded action set; no fallback (stalls when no trigger fires); every rule fires every turn with no budget.
- Anti-pattern: difficulty by extra resources, free moves, or hidden information instead of bounded levers.

## 2. Information Fairness Checks

- Decision inputs split into visible state, remembered events, and hidden state; forbid peeking at hidden information unless explicitly granted.
- Fairness map: what the player can infer, what stays hidden, and how the opponent signals intent (stance marker, rally marker, one-round announcement).
- Concrete failure modes: targets the weakest hidden unit; reveals no intent before a swing move; reads opponent-only state to choose actions.
- Anti-pattern: any hidden-state read without an explicit grant and a player-visible tell, however plausible it feels.

## 3. Counterplay and Difficulty Rules

- At least two distinct player answers per policy rule (escort, contract, alliance, decoy, feint, early attack).
- Overextension failure case per rule: a state where the opponent's own rule beats itself.
- Difficulty via bounded levers only: planning horizon, risk tolerance, reaction delay, combo threshold, bluff frequency; never added resources or hidden peeks.
- First-match readability test: a new player can predict the signature move after one match.
- Concrete failure mode: a single counterplay that is frame-perfect or resource-gated; difficulty raised by granting extra moves or resources.

## 4. Scenario Test Rules

- Three scenario tests minimum: opening, midgame, and losing; each names inputs, expected policy behavior, and player counterplay.
- Regression check for stalemates and loops: repeated identical states must trigger commitment, lockout, or fallback progress.
- Losing-position case confirms no hidden peek and no resource catch-up cheat under pressure.
- Concrete failure mode: tests cover only winning positions; the loop case dismissed as something players will not do.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing strategic goal, bounded actions, information model, policy rules, fallback, counterplay, difficulty levers, or scenario tests; hidden-information peek or resource-cheat difficulty | Fail verifier on missing items; block shipment on review-found peek or cheat |
| WARN | Single counterplay per rule; intent signaled late or ambiguously; loop commitment unbounded; first-match readability untested | Close before playtest |
| INFO | Abstract actions awaiting mapping to concrete verbs; relative difficulty levers awaiting calibration | Track to closure |

## 6. Edge Cases

- Unknown rules or action set -> abstract actions (expand, defend, feint) marked for mapping; provisional policy with explicit assumptions.
- Absent difficulty tier -> relative levers plus a calibration test; never invent absolute balance numbers.
- Defensive or baiting player -> commitment plus decoy counterplay keeps the match resolvable.
- Lost session context -> re-read the supplied brief and current decisions before continuing.
