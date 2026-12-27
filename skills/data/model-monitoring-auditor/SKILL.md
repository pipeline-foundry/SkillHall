---
name: model-monitoring-auditor
description: Audit a deployed model's monitoring plan, drift alerts, delayed-label handling, slice coverage, freshness SLAs, and alert response procedures for blind spots before launch or at periodic review. Use when auditing an existing monitoring specification or alert rule set for a model already in production. Do not use for evaluating accuracy on new data, training-pipeline audits, infrastructure uptime monitoring, or building the monitoring implementation.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Model Monitoring Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_model_monitoring.py` deterministic verifier, `references/model-monitoring-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Audit the monitoring specification for a deployed model: baseline and reference distribution, drift signals and thresholds, delayed-label handling, slice coverage, freshness SLAs, and the owned response path, before alarms are trusted.

## Inputs Expected

- Monitoring specification or metric definitions: signals, data sources, denominators, aggregation windows, and update cadence.
- Baseline or reference population definition, reference window dates, and model and feature versions covered.
- Label source, expected label delay and finalization rules, and provisional versus finalized cohort definitions.
- Slice definitions with traffic volumes and minimum-support expectations; rare-event and low-volume groups named.
- Alarm thresholds, calibration history or shadow-period results, alert owner and on-call rota, freshness and latency SLAs, runbook and rollback triggers.

## Abstract Capability Contract

- `read_target` to inspect the supplied monitoring plan, metric definitions, and binding constraints.
- `run_verifier` to execute `scripts/audit_model_monitoring.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions, especially provisional metrics from finalized-label evidence.
- `emit_report` to deliver the signal-by-signal audit, drift and delayed-label verdicts, slice and threshold risks, and prioritized fixes with evidence needed.

## Execution Protocol

1. Map every metric to its definition, data source, aggregation window, denominator, and update cadence; mark undefined, proxy, or prediction-derived metrics.
2. Confirm the baseline distribution: frozen reference window or reference population, dates, representativeness, version, and re-baseline approval rules; a drifting or unstated baseline is a blocker.
3. Classify drift signals as input drift, prediction drift, or label drift, each with its own drift threshold (for example a PSI threshold) and drift alert; never present input or prediction drift as accuracy loss.
4. Trace delayed labels: quantify label delay, separate provisional cohorts from finalized cohorts by decision date, and require accuracy, precision, and recall from finalized labels only; proxy metrics before finalization are labelled non-accuracy.
5. Inventory slices and check minimum support per aggregation window; below minimum support, require aggregation or insufficient-support status, and treat a disappeared slice as missing evidence, not a pass.
6. Check latency and data-freshness SLAs, update cadence, aggregation window, and calibration: thresholds need history or a shadow period, otherwise mark them provisional with an owner and re-calibration date.
7. Confirm the response path: named alert owner and on-call (primary and backup), runbook and response procedure per severity, rollback trigger and target, and the auto-retrain gate; flag auto-retrain on monitored signals as a feedback-loop risk requiring human approval and a shadow or holdout evaluation.

## Failure Modes / Anti-Patterns

- Accuracy, precision, or recall computed from predictions before labels arrive, presented as a quality metric: a blocker, however it is labelled.
- No baseline distribution or reference window, so drift has no fixed comparison point and slow degradation becomes the new normal.
- No drift threshold, or input, prediction, and label drift conflated into one number with no window, denominator, or minimum support.
- Provisional and finalized cohorts merged into one figure, or grouped by label-arrival date so incomplete recent cohorts look healthy.
- Slice alarms firing on a handful of labels, or low-volume slices silently dropped instead of aggregated with insufficient-support status.
- No alert owner or on-call, no runbook or rollback, or no freshness or latency SLA, so a stalled pipeline shows the last good dashboard indefinitely.
- Auto-retrain triggered by the monitored signal with no holdout, shadow period, or human approval.
- Leaving `TBD`/`TODO` placeholders in a plan presented as launch-ready.

## Worked Example

Raw brief: "Audit the monitoring plan for our deployed churn model v3 before the quarterly review. Labels arrive about two weeks after scoring."

Plan excerpt: Baseline distribution: frozen 28-day reference window (2026-11-02 to 2026-11-29), representative production traffic, versioned. Drift threshold: input drift PSI threshold 0.20 warn / 0.35 alert; prediction drift on score mean and positive rate; label drift on finalized labels only. Delayed labels: provisional cohorts under 14 days are reported separately from finalized cohorts by decision date; proxies are labelled non-accuracy. Slices by region, plan tier, and tenure band with minimum support of 500 decisions and 100 finalized labels per window. Alert owner on the ML on-call rota, 15-minute acknowledgement. Freshness SLA 60 minutes with a separate stale-data alarm. Runbook response procedure names rollback to the previous model version; auto-retrain disabled pending human review.

Fixture check: given `fixtures/monitoring-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/monitoring-bad.md` (accuracy computed from predictions before labels arrive, no baseline, threshold, owner, or SLA, unresolved placeholder) it emits `RESULT: FAIL` with `placeholder`, `prediction-derived-accuracy`, `missing-baseline-distribution`, `missing-drift-threshold`, `missing-alert-owner`, `missing-latency-freshness-sla`, `missing-delayed-label-handling`, `missing-slice-minimum-support`, and `missing-runbook-response` blockers, exit code 1.

## Output Contract

- Monitoring audit by signal: definition, baseline and reference window, drift type, threshold, aggregation window, and verdict per signal.
- Delayed-label verdict: quantified label delay, provisional versus finalized cohort handling, and any prediction-derived accuracy claims removed or re-labelled.
- Slice coverage assessment: slices inventoried, minimum support per window, and insufficient-support handling for low-volume groups.
- Freshness and calibration findings: latency and data-freshness SLAs, stale-data behaviour, and whether thresholds are calibrated or provisional.
- Response readiness: alert owner and on-call, runbook and rollback triggers, auto-retrain gate, and prioritized fixes with evidence needed before launch.

## Verification Before Finishing

- Run `python scripts/audit_model_monitoring.py <target> --format text --dry-run` on the monitoring plan and confirm exit code 0 (baseline distribution named, drift threshold defined, alert owner and on-call named, freshness or latency SLA stated, delayed-label handling present, slice minimum support stated, runbook present, no prediction-derived accuracy, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_model_monitoring.py`, `references/model-monitoring-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if accuracy is claimed from predictions before labels finalize, if the alert owner, baseline, drift threshold, or freshness SLA is missing, or if no runbook or rollback path exists; do not present the plan as launch-ready, and offer the audit findings and required fixes instead.

Halt the launch decision and escalate immediately if auto-retrain can trigger on unverified signals, if finalized labels cannot be separated from provisional cohorts, or if a stalled pipeline would display stale metrics as healthy.

If label history, threshold calibration data, or slice volumes are unavailable, list them as explicit open items with an owner and a provisional label rather than assuming the alarms are calibrated.

**Degraded mode:** if raw monitoring data or label history is unavailable, publish a specification-only audit listing the missing evidence per signal instead of inventing accuracy, thresholds, or slice volumes; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied plan and current decisions before continuing.

## Gotchas

- A green dashboard fed by stale data is a freshness failure, not model health; check the data-freshness SLA before reading any drift value.
- Prediction drift moving first is a signal to inspect inputs, not proof that accuracy fell; only finalized labels confirm a quality drop.