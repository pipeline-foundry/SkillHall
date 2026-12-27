---
name: forecast-validation-auditor
description: Audit forecast and backtest validity for leakage, forecast origin and horizon, backtest window, baseline comparison, error metrics, uncertainty, and drift. Use when reviewing a forecast accuracy claim, rolling-origin backtest, or point-in-time data handling. Do not use for investment or trading backtests, model tuning, or forecasting from scratch.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Forecast Validation Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_forecast_validation.py` deterministic verifier, `references/forecast-validation-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Audit a supplied forecast or backtest for point-in-time validity, horizon and window design, baseline comparison, error metrics, uncertainty, and drift before any accuracy claim is relied on.

## Inputs Expected

- Forecast and actual pairs with forecast origins, horizons, publication lags, and data vintage stamps per source.
- Backtest window definition: origins, refit cadence, expanding or sliding design, preprocessing and feature notes.
- Baseline forecast specification (naive or seasonal-naive) scored on identical origins and horizon.
- Metric definitions, uncertainty intervals or quantiles, slice definitions, and any regime or drift notes.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_forecast_validation.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the validity verdict, leakage findings, metric recomputation, and rerun actions with evidence.

## Execution Protocol

1. Confirm the forecast origin, point-in-time (as-of) data rule, and publication lags before scoring; mark any future-actuals or full-sample preprocessing leak as voiding the skill claim.
2. Define the horizon per origin (steps ahead, direct or recursive), the chronological temporal holdout, and an embargo covering maximum horizon plus feature lag; never accept a shuffled split.
3. Specify the backtest window as rolling-origin or walk-forward with origins, refit cadence, and expanding or sliding training windows; fit all preprocessing inside each training fold only.
4. Establish the naive or seasonal-naive baseline forecast on identical origins, horizon, and windows; report skill only as the margin over that baseline under identical conditions.
5. Pre-specify the metric spec (primary MAE; RMSE, MAPE with disclosed zero handling, sMAPE where suitable) and bias, then recompute every metric from the supplied forecast and actual pairs, per horizon step.
6. Require prediction interval or quantile coverage on the holdout, slice and regime error (horizon, season, segment, recent window), drift checks after the backtest window, and vintage or revision snapshot handling per source.
7. Record assumptions, missing artifacts, and rerun actions; never present a leakage-contaminated, baseline-free, or placeholder-bearing brief as validated.

## Failure Modes / Anti-Patterns

- Future actuals, realised target-period outcomes, or revised final data used as inputs at the origin: lookahead leakage, however low the reported error.
- Missing forecast origin, horizon, backtest window, or temporal holdout, or a random shuffle split presented as out-of-sample evidence.
- No naive or seasonal-naive baseline forecast, or a baseline scored on a different window or metric than the model.
- MAPE reported with zero or near-zero actuals silently dropped, or the metric chosen after seeing which one flatters the model.
- No prediction interval or quantile uncertainty, unchecked coverage, or an overall average hiding failing slices and recent drift.
- Leaving `TBD`/`TODO` placeholders, undocumented vintage handling, or deferred leakage checks in a brief presented as validated.

## Worked Example

Raw brief: "Our monthly demand model reports 4% MAPE over the last two years. Can we trust it for replenishment planning?"

Packet excerpt: Point-in-time data as-of each forecast origin, no future actuals in features or preprocessing. Horizon h=1 to 4 months; out-of-sample temporal holdout is the final 6 months, chronologically held out. Backtest window: rolling-origin walk-forward evaluation window, Jan 2024 to Dec 2025, monthly origins, expanding training window. Baseline forecast: seasonal-naive and naive persistence on identical origins. Metric spec: primary MAE, secondary RMSE, MAPE with zero actuals disclosed, sMAPE, plus bias per horizon. Uncertainty: 80% and 95% prediction interval with holdout coverage and quantiles. Vintage handling: as-of vintage snapshots, final revised actuals labelled separately; slice and recent-window drift reported.

Fixture check: given `fixtures/forecast-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/forecast-bad.md` (uses target-week actuals as an input, no horizon, baseline, or metric specification, unresolved placeholder) it emits `RESULT: FAIL` with `missing-leakage-guard`, `missing-horizon`, `missing-backtest-window`, `missing-naive-baseline`, `missing-metric-spec`, `missing-temporal-holdout`, `missing-uncertainty-interval`, `missing-vintage-handling`, and `placeholder` blockers, exit code 1.

## Output Contract

- Validity verdict: leakage guard result, forecast origin and horizon, temporal holdout design, and whether any skill claim survives.
- Backtest window and baseline comparison on identical origins: model versus naive or seasonal-naive outcome stated plainly.
- Recomputed metric table overall, per horizon step, and per slice, with formulas, zero handling, and bias disclosed.
- Uncertainty assessment: interval or quantile coverage on the holdout, or an explicit unassessed flag.
- Vintage, slice stability, and drift caveats with concrete rerun actions and open items.

## Verification Before Finishing

- Run `python scripts/audit_forecast_validation.py <target> --format text --dry-run` on the draft brief and confirm exit code 0 (leakage guard, horizon, backtest window, naive baseline, metric spec, temporal holdout, uncertainty interval, and vintage handling all present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_forecast_validation.py`, `references/forecast-validation-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if future leakage is found, if the forecast origin, horizon, backtest window, or baseline is missing, or if vintage handling cannot be established, and void any comparative skill claim until a clean rerun; decline investment or trading backtests, model tuning, and forecasting from scratch, and offer the validity audit instead.

Escalate immediately when a reported metric cannot be recomputed from the supplied pairs, when MAPE zero handling is undisclosed, or when recent-window drift contradicts the headline average.

If a baseline, interval, or vintage snapshot cannot be confirmed, list it as an explicit open item rather than assuming skill.

**Degraded mode:** if origins, vintage stamps, or forecast/actual pairs are incomplete, publish a provisional leakage-risk diagnostic listing the missing evidence per check instead of inventing origins or baselines; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied brief and current decisions before continuing.

## Gotchas

- A very low error built from target-week actuals is leakage, not skill, however low it looks; the leakage guard comes before every metric.
- A model that does not beat seasonal-naive on identical windows has shown no skill, and overall averages routinely hide failing holiday, horizon, and recent-period slices.
