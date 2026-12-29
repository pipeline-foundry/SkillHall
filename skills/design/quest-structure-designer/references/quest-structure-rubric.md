# Quest Structure Rubric

## Table of Contents

- [1. Premise and Bounded Constraints](#1-premise-and-bounded-constraints)
- [2. Objectives, Prerequisites, and State Transitions](#2-objectives-prerequisites-and-state-transitions)
- [3. Optional Branches](#3-optional-branches)
- [4. Failure and Recovery](#4-failure-and-recovery)
- [5. Pacing and Reward Links](#5-pacing-and-reward-links)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Premise and Bounded Constraints

- Capture the supplied premise, player fantasy, quest goal, target session length, content limits, available mechanics, and tone/platform constraints; mark unstated details as provisional assumptions.
- Never invent lore, mechanics, economy values, or durations not supplied by the brief; list each assumption with the check that would settle it.
- Concrete failure modes: no observable completion condition; no bound on duration or mechanics; invented abilities or reward values presented as supplied facts.

## 2. Objectives, Prerequisites, and State Transitions

- Name one primary objective, its observable completion condition, and the prerequisites or locks that gate entry.
- Provide a state table or linked state-transition map with explicit entry and exit conditions for every objective and state; at least three enumerated paced beats or stages and at least two transition links.
- Every state must be reachable from an entry and lead to an exit or a documented recovery route.
- Concrete failure modes: an objective with no completion test; a prerequisite that appears only in prose; a state with no exit; a transition map of unlinked sentences.

## 3. Optional Branches

- Specify at least one optional branch with an explicit unlock condition, payoff, and effect on the main path, plus a rejoin point back to the main path.
- An optional branch may add a shortcut, ally, or reward, but must never skip a required beat or strand the player off the main path.
- Concrete failure modes: a branch with no unlock trigger, no payoff, or no rejoin; a branch that bypasses the primary objective; an optional choice that dead-ends the quest.

## 4. Failure and Recovery

- Enumerate each failure state and its observable fail condition, then pair it with a recovery route: retry from checkpoint, alternate approach, or partial progress.
- State explicitly how dead ends and soft-locks are prevented, including what happens when both a retry and the alternate approach fail.
- Concrete failure modes: "quest fails and cannot be retried"; a death or missed deadline with no fallback; recovery that discards all progress without a route back; a soft-lock hidden in an optional branch.

## 5. Pacing and Reward Links

- Sequence at least three enumerated pacing beats or stages with numeric time estimates from supplied benchmarks or clearly labelled provisional estimates; state the target session length when supplied.
- Link rewards to challenge and risk, name the reward roles by risk tier when economy values are not supplied, and check for duplicate farming or repeatable reward exploits.
- List assumptions and open questions with an owner; do not present an unrun paper check as a playtest result.
- Unresolved `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER`, or a UTF-8 BOM in the deliverable: the verification gate fails.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM, any TBD/TODO/FIXME/XXX/PLACEHOLDER, or missing premise constraints, primary objective, completion condition, prerequisites, state table, entry or exit condition, optional branch, branch unlock, payoff, rejoin, failure state, recovery route, no-dead-end check, pacing beats, numeric beat durations, transition links, reward link, farming check, or assumptions | Fail the spec; revise before implementation or playtest depends on it |
| WARN | No numeric target session length; no explicit risk-tier link between challenge and reward; no owner for open questions | Fix in the next revision; do not present the quest as final |
| INFO | Provisional assumptions labelled; relative pacing proposed when benchmarks are unknown; reward roles described instead of invented economy values | Track to closure with a paper or playtest check |

## 7. Edge Cases

- Premise or duration missing: publish a provisional core skeleton with stated assumptions rather than inventing lore or timings.
- Reward economy unspecified: describe reward roles by risk tier only; never fabricate gold, XP, or drop rates.
- Optional ally or alternate route fails too: keep a lower-reward fallback to the quest giver or an earlier checkpoint so the quest remains completable.
- Timed failure and optional branch interact: state whether the branch can avert the deadline and what reward is forfeited on recovery.
- Conflicting requirements: surface the tradeoff and choose the conservative structure with a named open question.
- Lost session context: re-read the supplied brief, state table, and recovery decisions before continuing.
