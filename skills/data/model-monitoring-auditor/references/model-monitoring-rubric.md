# Model Monitoring Rubric

## Table of Contents

- [1. Baseline and Reference Distribution](#1-baseline-and-reference-distribution)
- [2. Drift Thresholds Input Prediction Label](#2-drift-thresholds-input-prediction-label)
- [3. Delayed-Label Handling](#3-delayed-label-handling)
- [4. Slice Coverage and Minimum Support](#4-slice-coverage-and-minimum-support)
- [5. Alert Owner Runbook and Rollback](#5-alert-owner-runbook-and-rollback)
- [6. Latency Freshness Aggregation and Calibration](#6-latency-freshness-aggregation-and-calibration)
- [7. Feedback-Loop Risk from Auto-Retrain](#7-feedback-loop-risk-from-auto-retrain)
- [8. Severity Classes](#8-severity-classes)
- [9. Anti-Patterns](#9-anti-patterns)
- [10. Edge Cases](#10-edge-cases)

## 1. Baseline and Reference Distribution

- Every drift or quality signal names a baseline distribution: a frozen reference window or reference population, its calendar dates, traffic source, model and feature versions, and sample size.
- The reference window must be representative production traffic. A holiday-only, incident-only, launch-day, or single-hour sample is not a baseline; seasonality and day-of-week mix are stated.
- Baseline refresh rules are explicit: when the reference window rolls, who approves a re-baseline, and how alerts are suppressed or re-calibrated during the change. Silent rolling baselines hide slow drift.
- Verifier check: `missing-baseline-distribution` when no baseline distribution, reference window, or reference population is named.
- Concrete failure mode: comparing this week against "last week" with no frozen window, so a month-long degradation becomes the new normal.

## 2. Drift Thresholds Input Prediction Label

- Input drift, prediction drift, and label drift are distinguished by name, metric, and threshold. Input drift (feature distributions) is not evidence of accuracy loss; prediction drift (score or positive-rate shift) is not a label-based quality drop.
- Each drift threshold states the statistic (for example a PSI threshold or a mean-shift limit), the warn and alert values, the aggregation window, and the denominator. A threshold without a window and a sample size is uncalibrated.
- Label drift can only be measured on finalized labels (Section 3). Where labels are delayed, the plan states which proxy signal is used meanwhile and labels that proxy as non-accuracy.
- Thresholds are calibrated on supplied history reference-window error rates or a shadow period; if no history exists, thresholds are marked provisional with a re-calibration date and owner.
- Verifier check: `missing-drift-threshold` when no drift threshold, PSI threshold, or drift alert is defined.
- Concrete failure mode: one hourly PSI number alerting with no baseline, no minimum support, and no statement of which drift type it measures.

## 3. Delayed-Label Handling

- The label delay is quantified: expected delay distribution (median and tail, in days), label source, and finalization rule (when a label is final versus still revisable, for example chargebacks or corrections).
- Provisional cohorts (recent decisions whose labels have not finalized) are kept separate from finalized cohorts (mature decisions grouped by decision date). Reports state cohort maturity; provisional and finalized rows are never merged into one accuracy figure.
- Accuracy, precision, and recall are computed only from finalized labels. Accuracy derived from model predictions before labels arrive is a blocker, however it is labelled on a dashboard.
- Proxy metrics computed before labels finalize (prediction mean, positive rate, input PSI) are labelled non-accuracy proxies, with the finalized-label review that later confirms or refutes them.
- Late or corrected labels restate the affected finalized cohort; the plan states whether already-fired alerts are annotated or re-evaluated.
- Verifier check: `missing-delayed-label-handling` when no delayed label, label delay, or finalized cohort handling is stated; `prediction-derived-accuracy` when a quality metric is computed from predictions.

## 4. Slice Coverage and Minimum Support

- Slice inventory: every monitored slice (segment, region, channel, tenure band, or other business-relevant grouping) is listed with its definition and owner, including slices where harm or failure would be concentrated.
- Minimum support: each slice states the minimum number of decisions and finalized labels per aggregation window before a slice-level alarm can fire independently. Below minimum support, slices are aggregated over a longer window or rolled up, and shown as insufficient-support rather than green.
- Low-volume slices must not suppress alarms silently or inflate them with noise: the plan states suppression, aggregation, and missing-slice behaviour (a slice that disappears from the feed is an alert, not a pass).
- Rare-event slices (few positives per window) use longer windows or pooled thresholds and state the expected false-alarm and missed-alert behaviour.
- Verifier check: `missing-slice-minimum-support` when no slice coverage or minimum support is stated.

## 5. Alert Owner Runbook and Rollback

- Alert owner: a named owner role plus an on-call rota (primary and backup) for every alerting signal, with an acknowledgement target. An unowned dashboard is not monitoring.
- Runbook: a response procedure per alert severity covering triage (data stale, pipeline broken, or real drift), escalation steps, and decision rights for rollback, retrain, or accept-and-monitor.
- Rollback: the rollback trigger and target (previous model version, previous threshold set, or feature fallback) are stated before launch, including who may invoke rollback and how rollback is verified.
- Severity mapping: which findings page immediately, which open a ticket, and which are logged, with response targets per severity.
- Verifier check: `missing-alert-owner` when no alert owner, on-call, or owner is named; `missing-runbook-response` when no runbook, rollback, or response procedure is stated.

## 6. Latency Freshness Aggregation and Calibration

- Data-freshness SLA: the maximum permitted lag between event time and monitoring data availability, plus the job latency SLA and update cadence SLA for each signal. A staleness alarm fires when freshness is breached, separately from drift alerts, so a dead pipeline never looks like a healthy model.
- Aggregation window: each metric states its window (hourly, daily, rolling 7-day), timezone or business calendar, and how partial windows and late-arriving records are handled or backfilled.
- Calibration: thresholds are tuned against reference-window history or a shadow period with a stated false-alarm budget; hysteresis or cooldown rules prevent flapping alerts on borderline values.
- Late data restatement: backfills recompute affected windows idempotently; duplicate or replayed records do not double-count in denominators.
- Verifier check: `missing-latency-freshness-sla` when no freshness or latency SLA wording is present.

## 7. Feedback-Loop Risk from Auto-Retrain

- Auto-retrain triggered by monitored signals can contaminate its own evidence: retraining on recent predictions, on labels the model itself influenced, or on a drift alarm that the last retrain caused.
- The plan states whether auto-retrain is enabled, what signal may trigger it (finalized-label quality only, never prediction-derived accuracy), and the human approval, shadow or champion-challenger evaluation, and rollback path before a retrained model serves traffic.
- Retraining freezes when labels are known-unreliable, delayed beyond the SLA, or under investigation; the freeze owner and release condition are named.
- Concrete failure mode: daily auto-retrain on prediction drift with no holdout, so the monitoring baseline chases the model and real degradation becomes invisible.

## 8. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing baseline distribution or reference window; missing drift threshold; missing alert owner or on-call; missing freshness or latency SLA; no delayed-label handling; no slice minimum support; no runbook or rollback; prediction-derived accuracy; placeholder text; UTF-8 BOM | Fail-closed: do not treat the monitoring plan as launch-ready |
| WARN | Drift types conflated in prose but thresholds still present; thresholds uncalibrated with no shadow period; provisional and finalized cohorts described but maturity reporting unclear; slice support documented but low | Launch only with dated remediation and owner; alarms labelled provisional |
| INFO | Reference-window refresh cadence unstated; false-alarm budget unstated; re-baseline approval path informal | Track to closure at next review |

## 9. Anti-Patterns

- Reporting accuracy, precision, or recall computed from predictions before labels finalize, including "expected accuracy" proxies presented as quality metrics.
- A single drift number (for example PSI) presented as proof of accuracy loss, or input drift alerting with no reference window and no minimum support.
- Mixing provisional and finalized labels in one cohort figure, or grouping by label-arrival date instead of decision date so recent cohorts look artificially complete.
- Slice alarms firing on a handful of labels, or low-volume slices silently dropped so concentrated harm never alerts.
- No freshness SLA, so a stalled pipeline shows the last good dashboard indefinitely.
- Auto-retrain on the monitored signal with no holdout, shadow period, or human approval, creating a feedback loop.
- Unowned alerts, or a runbook that exists only as "investigate when alert fires" with no rollback trigger.

## 10. Edge Cases

- Labels never arrive for a slice or event type: state the proxy used, label it non-accuracy, and review the gap; do not impute labels from predictions.
- Label delay longer than the aggregation window: alert on finalized cohorts by decision date and accept the detection lag explicitly, or use a labelled proxy with a stated confirmation step.
- Seasonality or a planned traffic change inside the reference window: exclude or segment the affected period and state the exclusion; never re-baseline silently during an incident.
- Pipeline outage versus model drift: freshness breach first, drift second; a stale-data alarm must not be acknowledged as a drift investigation.
- New slice with no history: monitor in insufficient-support mode until minimum support is reached; do not inherit another slice's threshold uncritically.
- Lost session context: re-read the monitoring plan and current decisions before continuing; thresholds and cohort definitions are not reconstructed from memory.