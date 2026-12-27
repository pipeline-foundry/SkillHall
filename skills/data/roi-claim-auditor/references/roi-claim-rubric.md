# ROI Claim Rubric

## Table of Contents

- [1. Claim Decomposition](#1-claim-decomposition)
- [2. Required Model Evidence](#2-required-model-evidence)
- [3. Arithmetic and Scenario Rules](#3-arithmetic-and-scenario-rules)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Claim Decomposition

- Record every numeric claim with its locator, exact figure, units, time horizon, and population; an unqualified headline such as "Save 45%" is never self-validating.
- Separate savings percentages (reduction against a stated baseline cost) from net ROI percentages (((benefit - cost) / cost) x 100) and from return multiples (benefit / cost).
- State which scenario the headline reports: downside, base, or upside; "up to X%" must match the genuine modeled maximum with its conditions disclosed.

## 2. Required Model Evidence

- Denominator: baseline volume, headcount, hourly labor rate, or baseline cost that converts a percentage into dollars, with the population named explicitly.
- Time window: start and end or duration for both the benefit stream and the cost outlay; multi-year claims must state discounting status.
- Cost basis: total cost of ownership including license/subscription, implementation/integration, data migration, training/onboarding, and internal admin hours, each with an amount or an explicit zero justification.
- Attribution evidence: cohort sample size, controlled pre/post measurement, or documented causal basis linking the quantified benefit to the product rather than to seasonality or other initiatives.
- Sensitivity range: downside, base, and upside scenario inputs and outputs so the headline can be checked against the distribution, not a single best case.

## 3. Arithmetic and Scenario Rules

- Recompute net ROI from explicit inputs and check the headline against the recomputed base value within 1.0 percentage point; any unbacked ROI percentage is a blocker.
- Verify payback months only from a stable monthly net cash flow; state the formula used (upfront plus Year-1 cost divided by monthly net savings) and avoid mixing gross savings with net cash flow.
- Check double counting: the same saved hours cannot be claimed as both labor cost reduction and new revenue capacity without separate revenue realization evidence.
- Compare headline population to baseline population: a 50,000-invoice enterprise baseline does not support an all-small-business headline.

## 4. Anti-Patterns

- Reverse-engineering a plausible financial model to justify a predetermined headline figure.
- Omitting implementation, migration, training, or admin costs from the denominator of ROI.
- Rounding a downside net loss (for example -12% ROI) into an "up to" positive savings claim without disclosing the loss scenario.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in a claim packet presented for legal or public review.
- Shipping UTF-8 BOM-prefixed claim packets that break downstream parsers.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM; unresolved placeholder; missing denominator; missing time window; missing TCO cost basis or cost categories; missing attribution evidence; missing sensitivity range; missing formula; unbacked or unreconcilable ROI percentage; net ROI / multiple confusion | Fail closed: `audit_roi_claim.py` exits 1; withdraw or narrow the claim |
| WARN | Discount rate omitted for multi-year horizon; payback formula unstated; upside headline lacks "up to" qualifier | Correct copy before publication |
| INFO | Sensitivity table formatting, optional cohort segment breakdown | Track without blocking |

## 6. Edge Cases

- Gross savings headline versus net ROI headline: label the basis explicitly and do not compare a gross percentage to a net ROI recomputation.
- Multi-year undiscounted model: report the undiscounted cumulative net benefit and state the horizon and absence of discounting; never imply present value.
- Hourly labor rate unavailable: express savings in hours first and mark dollar conversion `[UNRESOLVED]` until a rate is supplied.
- Model file unavailable: arithmetic on slide bullets is provisional, tagged `[ASSUMED-FROM-BULLETS]`, and external inputs remain unverified.
- Regulated industry offer (healthcare savings guarantee, investor material): escalate to finance and legal review regardless of arithmetic match.
