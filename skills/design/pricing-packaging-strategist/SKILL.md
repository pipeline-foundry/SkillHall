---
name: pricing-packaging-strategist
description: Compare and design transparent SaaS or product pricing plans, entitlements, upgrade boundaries, value and cost scenarios, and pricing experiments from supplied constraints. Use when evaluating packaging, feature gating, or a pricing test with explicit assumptions, margin treatment, and guardrails. Do not use for investment, tax, accounting, or legal advice, open-source support pricing, or game-specific monetization.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  category: "design"
  tags: "pricing,packaging,saas-plans,feature-gating,pricing-experiments"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Pricing Packaging Strategist

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_pricing_packaging.py` deterministic verifier, `references/pricing-packaging-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Design or audit transparent SaaS or product plans, entitlements, upgrade boundaries, value and cost scenarios, and pricing experiments before a price ships.

## Inputs Expected

- Current plans, headline prices with currency and billing period, entitlements, target users, and cost-to-serve or usage data, if supplied.
- Target segment value drivers, buyer constraints, and governance needs (single sign-on, audit logs, role controls, support levels) that might justify an upgrade boundary.
- Experiment constraints, billing and renewal rules, and review requirements for tax, contract, or regulated pricing.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_pricing_packaging.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the plan matrix, scenario calculations, experiment design, and transparency notes with evidence and next actions.

## Execution Protocol

1. Build a plan matrix with one row per priced plan: price, currency, billing period, entitlement set, target user, and cost driver; flag missing cost or usage data instead of inventing it.
2. Choose a single value metric that tracks perceived customer value and cost exposure, then test it for gaming and for double-charging the same unit of value.
3. Map entitlements to customer jobs and set each upgrade boundary at a specific trigger: a usage ceiling, a governance entitlement, a support level, or a seat count.
4. Write two or three scenarios (light user, heavy user, upgrade-trigger customer) showing stated assumptions, unit counts, unit cost, price, gross margin, and the resulting decision; show the arithmetic, not only the conclusion.
5. Check margin, fairness, and transparency; reject hidden fees, false scarcity, a price revealed only at checkout, and a preselected annual plan without explicit labeling.
6. Design a pricing experiment with a falsifiable hypothesis, arms, exactly one primary metric, guardrail thresholds with a stop rule, and a decision threshold registered before the test runs; or state an explicit no-test recommendation.
7. Record assumptions, evidence gaps, and open questions, and route tax, contract, and regulated pricing questions to finance or legal review; never present the result as professional advice.

## Failure Modes / Anti-Patterns

- Plans described in prose only, with no priced plan matrix, so entitlement gaps between tiers are invisible.
- No named value metric, or a metric that can be gamed or that charges twice for one unit of value.
- An arbitrary feature wall (for example, gating a security baseline where governance needs are unchanged) that reads as punitive rather than value-based.
- Scenarios without stated assumptions or visible arithmetic, or a heavy-user scenario whose cost exceeds revenue with no upgrade or metering path.
- A firm price asserted without cost-to-serve data, instead of provisional bands with a sensitivity range and an open data request.
- An experiment with several co-equal primary metrics, no guardrails, or no pre-registered decision rule, which cannot fail.
- Deceptive defaults: hidden fees, false scarcity, price hidden until checkout, or an unlabeled preselected annual plan.
- Leaving `TBD`/`TODO`/`FIXME` placeholders or deferred margin, entitlement, or experiment details in a deliverable presented as final.

## Worked Example

Raw brief: "We want transparent packaging for a project-management SaaS at Starter and Pro prices, with exports that cost us money and heavy users we do not want to subsidize."

Deliverable excerpt: Plan matrix (USD, per user per month, shown on the plan page): Starter $10 with 500 exports per user per month, Pro $25 with 2,000 exports, SSO, and audit trail, Enterprise $60 provisional with unlimited exports and role controls. Value metric: active seats plus a metered export allowance; upgrade boundary: crossing the export allowance prompts upgrade or metered overage. Scenarios state assumptions ($0.15 per export, $3 support per seat, 70% margin floor) and show the arithmetic for light, heavy, and upgrade-trigger users. Experiment: hypothesis, arms, one primary metric (30-day gross margin per account), guardrails on refunds, churn, complaints, and support contacts, and a pre-registered decision threshold.

Fixture check: given `fixtures/packaging-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/packaging-bad.md` (prose plans, price only at checkout, false scarcity, no matrix, scenarios, or experiment) it emits `RESULT: FAIL` with `missing-plan-matrix`, `missing-entitlement`, `missing-upgrade-boundary`, `missing-value-metric`, `missing-scenario`, `missing-margin-treatment`, `missing-hypothesis`, `missing-primary-metric`, `missing-guardrails`, `false-scarcity`, and `hidden-price` blockers, exit code 1.

## Output Contract

- Plan and entitlement matrix with upgrade boundaries: one row per priced plan, one column per entitlement, with price, currency, billing period, target user, and cost driver per row.
- Value metric statement with gaming and double-charging tests, and each upgrade trigger tied to usage, governance, support, or seats.
- Scenario calculations for a light user, a heavy user, and the upgrade-trigger customer, with stated assumptions, visible arithmetic, and margin treatment against a stated floor.
- Pricing experiment design: falsifiable hypothesis, arms, exactly one primary metric, guardrail thresholds and stop rule, and a pre-registered decision threshold, or an explicit no-test recommendation.
- Transparency notes (visible monthly and annual prices, renewal terms, no hidden fees or false scarcity), finance or legal routing where applicable, and open data requests.

## Verification Before Finishing

- Run `python scripts/audit_pricing_packaging.py <deliverable.md> --format text --dry-run` on the draft deliverable and confirm exit code 0 (priced plan matrix, billing period, entitlements, upgrade boundary, value metric, scenario arithmetic with assumptions, margin treatment, hypothesis, primary metric, guardrails, decision rule, and transparency statement present; no deceptive pattern; no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_pricing_packaging.py`, `references/pricing-packaging-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if a firm price is requested without cost-to-serve evidence, if the requested design relies on hidden fees, false scarcity, a checkout-only price, or an unlabeled preselected plan, or if tax, contract, or regulated pricing advice is required; reject the deceptive pattern, offer the transparent alternative, and route professional questions to finance or legal review.

If cost or usage data is missing, deliver provisional price bands with a sensitivity range and a named data request rather than a firm price.

**Degraded mode:** if cost, usage, or willingness-to-pay evidence is incomplete, publish a provisional matrix listing the missing inputs per plan instead of inventing costs or demand, and label willingness-to-pay estimates as hypotheses; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied deliverable and current decisions before continuing.

## Gotchas

- Conversion alone is not success: a deceptive default that lifts signup but breaches refund, churn, or complaint guardrails is a failed experiment, not a win.
- Charging for seats and for usage that measures the same value reads as double-charging; name what each meter buys, or merge the meters.
