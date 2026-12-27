---
name: budget-variance-auditor
description: Audit budget-versus-actual variance reports for aligned period and dimensions, declared sign conventions, reconciled totals, missing or duplicate records, and evidence-backed variance drivers. Use when a variance report or budget-actual table needs tie-out and exception review before reporting. Do not use for building budgets, posting accounting entries, investment advice, or unsupported driver speculation.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Budget Variance Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_budget_variance.py` deterministic verifier, `references/budget-variance-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Verify budget-to-actual variances, reconciliation status, sign conventions, and supported drivers without giving financial advice. Draft or audit the variance report so totals tie out and every driver traces to supplied detail.

## Inputs Expected

- Budget and actual tables with period, dimension, and currency fields
- Sign-convention notes for revenue and expense
- Missing-record, duplicate, or adjustment notes
- Supplied volume/rate/mix or driver detail, if any

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_budget_variance.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the decisions, findings or proposed work with evidence and next actions.

## Execution Protocol

1. Confirm budget and actual cover the same period, currency, dimension members, and granularity; flag or remap mismatches before any arithmetic.
2. Record the sign convention for revenue and expense, then convert actual-minus-budget into favorable/unfavorable labels explicitly.
3. Tie budget and actual totals to supplied control totals and compute residuals; treat duplicate or missing dimension rows as unresolved until corrected.
4. Decompose variance only into drivers supported by supplied volume, rate, mix, or adjustment detail; do not invent attribution.
5. Label each variance favorable/unfavorable per convention and quantify unresolved gaps with a provisional range when data are incomplete.
6. Verify final tables sum to control totals and footnote reconciliation status, assumptions, and the non-advice caveat.

## Failure Modes / Anti-Patterns

- Missing or misaligned period, granularity, or dimension members, so budget and actual are subtracted across incompatible scopes.
- Missing sign convention, or an expense overrun labeled favorable, inverting the meaning of every variance.
- Missing budget baseline denominator, so percentage variances divide by the wrong or an unstated base.
- Fully-reconciled claims while duplicate rows or missing cost-center rows remain unresolved.
- Driver attribution invented beyond supplied volume, rate, mix, or adjustment detail.
- Unresolved placeholders presented in a report offered as final.

## Worked Example

Raw brief: "Q1 spend came in high and the report calls the gap favorable and fully reconciled. Audit the variance report before it goes to finance leadership."

Report excerpt: Period and calendar-quarter alignment stated, expense-positive sign convention declared, cost-center dimension identical on both sides, budget total $120,000 against actual $132,000 labeled $12,000 unfavorable, totals tied out to the control total with a $0 residual after one logged duplicate removal, and the gap attributed only to supplied media-volume detail.

Fixture check: given `fixtures/variance-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/variance-bad.md` (sign-inverted favorable label, fully-reconciled claim over unresolved duplicates and a missing row, no period/sign/baseline statement, TBD owner) it emits `RESULT: FAIL` with `missing-period-alignment`, `missing-sign-convention`, `missing-baseline-denominator`, `sign-inversion-expense-over-budget`, `unreconciled-duplicate-claim`, `placeholder`, exit code 1.

## Output Contract

- Variance table by period and dimension with favorable/unfavorable status
- Tie-out summary and residual exception list
- Driver notes limited to supplied evidence
- Caveats, assumptions, and unresolved record list

## Verification Before Finishing

- Run `python scripts/audit_budget_variance.py <target.md> --format text --dry-run` on the draft variance report and confirm exit code 0 (period and sign convention stated, baseline denominator present, reconciliation and dimension explicit, no sign inversion, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Run the repository skill linter (lint_skill.py) with strict-quality enabled and confirm PASS with zero blockers and warnings before finishing.
- Confirm every path cited here exists on disk: `scripts/audit_budget_variance.py`, `references/budget-variance-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if period or dimension mapping remains ambiguous after supplied detail is checked, if totals cannot tie out and the residual cannot be quantified, or if the request crosses into accounting treatment or financial advice; deliver provisional variance with flags rather than inventing a mapping.

**Degraded mode:** if control totals are missing, reconcile internally, label totals unverified, and report the gap; when data issues prevent a clean tie-out, return provisional figures with explicit unresolved items instead of deleting duplicates silently. After lost session context, re-read the supplied tables and the declared sign convention before continuing.

## Gotchas

- An aggregation mismatch (quarter budget vs one month of actuals) looks exactly like a large business variance until you align granularity first.
- Cash availability never makes an over-budget expense favorable; the declared expense-positive convention decides the label.
