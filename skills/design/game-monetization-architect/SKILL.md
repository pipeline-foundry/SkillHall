---
name: game-monetization-architect
description: "Compare sustainable game business models, premium and demo boundaries, expansions, supporter cosmetics and subscriptions with player value, transparent all-in cost, competitive fairness and explicit scenario assumptions. Use when designing or auditing game monetization, economy fairness, or offline price and unit scenarios. Do not use for regulated gambling or legal, tax, or payment advice, OSS or crypto monetization, copying another game, or presenting scenarios as real revenue forecasts."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Game Monetization Architect

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_monetization_plan.py` deterministic verifier, `references/monetization-model-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge. Outputs are decision drafts, not financial, legal, tax, or pricing advice.

Compare sustainable business models and offline price/unit scenarios for a supplied game, with transparent all-in cost, progression fairness, competitive separation, and observed inputs separated from assumptions.

## Inputs Expected

- Game brief: genre, modes, session and length, progression, multiplayer or competitive scope, audience, platforms, territories, age rating.
- Content plan: base game, demo boundary and length, expansions, cosmetics or supporter packs, server or cloud and tooling costs, content cadence.
- Commercial evidence with source and date: price, currency, platform fee, refunds, supplied price tests, units per period, conversion with denominator and window, churn, tax responsibility.
- Constraints: ethical red lines, accessibility, fairness, localization, budget, team capacity, payment provider status.
- Missing price, currency, unit, cost, fee, territory, or platform basis: keep the monetary scenario provisional and proceed qualitatively.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, content scope, cost inputs, and observed-versus-assumption ledger.
- `run_verifier` to execute `scripts/audit_monetization_plan.py` and record deterministic findings or pending checks.
- `verify_state` to mark OBSERVED, ASSUMED, or UNKNOWN and reject scenarios lacking a price and unit basis.
- `emit_report` to deliver the decision memo with options compared, all-in cost, fairness, scenario table, and open questions.

## Execution Protocol

1. Classify the request (model design, economy audit, scenario model, or dark-pattern review); hand off launch, PR, and storefront work, and any legal, payment, or open-source request.
2. List observed inputs with source and date, plus assumptions and unknowns; never fill a gap with an invented number.
3. Enumerate 2-4 original models (premium, premium plus expansion, free demo to premium, cosmetic supporter, subscription) with player value, all-in cost, trust impact, progression fairness, and competitive separation; record why alternatives were rejected.
4. Scan each model: no hidden odds, randomized paid rewards, pay-to-win, paid power or XP boosts, artificial scarcity, FOMO, timed pressure, or escalating spend; reject gambling and regulated mechanics.
5. Build the offline scenario table (price by paid units per defined period), stating fee, refund, tax, variable-cost, and fixed-cost bases separately so nothing is double-counted; label every non-observed value an assumption and the table a hypothesis, not a forecast.
6. Compute break-even as the ceiling of fixed costs divided by contribution per paid unit when contribution is positive; with nonpositive contribution report no finite break-even under those assumptions.
7. Check progression and fairness (cosmetic versus convenience versus advantage, demo scope), competitive separation or matchmaking where PvP or ranked scope exists, and all-in cost for player (base plus expansions plus extras) and developer (fees, infrastructure, support, cadence).
8. Emit the decision memo with trust risks and mitigations, rejected patterns, open questions with owners, verification tests with denominators, and handoffs; state empirical effectiveness is unmeasured when relevant.

## Failure Modes / Anti-Patterns

- Fabricated revenue, units, churn, conversion, or test results, or a scenario presented as a forecast: STOP the numerical claim.
- Missing currency price, unit period, fee, refund, or cost basis, or fees and refunds double-counted.
- Hidden odds, loot boxes, escalating spend, artificial scarcity, FOMO, pay-to-win, or paid progression boosts.
- No observed-versus-assumption separation, no fairness classification, or competitive scope with no separation rule.
- Prices or regional lists invented instead of left as labelled assumptions with an owner.
- Leaving `TBD`/`TODO`/`FIXME` placeholders in a memo presented for a decision.

## Worked Example

Raw brief: "Premium single-player game at USD 19.99, planned expansion, platform fee 30 percent, refunds 5 percent, no price-test data. Compare models and show break-even without forecasting."

Memo excerpt: Decision status: DRAFT. Observed inputs: price USD 19.99, fee 30 percent, refunds 5 percent, each with source and date. Assumptions: paid units per month 1,000 / 3,000 / 8,000, expansion attach 20 percent. Options: premium only, premium plus expansion, premium plus cosmetic supporter pack with published fixed contents. Scenario (offline hypothesis, not a forecast): fee and refund bases deducted separately, contribution USD 12.99 per unit, fixed costs USD 40,000, break-even 3,080 paid units per month. All-in cost stated for player and developer; paid content cosmetic only, no gameplay advantage, no randomized rewards.

Fixture check: given `fixtures/monetization-memo-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/monetization-memo-bad.md` (TBD status, hidden odds, loot boxes, escalating spend, paid XP boost, forecast claim, missing bases and fairness) it emits `RESULT: FAIL` including `placeholder`, `missing-decision-status`, `hidden-odds`, `loot-box`, `escalating-spend`, `paid-power-boost`, and `forecast-claim` blockers, exit code 1.

## Output Contract

- Decision memo: decision_status (READY/DRAFT/STOP), request type, observed inputs with source and date, assumptions, and unknowns.
- Options compared (2-4) with player value, recommended model or none, and rejected models with reasons.
- All-in cost for player and for developer, with fee, refund, tax, variable, and fixed bases separated.
- Progression and fairness classification, competitive separation where applicable, trust risks, and rejected patterns.
- Scenario table (price, currency, unit basis, fees, direct costs, break-even, range) labelled an offline hypothesis, not a forecast or legal advice.
- Open questions with owners, verification tests with stated denominators, and handoffs (for example launch or PR work to ops/game-launch-strategist).

## Verification Before Finishing

- Run `python scripts/audit_monetization_plan.py <memo.md> --format text --dry-run` on the draft memo and confirm exit code 0 (decision status present, observed and assumed inputs separated, currency price and unit basis stated, fee and refund bases stated, all-in cost for player and developer present, fairness classified, scenario labelled a hypothesis, break-even reconciles, no dark patterns, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_monetization_plan.py`, `references/monetization-model-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/monetization-memo-good.md`, `fixtures/monetization-memo-bad.md`.

## Stop / Escalate / Degraded Mode

STOP and escalate on any request for legal or tax advice, payment integration or refund policy, gambling, wagering, sweepstakes, or loot-box odds design; on monetizing open-source software or crypto/NFT schemes; on copying another game's protected assets or authored content; or on fabricating revenue, units, churn, conversion, or test results, or hiding costs, fees, or odds from players. Offer a transparent fixed-content alternative and hand legal or payment work to the responsible owner.

Stop numerical claims lacking a price, unit, cost, or fee basis, and do not claim competitive fairness without the design checks and playtest evidence to support it.

**Degraded mode:** if inputs are partial, deliver a labelled scenario skeleton and decision tree with hypotheses to test and owner approval required before player-facing use; if evidence is contradictory, show both cases, widen the range, and recommend a small priced or regional test with a stated denominator. If an artifact or measurement is unavailable, state that evidence is pending instead of inventing a number. After lost session context, re-read the supplied memo and current decisions before continuing.

## Gotchas

- A scenario with invented units and a confident total is still a guess; the label, basis, and denominator are part of the deliverable.
- "Cosmetic only" fails the moment a pack carries progression, stats, or unlocks; classify by effect on play, not by the label on the store page.
