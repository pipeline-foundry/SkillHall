# Budget Variance Rubric

## Table of Contents

- [1. Core Invariants and Rules](#1-core-invariants-and-rules)
- [2. Failure Modes and Severity Grading](#2-failure-modes-and-severity-grading)
- [3. Anti-Patterns](#3-anti-patterns)
- [4. Edge Cases](#4-edge-cases)
- [5. Verifier Mapping](#5-verifier-mapping)

## 1. Core Invariants and Rules

- Budget and actual must cover the same period, currency, granularity, and dimension members before any subtraction; a quarterly budget row compared with one monthly actual row is an aggregation mismatch, not a variance.
- The baseline denominator is the budget total for the aligned period and dimension; every percentage variance divides by that stated budget baseline, never by actuals or by a mixed-scope total.
- The sign convention is declared once (for example expense-positive or revenue-positive) and favorable/unfavorable labels follow it mechanically: expense above budget is unfavorable, expense below budget is favorable, revenue moves the other way.
- Totals tie out to control totals and the residual is named; duplicate rows, missing cost-center rows, and unmapped members keep a variance unreconciled until corrected or quantified as a range.
- Drivers are decomposed only into volume, rate, mix, or adjustment components supported by supplied detail; an unexplained residual is reported as unexplained, never attributed by narrative preference.
- Concrete failure mode: actuals by region-quarter subtracted from budget by month-cost-center produces a large spurious variance that dissolves once granularity is aligned.

| Rule | Check | Gate |
| :--- | :--- | :--- |
| Period and granularity aligned before arithmetic | missing-period-alignment | BLOCKER if absent |
| Sign convention declared and applied consistently | missing-sign-convention, sign-inversion-expense-over-budget | BLOCKER if absent or inverted |
| Budget baseline total stated as denominator | missing-baseline-denominator | BLOCKER if absent |
| Tie-out to control totals with named residual | missing-reconciliation, unreconciled-duplicate-claim | BLOCKER if absent or contradicted |

## 2. Failure Modes and Severity Grading


| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing period/granularity alignment, missing sign convention or baseline denominator, sign-inverted favorable label, fully-reconciled claim with unresolved duplicates or missing rows, unresolved placeholder | Fail closed: do not report the variance as final |
| WARN | Dimension members differ between budget and actual without a mapping, residual unquantified, driver attribution exceeds supplied detail | Report provisional variance with flagged gaps |
| INFO | Unmapped member listed with owner, materiality threshold noted, assumption recorded | Track to closure before final close |

## 3. Anti-Patterns

- Netting revenue and expense variances into one favorable number without keeping the two sign conventions explicit.
- Calling an over-budget expense favorable because cash is still available; availability is not the sign convention.
- Deleting duplicate rows silently and reporting the cleaned total as if it always reconciled; log the removal and restate.
- Comparing a fiscal-year budget with calendar-year actuals and labeling the gap a business variance.
- Inventing volume/rate/mix drivers for a variance that arrived with no driver detail.

## 4. Edge Cases

- Negative or zero budget baseline (new cost center): percentage variance is undefined; report the absolute gap and say so.
- Missing budget row for a cost center with actuals: scope mismatch, not a 100% overrun; map or exclude explicitly.
- Partial period (budget full quarter, actuals through week 9): label provisional and do not annualize silently.
- Currency or entity mismatch between files: no subtraction until converted and stated.
- Lost session context: re-read the supplied tables and the declared sign convention before continuing.

## 5. Verifier Mapping

- scripts/audit_budget_variance.py enforces missing-period-alignment, missing-sign-convention, missing-favorable-labels, missing-baseline-denominator, missing-reconciliation, and missing-dimension as required patterns.
- Conditional blockers: sign-inversion-expense-over-budget and unreconciled-duplicate-claim fire on the documented anti-patterns above.
- Every artifact is also checked for unresolved placeholders (TBD/TODO/FIXME) and a UTF-8 BOM; any blocker exits 1 fail-closed.
