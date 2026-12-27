# Web Performance Audit Rubric

## Table of Contents

- [1. Evidence Rules](#1-evidence-rules)
- [2. Metric Budget Rules](#2-metric-budget-rules)
- [3. Attribution Rules](#3-attribution-rules)
- [4. Remediation and Verification Rules](#4-remediation-and-verification-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Evidence Rules

A performance deliverable is an evidence document, not an opinion. Every claim traces to a named measurement.

- Field evidence: source system, metric, percentile, population, date range, and cohort definition.
- Lab evidence: trace or waterfall artifact identifier, throttling profile, device emulation, and build under test.
- A report that cites only scores without percentile or segment is unverifiable and fails closed.
- Distinguish observation from inference with an explicit label: observed, inferred, or estimated.
- Concrete failure mode: "LCP is bad" with no percentile, no segment, and no artifact reference.

## 2. Metric Budget Rules

Each in-scope metric carries an explicit numeric budget in the report body.

- Required metrics: LCP, INP, CLS. TTFB is expected for server-side symptoms.
- Each budget states the value with a unit (ms, s, or a unitless CLS score) and the percentile it applies to.
- A metric named without a number is an unbudgeted metric: the report cannot be gated and fails.
- Report the measured value beside the budget so the gap is visible without recomputation.
- Concrete failure mode: "Improve CLS" with no threshold, so no pass/fail decision can be made.

## 3. Attribution Rules

- LCP: separate time to first byte, resource discovery and load, and render delay before naming a cause.
- CLS: separate injected content without a reserved box from font swap reflow; do not collapse them into one cause.
- INP: bind long tasks to concrete handlers, hydration work, or third-party script execution.
- Third-party and consent, ads, and analytics code are named explicitly when they sit on the critical path.
- Concrete failure mode: attributing layout shift to a banner without checking font metrics, or to fonts without checking reserved space.

## 4. Remediation and Verification Rules

- Every proposed fix states the mechanism it changes and the evidence that motivates it.
- Fixes are ordered by measured contribution, not by implementer preference or novelty.
- No guarantee language: never promise a percentage or a threshold will be met without re-measurement.
- Each fix carries a verification step: what to re-measure, on which cohort, and which guardrail protects sign-in, consent, and accessibility behavior.
- Keep supplied numbers only; label derived numbers as estimates and state the assumption.
- Concrete failure mode: shipping a bundle split with no before-and-after measurement plan.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No field or lab evidence statement; no percentile or device segment; LCP, INP, or CLS named without a numeric budget; no prioriti[sz]ed remediation; no verification plan; unresolved placeholder | Fail: the report cannot be accepted |
| WARN | TTFB absent; estimated values not labeled; cohort definition thin | Fix before circulation |
| INFO | Additional diagnostic metric or secondary page segment noted | Track, no gate |

## 6. Edge Cases

- Field and lab disagree: report both, keep them separate, and state which one gates the decision.
- Only a third-party score is available: publish a measurement plan and mark the diagnosis provisional.
- Segment too small for a stable percentile: say so and widen the cohort rather than inventing a number.
- A fix depends on an unreleased platform feature: record it as blocked with the dependency named.