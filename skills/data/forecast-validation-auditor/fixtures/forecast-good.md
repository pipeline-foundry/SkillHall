# Forecast validation brief: monthly demand

Point-in-time data: every feature is as-of the forecast origin, using only values as known at that origin; no future actuals enter features or preprocessing.
Forecast horizon: h=1 to 4 months ahead from each monthly origin; out-of-sample temporal holdout: final 6 months held out chronologically, never shuffled.
Backtest window: rolling-origin walk-forward evaluation window, Jan 2024 to Dec 2025, monthly origins, expanding training window refit at each origin.
Baseline forecast: seasonal-naive and naive persistence forecast computed on identical origins and horizon.
Metric spec: primary MAE; secondary RMSE, MAPE with zero actuals excluded and disclosed, and sMAPE; bias reported per horizon.
Uncertainty: 80% and 95% prediction interval with empirical coverage on the holdout, plus quantile forecasts at 0.1, 0.5, and 0.9.
Data vintage: predictors use the vintage available at each origin; revision handling keeps a vintage snapshot and labels final revised actuals separately.
Slices: error by horizon, holiday months, and the recent 6 months reported separately so drift after the backtest window is visible.
