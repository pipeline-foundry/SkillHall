# Game Monetization Model Rubric

## Table of Contents

- [1. Evidence and Scenario Basis](#1-evidence-and-scenario-basis)
- [2. Model Comparison and All-in Cost](#2-model-comparison-and-all-in-cost)
- [3. Fairness, Progression, and Competitive Separation](#3-fairness-progression-and-competitive-separation)
- [4. Trust and Dark-Pattern Rejections](#4-trust-and-dark-pattern-rejections)
- [5. Break-Even Arithmetic](#5-break-even-arithmetic)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Evidence and Scenario Basis

- Observed inputs are separated from assumptions and unknowns, each observed number carrying a source and date.
- Every price names its currency, every unit figure names its period basis (paid units per week, month, quarter, or year), and every cost names its fee, tax, refund, variable, or fixed basis.
- Fee and refund bases are stated separately and are not double-counted; whether refunds are netted before the platform fee is recorded as an open question with an owner.
- Scenario numbers are labelled an offline hypothesis or scenario, never a forecast; "expected revenue", "will earn", or "guaranteed" claims fail the gate.
- Concrete failure mode: invented units, churn, conversion, or price-test results presented as observed evidence.

## 2. Model Comparison and All-in Cost

- Two to four original models are compared (premium, premium plus expansion, free demo to premium, cosmetic supporter pack, subscription), each with player value, trust impact, and a reason to reject the alternatives.
- All-in cost for the player: base game plus expansions plus optional extras, with the complete base-game scope stated so paid content cannot read as withheld content.
- All-in cost for the developer: platform and payment fees, refunds, taxes where applicable, infrastructure and cloud, tooling, support, and ongoing content cadence.
- Regional pricing, territory, and localization differences are noted; an unconfirmed regional price list stays an assumption.
- Concrete failure mode: a subscription or expansion model priced on the base price alone while cloud, support, and content cadence are left out.

## 3. Fairness, Progression, and Competitive Separation

- Paid content is classified: cosmetic, convenience, content, or advantage. Power, progression speed, XP boosts, and purchasable advantage are rejected.
- Paid convenience must grant no mechanical benefit over a non-paying player; any convenience that shortens a competitive grind is an advantage.
- Where PvP, ranked play, leaderboards, or esports scope exists, competitive separation or matchmaking separation is stated; where it does not, that absence is recorded.
- Demo boundaries state session length and what the full game adds, so the demo cannot promise content the base game withholds.
- Concrete failure mode: "cosmetic only" claimed while the paid pack quietly contains progression, stats, or unlocks.

## 4. Trust and Dark-Pattern Rejections

- Reject hidden odds, paid randomized rewards and loot boxes, escalating-spend ladders, artificial scarcity, and FOMO or timed-offer pressure.
- Reject gambling, wagering, sweepstakes, and regulated mechanics; this rubric gives no legal, tax, or payment-integration advice.
- Publish fixed pack contents, prices, and all-in player cost up front; hiding costs, fees, or odds from players is a blocker.
- Concrete failure mode: limited-time pressure plus escalating spend used to raise ARPPU, with odds withheld from the player.

## 5. Break-Even Arithmetic

- Contribution per paid unit is price after the stated fee and refund bases, minus variable cost per unit; the basis arithmetic is shown, not just the result.
- For positive contribution, break-even units are the ceiling of fixed costs divided by contribution per paid unit.
- With nonpositive contribution there is no finite break-even under those assumptions; claiming one is a blocker.
- Scenario tables show units, contribution, fixed costs, and margin, with non-observed values labelled assumptions.
- Concrete failure mode: break-even units that do not reconcile with the stated fixed costs and contribution, or fees applied twice.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing observed/assumption separation; missing currency price, unit, fee, or refund basis; dark pattern or paid advantage present; forecast claim; placeholder or UTF-8 BOM; break-even mismatch | Fail closed: fix the memo and re-run the verifier before any decision use |
| WARN | No regional or territory note; open questions without owners; no verification test with a stated denominator | Close before player-facing use; record owner and denominator |
| INFO | Hypotheses to test, re-pricing triggers, post-launch review dates | Track as open items; do not present as evidence |

## 7. Edge Cases

- Missing price, currency, unit, cost, or fee basis: keep the scenario provisional and continue with qualitative comparison only.
- Contradictory evidence: show both cases, widen the range, and recommend a small priced or regional test with a stated denominator.
- No multiplayer scope: competitive separation is not applicable, but progression fairness still applies to paid content.
- Nonpositive contribution: report no finite break-even instead of dividing by a negative or zero number.
- Lost session context: re-read the supplied memo, observed inputs, and current decisions before continuing.
