---
name: game-balance-analyzer
description: Interpret supplied gameplay and economy balance observations with explicit numerators, denominators, patch baselines, segmentation, distributions, and confounders. Use when reviewing supplied win or pick rates, telemetry summaries, or economy observations and separating measured association from causation. Do not use for generating synthetic metrics, monetization design, or inventing outcomes.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Game Balance Analyzer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_game_balance.py` deterministic verifier, `references/game-balance-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Interpret supplied gameplay and economy observations with explicit denominators, conditions, distributions, and confounders, separating measured association from causation.

## Inputs Expected

- Supplied dataset or summary with numerators, denominators, and metric definitions (matches, unique players, rounds, sessions, or accounts).
- Conditions for every rate: mode, skill bracket, loadout, patch, time window, and sample size per group.
- Distribution data where a mean is reported: median, quantiles, tails, and outlier handling.
- Known instrumentation limits and caveats: lag, bots, disconnects, matchmaking pool, and economy faucet/sink scope.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_game_balance.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver denominator-aware findings, segmented comparisons, confounder checks, and next measurement steps.

## Execution Protocol

1. Confirm observed versus reported values, the sample unit, time window, patch, and missing counts before interpreting any rate.
2. Recompute rates only from supplied numerators and denominators; never pool, average percentages without weights, or present a bare percentage without counts.
3. State sample size and the minimum count per segment; report uncertainty (confidence interval) for each compared rate and label small segments exploratory.
4. Compare against a named patch baseline over a stated window, splitting the sample at the patch change rather than pooling across it.
5. Segment by mode, skill bracket, and loadout before pooling, and check whether the pooled figure reverses the segmented pattern.
6. Inspect distributions with median, quantiles, and outlier share rather than relying on the mean alone; state the outlier rule used.
7. List plausible confounders (matchmaking, skill, lag, bots, team composition, loadout selection) and separate association from causation.
8. For economy observations, check faucets and sinks against per-player denominators; make no monetization inference and invent no targets or outcomes.

## Failure Modes / Anti-Patterns

- Win rate or pick rate stated without a denominator, or percentages pooled and averaged without counts or weights.
- No sample size or minimum count, so a few-match gap is presented as a settled balance finding.
- No patch baseline, pooling matches across a patch boundary as if one continuous sample.
- Mean-only claims that hide skew and outliers, with no median, quantiles, or stated outlier rule.
- Segmentation, mode, skill bracket, loadout, and confounders left unstated while a pooled figure leads the conclusion.
- Causal language attached to observational telemetry, or synthetic metrics, monetization advice, or invented outcomes supplied instead of data-gaps.

## Worked Example

Raw brief: "Rifle win rate is 62%. It feels overpowered; what should the next balance change be?" with no counts, patch, or conditions supplied.

Analysis excerpt: Rifle wins are 180/300 = 60.0% and SMG wins are 150/300 = 50.0% under patch 1.2 against the patch 1.1 baseline, same mode and skill bracket, n = 300 matches per weapon, denominator matches at weapon-equipped start. Segment by mode, skill bracket, and loadout; report median and p95 quantiles with outliers flagged; name confounders (matchmaking, loadout selection, team composition, lag, bots); state the confidence interval and uncertainty per rate, and treat the gap as an association, not proof of causation.

Fixture check: given `fixtures/balance-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/balance-bad.md` (bare percentages without denominators, no patch baseline, no sample size, no distribution handling, unresolved placeholder) it emits `RESULT: FAIL` with `missing-denominator`, `missing-sample-size`, `missing-patch-baseline`, `missing-outlier-distribution`, `missing-confounders`, `missing-segmentation`, `missing-uncertainty`, and `placeholder` blockers, exit code 1.

## Output Contract

- Findings table with numerator, denominator, rate, condition (mode, skill bracket, loadout, patch), sample size, and caveat per row.
- Patch baseline comparison and segmented results before any pooled figure, with uncertainty stated per compared rate.
- Distribution summary (median, quantiles, outlier rule) and a named confounder list separating association from causation.
- Economy faucet/sink denominators where economy is in scope, with no monetization inference.
- Data-gap list with the minimum additional counts needed and a cautious next measurement step, without fabricated targets.

## Verification Before Finishing

- Run `python scripts/audit_game_balance.py <target> --format text --dry-run` on the draft brief and confirm exit code 0 (rate defined with denominator, sample size stated, patch baseline named, distribution and outliers handled, confounders and segmentation named, uncertainty stated, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_game_balance.py`, `references/game-balance-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if denominators, metric definitions, or supplied counts are missing, if a quantitative claim is requested from bare percentages, or if asked to fabricate telemetry, invent targets or outcomes, or give monetization advice; present a data-gaps review instead of a balance verdict.

Halt any causal or nerf/buff recommendation when patch baseline, segmentation, or confounder conditions cannot be stated from the supplied brief.

If raw counts are unavailable but percentages exist, show why they cannot be pooled and list the exact counts required for reanalysis rather than estimating them.

**Degraded mode:** if denominators, segments, or patch details are incomplete, publish a qualitative review of metric definitions, segmentation, and confounders listing the missing counts per rate instead of inventing metrics; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied brief and current decisions before continuing.

## Gotchas

- A bare percentage is not a result: 62% over 100 matches and 62% over 10 matches carry different uncertainty and must never be pooled as equals.
- The pooled figure can reverse every segment (Simpson's paradox); segments lead, pooling follows only after the reversal check.
- Mean spend far above median spend is a skewed distribution with a heavy tail, not a typical-player figure.