---
name: cohort-retention-auditor
description: Audit cohort retention definitions, denominators, deduplication, censoring, observation windows, and baseline comparability while separating retention from activity. Use when a retention metric or cohort table needs validation before reporting. Do not use for causal impact claims, churn revenue forecasting, or campaign design.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Cohort Retention Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_cohort_retention.py` deterministic verifier, `references/cohort-retention-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Validate cohort retention calculations, denominators, windows, duplicates, and baseline comparisons without causal claims, keeping retention strictly separate from activity.

## Inputs Expected

- Cohort entry event, cohort size, and observation windows
- Period-level returning-user counts or event data
- Activity counts such as logins or sessions
- Baseline cohort definition and comparison window

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_cohort_retention.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the decisions, findings or proposed work with evidence and next actions.

## Execution Protocol

1. Lock the cohort entry event, cohort size, and observation windows; reject mixed definitions before computing retention.
2. Deduplicate to unique users per cohort and period, then verify the denominator is the eligible original cohort, not active users or events.
3. Separate retention (returning or retained users) from activity (logins, sessions, usage) and do not substitute one for the other.
4. Check censoring by marking windows not fully elapsed as interim and compare only cohorts with equal observation time.
5. Validate numerators against source counts, document exclusions and duplicate handling, and quantify impact if unresolved.
6. Compare to baseline only with comparable cohort definition and window; describe differences descriptively and avoid causal language.

## Failure Modes / Anti-Patterns

- Missing or shifting entry event, so the cohort being measured changes between periods.
- Wrong denominator (active users or events) instead of the eligible original cohort.
- Duplicate events counted as returning users, inflating the numerator.
- Partial windows reported as final retention and compared with completed windows (censoring/survivorship bias).
- Activity (logins, sessions) substituted for returning-user retention.
- Unresolved placeholders in a table presented as reportable.

## Worked Example

Raw brief: "Retention jumped this month, mostly because logins jumped. Validate the cohort table before we report the improvement."

Table excerpt: January entry event locked, denominator stated as the 1,200-user original cohort, each 30-day observation window fully elapsed before reporting, numerators deduplicated to unique returning users, logins reported as separate activity, and not-yet-elapsed cohorts labeled interim/censored with no silent survivorship adjustment.

Fixture check: given `fixtures/cohort-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/cohort-bad.md` (partial-window rate called final, logins used as retention evidence, no denominator/dedupe/window/censoring statement, TODO counts check) it emits `RESULT: FAIL` with `missing-cohort-definition`, `missing-denominator`, `missing-observation-window`, `missing-deduplication`, `missing-retention-activity-separation`, `missing-censoring-guard`, `censored-reported-as-final`, `placeholder`, exit code 1.

## Output Contract

- Cohort retention table by period with numerator and denominator
- Data-quality notes on duplicates, exclusions, and censoring
- Activity-versus-retention clarification
- Baseline comparison limited to comparable definitions

## Verification Before Finishing

- Run `python scripts/audit_cohort_retention.py <target.md> --format text --dry-run` on the draft cohort retention table and confirm exit code 0 (entry event, denominator, fully-elapsed windows, deduplication, activity separation, and censoring guard all stated).
- Re-run with `--format json` for a machine-readable finding list.
- Run the repository skill linter (lint_skill.py) with strict-quality enabled and confirm PASS with zero blockers and warnings before finishing.
- Confirm every path cited here exists on disk: `scripts/audit_cohort_retention.py`, `references/cohort-retention-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if the cohort definition or denominator cannot be established, if unique-user counts cannot be produced from supplied events, or if the request asks for a causal claim the design cannot support; report descriptive interim rates with the elapsed-window caveat instead.

**Degraded mode:** if event deduplication is incomplete, give a bounded range and label the result provisional; when windows are censored, report interim rates with an elapsed-day caveat rather than waiting silently or marking them final. After lost session context, re-read the supplied source and the locked cohort definition before continuing.

## Gotchas

- Month-2 retention divides by the original cohort, not by month-1 returners; changing the denominator mid-table fabricates improvement.
- A 3-week-old cohort has an interim rate, not a low month-1 rate; comparing it with completed cohorts is a window mismatch, not a trend.
