# Model monitoring plan: churn model v3

Baseline distribution: the reference population is the frozen 28-day reference window (2026-11-02 to 2026-11-29) of representative production traffic for churn model v3; baseline distribution version churn-baseline-2026-11.
Drift threshold: input drift PSI threshold 0.20 warn and 0.35 drift alert; prediction drift uses a drift threshold on score mean and positive rate; label drift is evaluated on finalized labels only, and input drift is not presented as accuracy loss.
Delayed label handling: label delay is typically 14-21 days; provisional cohorts (decisions under 14 days old) are reported separately from finalized cohorts grouped by decision date, and proxy metrics on provisional cohorts are labelled non-accuracy.
Slice coverage: slices by region, plan tier, and tenure band, each with a minimum support of 500 decisions and 100 finalized labels per aggregation window; below minimum support a slice is aggregated and shown as insufficient-support.
Alert owner: the model owner is the named alert owner on the ML on-call rota (primary on-call, backup team lead), acknowledgement target 15 minutes.
Freshness SLA: data-freshness SLA 60 minutes, latency SLA 15 minutes for the hourly job, update cadence SLA hourly; a stale-data alarm fires separately from drift alerts.
Aggregation and calibration: daily aggregation over a rolling 7-day window, thresholds calibrated on the reference window plus a 14-day shadow period, with hysteresis before alerting.
Runbook and rollback: the response procedure in the runbook names rollback to the previous model version as the rollback trigger when finalized-label drift confirms degradation; auto-retrain is disabled pending human review, and retraining uses finalized labels only.