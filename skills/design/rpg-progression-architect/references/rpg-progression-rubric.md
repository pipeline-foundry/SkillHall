# RPG Progression Rubric

## Table of Contents

- [1. Build Choice Rules](#1-build-choice-rules)
- [2. Growth, Leveling, and Bounds](#2-growth-leveling-and-bounds)
- [3. Abilities, Costs, and Economy Interplay](#3-abilities-costs-and-economy-interplay)
- [4. Safeguards: Softlock and Power Creep](#4-safeguards-softlock-and-power-creep)
- [5. Bounded Checks and Playtest Plan](#5-bounded-checks-and-playtest-plan)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Build Choice Rules

- A manageable set of build axes; each build enables a distinct play pattern and carries an explicit weakness.
- Choices are mutually exclusive or costly (points, slots, prerequisites, opportunity cost), so taking one option forecloses another.
- Failure modes: one strictly dominant build that is cheapest and strongest on every axis; choices that are cosmetic with no mechanical trade-off; more axes than the bounded complexity cap allows.
- Anti-pattern: presenting a build menu in which no option ever needs to be refused.

## 2. Growth, Leveling, and Bounds

- State the level or session horizon, level cap, stat range or band, per-level gains, and thresholds before proposing numbers.
- Name the curve shape (early acceleration, steady climb, late plateau) and its brake: diminishing returns, caps, or widening costs.
- Failure modes: unbounded infinite progression with no cap; dead-zone levels granting no meaningful gain or choice; invented starting stats presented as supplied inputs.
- Anti-pattern: a curve tuned only in total points, with relative power at milestones never compared.

## 3. Abilities, Costs, and Economy Interplay

- Every ability names an acquisition source, a cost type against a stated budget, prerequisites, and a respec or fallback path.
- Map loot, quest rewards, and currency as sources and sinks with conversion rules; each source needs a sink and each required sink a reachable source.
- Failure modes: source-without-sink inflation; sink-without-source gating; a required drop, key, or purchase with no repeatable fallback; one reward loop that trivially outpaces the cost budget.
- Anti-pattern: economy sections that list currencies and items but never state what couples them to progression.

## 4. Safeguards: Softlock and Power Creep

- Softlock check: no required resource, route, or reward can become unobtainable; every locked path has a fallback source or recovery path.
- Power-creep check: relative power is bounded across the whole horizon and compared at milestones (early, middle, late), not only at level cap.
- Failure modes: a bad build, spent currency, or missed drop permanently blocks required progress; late rewards multiply power past the stated stat band.
- Anti-pattern: safeguards named in prose but with no check, threshold, or fallback attached.

## 5. Bounded Checks and Playtest Plan

- Bounded checks verify each build at several levels against the stat cap and cost budget, and flag any dominant option.
- Playtest plan is observable: build diversity, choice regret, progression pacing, economy pressure, and recovery from a bad build.
- Label every claim `[supplied]`, `[assumption]`, `[not simulated]`, or `[unmeasured]`; an illustrative example never proves measured balance.
- Failure mode: simulation results reported without supplied inputs, or a playtest question missing so no check can pass or fail.
- `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` anywhere in the specification: the completeness gate fails.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing build choices or trade-offs; missing growth/leveling bounds or horizon; missing abilities/costs; missing loot/quest/economy interplay; missing softlock or power-creep safeguard; missing bounded checks and playtest plan; unresolved placeholder or UTF-8 BOM | Fail-closed: verifier exits 1; do not present the specification as complete |
| WARN | Assumption or illustrative number left unlabeled; diminishing returns or respec path unstated where gains plateau; a sink or source listed without its coupling | Fix or label before sign-off |
| INFO | Optional sinks listed without notes; flavor rewards with no progression coupling; open questions that do not block the bounded slice | Track to closure; do not block the slice |

## 7. Edge Cases

- Missing numeric inputs -> qualitative skeleton marked `[not simulated]` plus a bounded check plan; never invent numbers to fill the table.
- No respec or catch-up path -> escalate; a bad-build recovery path is required before the specification is complete.
- Strict level cap conflicting with a required growth arc -> escalate with the conflict stated, rather than silently breaking either constraint.
- Single-currency economy -> still requires identifiable sources and sinks; one currency does not excuse an unmapped economy.
- Lost session context -> re-read the supplied specification and current decisions before continuing.
