---
name: rpg-progression-architect
description: "Design character builds, leveling, abilities, costs, loot and quest rewards for original RPGs. Use when reviewing meaningful growth choices, progression pacing, softlocks, power creep and in-game economy tradeoffs with explicit inputs. Do not use for general fiction or dialogue editing, paid monetization, store pricing, or frame-loop programming."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# RPG Progression Architect

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_rpg_progression.py` deterministic verifier, `references/rpg-progression-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Design an original RPG progression slice: meaningful build choices, bounded leveling and ability costs, loot/quest/economy interplay, and softlock and power-creep safeguards, checked against explicit inputs rather than invented numbers.

## Scope

Use when designing or auditing character builds, leveling and abilities, progression pacing, loot and quest rewards, or in-game economy tradeoffs for an original RPG with a stated horizon and at least one bounded constraint. Do not use for general fiction or dialogue editing, paid monetization or store pricing, frame-loop or traversal programming, implementation code, or copying existing game systems or assets.

## Inputs Expected

- Required: RPG frame and power fantasy, available growth dimensions, level or session horizon, at least one bounded constraint (stat range, cost budget, loot frequency, or complexity cap), and a playtest question.
- Optional: starting stats, curve formula or table, economy sinks and sources, quest reward rules, telemetry or playtest data.

## Abstract Capability Contract

- `read_target` to extract supplied numbers and rules, identify growth dimensions and economy flows, and mark missing constraints.
- `run_verifier` to execute `scripts/audit_rpg_progression.py` and record deterministic findings on the draft specification.
- `verify_state` to preserve provenance and distinguish supplied inputs, assumptions, and unmeasured claims.
- `emit_report` to deliver build choices, growth and leveling, abilities and costs, progression curve, loot/quest/economy interplay, safeguards, bounded checks, and a playtest plan.

## Execution Protocol

1. Restate supplied numbers, horizon, and constraints; mark assumptions. Do not invent starting data.
2. Define a manageable set of build axes with meaningful mutually exclusive or costly choices; each build enables a distinct play pattern and carries an explicit weakness.
3. Specify leveling and growth: per-level gains, thresholds, diminishing returns or caps, and the intended curve shape, kept as a proposal rather than a universal law.
4. Define abilities and costs: acquisition source, cost type, cooldown or opportunity cost, prerequisites, and respec or fallback. Avoid one strictly dominant ability.
5. Map loot, quest, and economy interplay: sources, sinks, conversion rules, and coupling to progression. Flag loops that create runaway power or currency.
6. Add safeguards: softlock checks (no required resource can become unobtainable) and power-creep checks (bounded relative power across the horizon), plus catch-up or recovery paths.
7. Run bounded checks at several levels against the stated caps and budgets, and define an observable playtest plan. If numeric inputs are absent, give a bounded check plan with explicit variables instead of results.
8. Review the model against the stated constraints; never claim balance is proven by an illustrative example.

## Failure Modes / Anti-Patterns

- A single dominant build that is cheapest and strongest on every axis, with no trade-off or explicit weakness.
- Unbounded or endless growth with no level cap, stat band, or diminishing returns, so relative power runs away.
- Dead-zone levels that grant no meaningful choice or gain, breaking progression pacing.
- A required resource, drop, or purchase that can become unobtainable, creating a softlock with no fallback source.
- Economy sources without sinks (inflation) or sinks without sources (gating), and loot or quest rewards coupled so one loop trivially breaks progression.
- Presenting an illustrative simulation as measured balance, or leaving `TBD` / `TODO` / `FIXME` placeholders in a specification presented as complete.

## Worked Example

Raw brief: "Design a progression slice for a small party RPG: levels 1-10, a bounded stat range, ability costs, loot and quest rewards, and safeguards against softlocks and power creep."

Specification excerpt: Build choices: Vanguard, Trickster, and Warden axes; each build picks two of three mutually exclusive talents and carries an explicit weakness. Growth/leveling: level cap 10 within a 6-hour horizon, stat range 1-20, faster early gains with a plateau after level 7. Abilities/costs: unlocks from trainers or quest flags, cost budget 10 points at level 10, respec for one rare token. Loot/quest/economy interplay: quests supply training tokens, loot supplies materials, and sinks are training, repair, and respec. Safeguards: a softlock check requiring a repeatable fallback source for every required resource, and a power-creep check bounding relative power across levels 1-10. Bounded checks: verify every build at levels 1, 5, and 10 against the cost budget and stat cap. Playtest plan: build diversity and choice regret, with players naming the weakness they accepted.

Fixture check: given `fixtures/progression-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/progression-bad.md` (vague leveling, no builds or bounds, no costs or safeguards, unresolved placeholder) it emits `RESULT: FAIL` with blockers including `missing-build-choices`, `missing-growth-leveling`, `missing-abilities-costs`, `missing-softlock-safeguard`, `missing-power-creep-safeguard`, and `placeholder`, exit code 1.

## Output Contract

- Markdown sections: Build choices, Growth/leveling, Abilities/costs, Progression curve, Loot/quest/economy interplay, Safeguards, Bounded checks, Playtest plan, Risks, and Open questions.
- Tables for builds, growth, abilities and costs, economy flows, safeguards, and checks, where numbers are supplied.
- Separate `[supplied]`, `[assumption]`, `[not simulated]`, and `[unmeasured]` labels; never present an illustrative simulation as measured balance.
- End with `Verifier: PASS|STOP|DEGRADED`, a one-line reason, and the next input needed. A PASS means the stated design and bounded checks are complete; it does not establish empirical balance.

## Verification Before Finishing

- Run `python scripts/audit_rpg_progression.py <progression.md> --format text --dry-run` on the draft specification and confirm exit code 0 (build choices and trade-offs present, growth bounded by a horizon or cap, abilities and costs defined, loot/quest/economy interplay mapped, softlock and power-creep safeguards present, bounded checks or playtest plan included, no unresolved placeholders, no UTF-8 BOM).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_rpg_progression.py`, `references/rpg-progression-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/progression-good.md`, `fixtures/progression-bad.md`.

## Stop / Escalate

STOP if the required frame, horizon, bounded constraint, or playtest question is missing; if asked for narrative or dialogue editing, monetization or store pricing, or unconstrained infinite progression without a complexity cap; or if asked to simulate a curve or economy without supplied starting stats, rewards, or costs. Decline the out-of-scope request and offer the bounded progression specification instead.

Escalate when constraints conflict (for example a strict level cap versus a required growth arc), when no safe respec or catch-up path exists, or when a proposed simulation lacks input values.

## Degraded-Mode Fallback

**Degraded mode:** without numeric inputs, return a qualitative progression skeleton and a fill-in checklist, marking quantitative claims `[not simulated]`; without playtest access, provide a proxy test plan marked `[unmeasured]`; with partial constraints, give a bounded range analysis stating exactly which missing inputs would change the recommendation. Do not fabricate validation or meta data. After lost session context, re-read the supplied specification and current decisions before continuing.

## Gotchas

- An illustrative table that looks balanced on paper is not measured balance; bounded checks and playtests, not confidence, carry the claim.
- A build with no weakness is not a choice; every strong axis needs a cost, a lockout, or a counter-play weakness.
