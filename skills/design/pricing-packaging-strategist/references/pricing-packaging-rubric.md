# Pricing and Packaging Rubric

## Table of Contents

- [1. Plan Inventory and Matrix](#1-plan-inventory-and-matrix)
- [2. Value Metric and Upgrade Boundaries](#2-value-metric-and-upgrade-boundaries)
- [3. Scenario Arithmetic and Cost Exposure](#3-scenario-arithmetic-and-cost-exposure)
- [4. Experiment Design](#4-experiment-design)
- [5. Transparency and Ethics](#5-transparency-and-ethics)
- [6. Severity Classes](#6-severity-classes)
- [7. Edge Cases](#7-edge-cases)

## 1. Plan Inventory and Matrix

- Every plan carries a name, a headline price with billing period and currency, an entitlement set, a target user, and the cost driver it exposes.
- The plan matrix is an explicit table: one row per plan, one column per entitlement, so a reader can diff tiers without prose.
- Seat versus usage versus outcome pricing is stated, not implied; mixed models name what is charged twice and why that is defensible.
- Concrete failure mode: plans described in prose only, so entitlement gaps between tiers are invisible.

## 2. Value Metric and Upgrade Boundaries

- A single value metric is named and justified: it must track perceived customer value and correlate with the vendor's cost exposure.
- The metric is tested for gaming (a customer inflating the counted unit without gaining value) and for double-charging (two meters charging for one unit of value).
- Each upgrade boundary is tied to a specific trigger: a usage ceiling, a governance entitlement (SSO, audit logs, role controls), a support level, or a seat count, not an arbitrary feature wall.
- Concrete failure mode: gating a security baseline (single sign-on) at a tier where governance needs are unchanged, which reads as punitive.

## 3. Scenario Arithmetic and Cost Exposure

- Two or three scenarios are shown with stated assumptions: a light user, a heavy user, and the customer at the upgrade trigger.
- Each scenario shows the arithmetic, not just the conclusion: unit counts, unit cost, price, gross margin, and the resulting decision.
- Cost-to-serve per unit is either supplied or explicitly flagged as missing, in which case prices are bands with a sensitivity range, never a firm number.
- A margin floor or target is stated, and any plan that breaches it is named with the corrective lever.
- Concrete failure mode: a heavy-user scenario whose cost exceeds revenue is left in the matrix without an upgrade or metering path.

## 4. Experiment Design

- The experiment states a falsifiable hypothesis with a direction and a magnitude, not a wish.
- Exactly one primary metric is named; secondary metrics are diagnostic only.
- Guardrails are named with thresholds (refund rate, churn, complaint rate, support contacts, margin), plus a stop rule if a guardrail breaches.
- A decision threshold is written before the test runs: what result ships the change, what result reverts it, and what result is inconclusive.
- Concrete failure mode: an experiment with several co-equal primary metrics and no pre-registered decision rule, which cannot fail.

## 5. Transparency and Ethics

- Monthly and annual prices, renewal behavior, and per-seat totals are visible on the plan page, not deferred to checkout.
- No preselected annual plan without explicit labeling, no false scarcity claims, and no hidden fees or charges.
- Willingness-to-pay figures are labeled as hypotheses unless measured; competitor prices are cited with a source or marked as unavailable.
- Concrete failure mode: conversion framed as the only success measure, so a deceptive default scores as a win.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing plan matrix, value metric, upgrade boundary, scenario arithmetic, margin treatment, hypothesis, primary metric, guardrails, decision threshold, or assumptions; unresolved placeholder; deceptive default, false scarcity, or hidden fee | Do not ship: fail closed |
| WARN | Cost-to-serve unquantified, willingness-to-pay asserted without a source, secondary metrics missing, finance or legal routing absent | Close before the experiment runs |
| INFO | Naming and ordering preferences, optional sensitivity ranges, formatting of the plan table | Track only |

## 7. Edge Cases

- No cost data supplied: emit provisional price bands with a sensitivity range and an open data request; never a firm price.
- Usage meter with no historical volume: model break-even at low, mid, and high unit costs before naming a price.
- Enterprise quote-driven pricing: state the public range and the qualification criteria; a hidden quote is not transparent pricing.
- Regulated, tax, or contract pricing: route to finance and legal, and label the output advisory, not professional advice.
- Lost session context: re-read the plan matrix and recorded decisions before continuing.
