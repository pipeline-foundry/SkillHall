---
name: experiment-analysis-auditor
description: Audit experiment readouts for sample-ratio mismatch, randomization and assignment integrity, predeclared primary metrics, exclusions, uncertainty, multiple testing, and confounding without inventing significance. Use when an A/B or controlled-test readout needs a confirmatory or exploratory review. Do not use for test design, sample-size planning, go/no-go business decisions, or pure prediction modeling.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Experiment Analysis Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_experiment_analysis.py` deterministic verifier, `references/experiment-analysis-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Audit an A/B or controlled-test readout for assignment validity, sample-ratio health, predeclared metrics, exclusions, uncertainty, multiple testing, and confounding before any confirmatory claim is made.

## Inputs Expected

- Randomization plan, assignment unit, planned split, and observed arm counts for control and treatment.
- Predeclared primary metric, secondary metrics, analysis population, and the analysis-plan timestamp.
- Outcome counts or supplied estimates with uncertainty intervals and p-values.
- Exclusion log, intention-to-treat population, baseline balance variables, and any sequential monitoring plan.

## Abstract Capability Contract

- `read_target` to inspect the supplied readout, assignment log, and binding constraints.
- `run_verifier` to execute `scripts/audit_experiment_analysis.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the audit verdict, blocking issues, and exploratory versus confirmatory labelling with evidence and next actions.

## Execution Protocol

1. Confirm the assignment unit, randomization plan, planned split, and analysis population before reading outcomes; recompute arm counts and check sample-ratio mismatch (SRM) against the planned split before interpreting any effect.
2. Confirm the predeclared primary metric was fixed before outcome inspection (predeclared, pre-registered, or pre-specified); treat any metric switch or post-outcome choice as exploratory.
3. Apply exclusions only when predeclared, balanced across arms, and blind to outcome; report the intention-to-treat population as primary and label post-outcome exclusions exploratory.
4. Check sample size, power, and minimum detectable effect (MDE) against the predeclared target; flag an underpowered readout instead of interpreting a null as no effect.
5. Check the peeking and sequential testing guard: a fixed horizon, or a predeclared stopping rule with alpha spending; repeated unadjusted looks invalidate a naive p-value.
6. Check multiple testing: state how many metrics, subgroups, and interim looks were tested and which correction (Bonferroni, Holm, or FDR false discovery control) was applied.
7. Report the effect with a confidence interval or uncertainty interval, not a p-value alone; verify supplied rates and intervals from counts where counts are given.
8. Check confounding and Simpson's paradox (device, geography, tenure, channel balance), novelty and heterogeneity by cohort or segment, and label unresolved issues as blocking rather than causal.

## Failure Modes / Anti-Patterns

- Sample-ratio mismatch unexplained: assignment or logging is suspect, so no effect estimate may be read as causal until resolved.
- Peeked-until-significant reporting with no sequential guard, presented as a fixed-horizon confirmatory result.
- Post-outcome exclusions, metric switching, or subgroup shopping relabelled as the predeclared analysis.
- A p-value alone, with no interval, no sample-size or power context, and no multiple-testing correction across metrics or looks.
- Baseline imbalance (for example device mix) ignored while the raw arm difference is reported as the treatment effect.

## Worked Example

Raw brief: "Our A/B test ran 50/50 for two weeks, conversions look up in treatment, can we call it a win?"

Readout excerpt: Assignment: randomization 50/50 by user, 10,000 control and 10,000 treatment; sample-ratio mismatch (SRM) checked and none found. Predeclared primary metric: purchase conversion, pre-registered before launch. Exclusions: predeclared bot filter applied equally; intention-to-treat population reported. Sample size and power: sized for a minimum detectable effect (MDE) of 1 percentage point. Peeking guard: fixed horizon with a stopping rule and alpha spending at interim looks. Multiple testing: secondary metrics Holm-corrected; false discovery rate controlled for exploratory cuts. Result: +0.5 percentage points, 95% confidence interval -0.1 to 1.1 (uncertainty interval reported, not p-value alone).

Fixture check: given `fixtures/experiment-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/experiment-bad.md` (repeated daily checks until significant, no ratio check, no power context, no correction, unresolved placeholder) it emits `RESULT: FAIL` with `missing-srm-check`, `missing-randomization-assignment`, `missing-predeclared-primary-metric`, `missing-sample-size-power`, `missing-peeking-sequential-guard`, `missing-multiple-testing-correction`, `missing-exclusion-handling`, `missing-uncertainty-interval`, and `placeholder` blockers, exit code 1.

## Output Contract

- Verdict: confirmatory, exploratory, or blocked, stated plainly with the blocking check named when blocked.
- Assignment audit: planned versus observed split, sample-ratio (SRM) result, and randomization or assignment integrity notes.
- Primary metric result: effect estimate with confidence interval and verification from counts where available; secondary and subgroup results labelled corrected or exploratory.
- Exclusions and intention-to-treat population, sample-size and power context (MDE), peeking or sequential guard, multiple-testing correction, and confounding or heterogeneity notes.

## Verification Before Finishing

- Run `python scripts/audit_experiment_analysis.py <target> --format text --dry-run` on the readout and confirm exit code 0 (SRM check present, randomization and assignment stated, predeclared primary metric present, sample size and power stated, peeking guard present, multiple-testing correction present, exclusion handling present, confidence interval present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_experiment_analysis.py`, `references/experiment-analysis-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if sample-ratio mismatch is unresolved, randomization or assignment integrity is in doubt, the primary metric was not predeclared, or exclusions were chosen after seeing outcomes; mark the readout blocked or exploratory and do not present it as a confirmatory causal result.

Escalate immediately if repeated looks drove the stopping decision, if a confidence interval was omitted behind a p-value claim, or if baseline imbalance suggests confounding or a Simpson's reversal; request the assignment log and predeclared plan before any re-readout.

If a sample-ratio investigation, balance check, or sequential plan cannot be confirmed, list it as an explicit open blocking item with an owner rather than assuming validity.

**Degraded mode:** if raw counts are missing, audit only the reported statistics and flag untestable claims as pending; if the primary metric was not predeclared, treat every outcome as exploratory; if an artifact or measurement is unavailable, state that evidence is pending instead of inventing significance. After lost session context, re-read the supplied readout and current decisions before continuing.

## Gotchas

- A balanced final count does not prove clean assignment if ramp-up, logging outages, or bot filters distorted who entered each arm mid-flight; check the assignment process, not only the totals.
- Post-outcome exclusions that happen to favour treatment are exploratory however principled they sound after the fact; the intention-to-treat result stays primary.
- A significant subgroup beside a non-significant primary result is a multiple-testing artefact until a predeclared interaction test and correction say otherwise.