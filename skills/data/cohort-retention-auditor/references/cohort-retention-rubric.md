# Cohort Retention Rubric

## Table of Contents

- [1. Core Invariants and Rules](#1-core-invariants-and-rules)
- [2. Failure Modes and Severity Grading](#2-failure-modes-and-severity-grading)
- [3. Anti-Patterns](#3-anti-patterns)
- [4. Edge Cases](#4-edge-cases)
- [5. Verifier Mapping](#5-verifier-mapping)

## 1. Core Invariants and Rules

- The cohort is locked by one entry event (for example first signup) with a stated size; mixed entry definitions invalidate every downstream rate.
- The denominator is the eligible original cohort, never active users, events, or returners from an earlier period.
- Numerators count unique returning users after deduplication; duplicate event IDs inflate retention one-for-one until removed.
- Retention (returning users) and activity (logins, sessions, usage) are different measures and are never substituted for each other.
- Only cohorts with equal, fully elapsed observation windows are compared; a window still running is interim/censored, and survivorship effects are guarded, not silently absorbed.
- Concrete failure mode: counting 80 returning events for a 100-user cohort as 80% month-2 retention when 20 events are duplicates; the supported rate is 60 unique users over 100.

| Rule | Check | Gate |
| :--- | :--- | :--- |
| Entry event and cohort definition locked | missing-cohort-definition | BLOCKER if absent |
| Denominator is eligible original cohort | missing-denominator | BLOCKER if absent |
| Windows fully elapsed before reporting | missing-observation-window | BLOCKER if absent |
| Unique-user deduplication | missing-deduplication | BLOCKER if absent |
| Retention separated from activity | missing-retention-activity-separation | BLOCKER if substituted |
| Censoring/survivorship guard | missing-censoring-guard, censored-reported-as-final | BLOCKER if final claim on partial window |

## 2. Failure Modes and Severity Grading


| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing denominator or entry event, event counts reported as users, partial window reported as final retention, activity substituted for retention, unresolved placeholder | Fail closed: do not report the rate as retention |
| WARN | Baseline cohort definition or window unknown, exclusions undocumented, duplicate handling unquantified | Report provisional/interim rates with caveats |
| INFO | Eligible-day counts noted, descriptive baseline differences flagged without causal language | Track to closure |

## 3. Anti-Patterns

- Dividing by month-1 returners to get month-2 retention; the denominator stays the original cohort at every period.
- Comparing a 3-week-old cohort's partial month with a completed month and calling the gap a retention change.
- Using all-cohort active users in month 2 as evidence that one cohort's retention improved.
- Claiming a campaign increased retention from a descriptive cohort gap with no assignment design.
- Dropping churned or inactive users from the denominator (survivorship) so retention can only rise.

## 4. Edge Cases

- Cohort younger than the window: report the interim rate with elapsed days, or wait; never mark it final.
- Re-entrant users and identity merges: deduplicate on the resolved user key and document the rule.
- Entry-event changes mid-study (signup vs activation): split the cohorts; do not stitch definitions.
- Tiny cohorts: one user swings the rate; show counts beside percentages.
- Lost session context: re-read the locked cohort definition and window table before continuing.

## 5. Verifier Mapping

- scripts/audit_cohort_retention.py enforces missing-cohort-definition, missing-denominator, missing-observation-window, missing-deduplication, missing-retention-activity-separation, and missing-censoring-guard as required patterns.
- Conditional blocker: censored-reported-as-final fires when a partial-window rate is presented as final without a censoring guard.
- Every artifact is also checked for unresolved placeholders (TBD/TODO/FIXME) and a UTF-8 BOM; any blocker exits 1 fail-closed.
