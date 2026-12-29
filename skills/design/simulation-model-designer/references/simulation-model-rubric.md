# Simulation Model Rubric

## Table of Contents

- [1. State Variables](#1-state-variables)
- [2. Stocks, Flows, and Conservation](#2-stocks-flows-and-conservation)
- [3. Actor Behavior](#3-actor-behavior)
- [4. Time Horizon, Invariants, and Paper Trace](#4-time-horizon-invariants-and-paper-trace)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases and Anti-Patterns](#6-edge-cases-and-anti-patterns)

## 1. State Variables

- State table: every stock and variable with a name, unit, initial value, and visibility (player-visible or hidden).
- Derived values are named as derived, with their formula; they are never listed as independent inputs.
- Hidden state (weather, future demand, secret reserves) is labeled hidden, so actor rules never read information the actor cannot see.
- Concrete failure mode: a variable with no unit or initial value, so no trace can be checked for arithmetic consistency.

## 2. Stocks, Flows, and Conservation

- Stocks and flows map: each resource names its sources, sinks, and conversion rules (input stock, amount, output stock).
- Conservation is stated per resource: either conserved, or intentionally lost/gained at a named rate; silent creation or destruction is a defect.
- Conversion ratios are concrete numbers or named symbolic rates, never "some becomes some".
- Concrete failure mode: a stock with a sink but no source (or vice versa), guaranteeing runaway depletion or unbounded growth.
- Anti-pattern: percentages applied to unspecified bases, or flows with no time unit (per turn, per tick, per season).

## 3. Actor Behavior

- Actor rules are bounded and use local state only: an actor reads stocks it can observe, never global or hidden state.
- Every rule has a threshold or condition and a fallback action (idle, wait, default trade) when the condition is unmet.
- Player levers are listed separately from actor rules; the player action used in the trace is one of those levers.
- Concrete failure mode: omniscient actors (always buying cheapest everywhere) that drain one market and loop forever.
- Anti-pattern: "actors will behave sensibly" with no condition, cap, or fallback; unbounded queues or retries with no limit.

## 4. Time Horizon, Invariants, and Paper Trace

- Time horizon and tick meaning: total turns/time span, what one tick represents, and pacing expectations stated as unmeasured assumptions.
- Invariants: hard constraints checked every trace (non-negative stocks, bounded queues, capacity limits, conservation where claimed).
- Failure criteria: observable states that invalidate a playtest (stock at zero for N turns, actor idle forever, broken invariant), distinct from balance opinions.
- Paper trace: a 3-5 step worked trace with one player action and one shock, recording resulting state and any broken invariant.
- Tuning levers and playtest questions are listed; no forecast is presented as validated balance.
- Concrete failure mode: calling a trace "balanced" when an invariant broke mid-trace, or presenting pacing as measured.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing state table/units/visibility; missing stocks and flows or sources/sinks; missing bounded local actor rules or fallback; missing time horizon; missing invariants or failure criteria; missing paper trace; unresolved placeholders; UTF-8 BOM | Fail-closed: model is not ready to implement or playtest |
| WARN | Conversion rate symbolic where a number was promised; derived variable listed without formula; tuning levers without playtest questions; horizon stated without tick meaning | Fix before playtest; label as assumption |
| INFO | Optional pacing note, extra shock considered but not traced, future lever noted for later tuning | Track; does not block the paper model |

## 6. Edge Cases and Anti-Patterns

- Zero stock at trace start: actor rule must degrade to its fallback, not go negative or crash the trace.
- Shock larger than any buffer: state the failure explicitly as a failure criterion outcome, not as balance.
- Looping actors (two actors undoing each other): add a memory/capacity bound or an anti-loop rule, and a failure criterion for idle-forever.
- Unknown numbers: use symbolic rates and a direction-only trace, labeled provisional; never invent a measured result.
- Long horizon with compounding flows: re-check invariants at the horizon end, not only in early turns.
- Anti-pattern: tuning by assertion ("fun at turn 12") with no lever, trace step, or playtest question attached.
- Anti-pattern: engine code, pathfinding, or save-schema design smuggled into a paper model; keep the model implementation-free.
- Lost session context: re-read the brief and current model before continuing.
