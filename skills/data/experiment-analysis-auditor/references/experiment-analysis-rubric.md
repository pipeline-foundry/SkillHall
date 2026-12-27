# Experiment Analysis Rubric

## Table of Contents

- [1. Sample Ratio Mismatch](#1-sample-ratio-mismatch)
- [2. Randomization and Assignment Integrity](#2-randomization-and-assignment-integrity)
- [3. Predeclared Primary Metric](#3-predeclared-primary-metric)
- [4. Exclusions and Intention-to-Treat](#4-exclusions-and-intention-to-treat)
- [5. Sample Size, Power, and MDE](#5-sample-size-power-and-mde)
- [6. Peeking and Sequential Testing](#6-peeking-and-sequential-testing)
- [7. Multiple Testing](#7-multiple-testing)
- [8. Uncertainty Intervals](#8-uncertainty-intervals)
- [9. Confounding and Simpson's Paradox](#9-confounding-and-simpsons-paradox)
- [10. Novelty and Heterogeneity](#10-novelty-and-heterogeneity)
- [11. Severity Classes](#11-severity-classes)
- [12. Anti-Patterns](#12-anti-patterns)
- [13. Edge Cases](#13-edge-cases)

## 1. Sample Ratio Mismatch

- State the planned split (for example 50/50), the observed counts per arm, and the sample-ratio mismatch (SRM) test result before any outcome is interpreted.
- A chi-square or exact binomial check against the planned split is the minimum evidence; report the observed ratio deviation, not only a pass label.
- Any material deviation, unexplained imbalance, or missing SRM statement blocks a causal read: suspect assignment, trigger, or logging faults first, and investigate before reporting an effect.
- Ramp-up periods need their own SRM check per ramp step; a balanced final total can hide a distorted mid-flight split.
- Concrete failure mode: control 5,000 versus treatment 5,500 on a planned 50/50 split reported as a clean win without an SRM investigation.

## 2. Randomization and Assignment Integrity

- Name the assignment unit (user, account, session, cluster), the randomization mechanism, and whether assignment is sticky across visits and devices.
- Confirm assignment happened before exposure, that ineligible units were excluded by predeclared rules, and that the trigger fired identically in both arms.
- Check pre-outcome balance on device, geography, tenure, channel, and prior activity; a large imbalance contradicts a clean randomized comparison even when randomization was claimed.
- Clustering, shared accounts, or network interference between arms must be declared; unit-level randomization under interference understates uncertainty.
- Concrete failure mode: treatment is 80% mobile and control is 40% mobile while the raw conversion gap is reported as the treatment effect.

## 3. Predeclared Primary Metric

- Require a single primary metric fixed before outcome inspection: predeclared, pre-registered, or pre-specified in a timestamped plan, with its direction and analysis population.
- Secondary, guardrail, and exploratory metrics are labelled as such; a metric chosen because it moved is exploratory regardless of its p-value.
- A metric switch after seeing results (for example purchase replaced by click) voids confirmatory status for the new metric; report the original primary result.
- State the estimand plainly: absolute difference, relative lift, or ratio, on which population, over which window.
- Concrete failure mode: the predeclared purchase metric is flat, an unplanned click metric is significant, and the click result is presented as the experiment outcome.

## 4. Exclusions and Intention-to-Treat

- Exclusion rules must be predeclared, outcome-blind, and applied identically across arms; report excluded counts per arm in a flow from assigned to analysed.
- The primary analysis population is intention-to-treat: every assigned unit, analysed as assigned. Per-protocol or cleaned populations are sensitivity analyses only.
- Post-outcome exclusions (for example removing non-openers after seeing conversion) are exploratory and must never replace the intention-to-treat result.
- Differential exclusion rates across arms are themselves a bias signal and belong in the verdict, not a footnote.
- Concrete failure mode: 800 treatment users are dropped after results are seen, the effect triples, and the cleaned figure is called confirmatory.

## 5. Sample Size, Power, and MDE

- State the planned sample size, the achieved sample size per arm, the assumed baseline rate, alpha, target power, and the minimum detectable effect (MDE).
- Compare the observed interval width with the MDE: an interval wider than the effect of interest means the readout cannot distinguish a useful effect from none.
- An underpowered null is absence of evidence, not evidence of no effect; extend, pool only if predeclared, or report inconclusive.
- Ramp-up dilution, eligibility filtering, and bot removal reduce effective sample size; the achieved, not the planned, count governs power.
- Concrete failure mode: a two-day readout with a handful of conversions claims no effect because p is above 0.05.

## 6. Peeking and Sequential Testing

- A fixed horizon stated in advance needs no sequential correction; any interim looks need a predeclared sequential plan: stopping rule, look schedule, and alpha spending function.
- Repeated unadjusted peeking at a nominal 0.05 threshold inflates the false-positive rate well above 5%; a peeked-until-significant stop is not confirmatory evidence.
- Group-sequential boundaries, alpha spending (for example O'Brien-Fleming style), or always-valid sequential methods must be named, with the adjusted threshold reported.
- Early stops for harm or guardrail breaches follow the predeclared rule too; ad hoc stopping on a favourable wiggle is peeking.
- Concrete failure mode: the p-value is checked daily, the test is stopped the first day p falls below 0.05, and the fixed-horizon result is reported.

## 7. Multiple Testing

- Count the tested family: primary and secondary metrics, subgroups, segments, interim looks, and re-cuts. The claimed win must survive correction for the family actually searched.
- Bonferroni controls the family-wise error rate for a small confirmatory family; Holm step-down is uniformly more powerful for the same guarantee.
- False discovery rate control (Benjamini-Hochberg FDR) suits larger exploratory families; label FDR-controlled findings exploratory, not confirmatory.
- Report raw and corrected results side by side; an uncorrected subgroup win beside a null corrected primary result is hypothesis generation only.
- Concrete failure mode: twenty segments are cut, one is significant at 0.05 uncorrected, and that segment alone justifies rollout.

## 8. Uncertainty Intervals

- Report a confidence interval or uncertainty interval for the primary effect (absolute and, where shown, relative), with the level stated; a p-value alone never carries a verdict.
- Read the interval, not the threshold: an interval including zero or the smallest worthwhile effect is inconclusive even if a point estimate looks favourable.
- Verify supplied rates, lifts, intervals, and p-values from counts where counts exist; flag any figure that cannot be recomputed.
- Widen or flag intervals when clustering, sequential looks, or corrections apply; naive intervals after peeking or segment shopping understate uncertainty.
- Concrete failure mode: p = 0.04 with no interval, no counts, and no correction is presented as a proven lift.

## 9. Confounding and Simpson's Paradox

- Publish a baseline balance table for pre-assignment covariates (device, geography, tenure, channel, prior conversion) before interpreting outcomes.
- Stratify by the strong prognostic variables (at minimum device and channel where relevant) and check whether the aggregate sign agrees within strata; disagreement is Simpson's paradox until explained.
- Adjustment (stratification, regression, CUPED-style variance reduction) is confirmatory only when pre-specified; post hoc adjustment chosen for its result is exploratory.
- Imbalance large enough to explain the effect blocks a causal claim: fix assignment or logging, or downgrade the readout to descriptive.
- Concrete failure mode: treatment wins overall only because it carries more mobile traffic, while control wins within every device stratum.

## 10. Novelty and Heterogeneity

- Check novelty and primacy effects: effects in the first days after exposure often decay; report results with and without an initial run-in only if that cut was predeclared.
- Heterogeneity claims need a predeclared interaction test, not separate significance inside segments; one segment significant and another not is not evidence they differ.
- New-user versus returning-user, platform, and region heterogeneity must use the corrected family of Section 7 when several segments are claimed.
- Confirm the experiment population matches the rollout population; a readout on power users or one region does not transport automatically.
- Concrete failure mode: a week-one novelty spike is extrapolated to a permanent lift, and a single significant segment is sold as targeting guidance.

## 11. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No sample-ratio (SRM) check; no randomization or assignment statement; no predeclared primary metric; no exclusion or intention-to-treat handling; no sample size, power, or MDE context; unguarded peeking or sequential looks behind a confirmatory claim; uncorrected multiple testing behind a claimed win; no confidence interval or uncertainty interval; unresolved placeholder or BOM in the readout | Block any confirmatory claim; readout is blocked or exploratory until resolved |
| WARN | Unexplained baseline imbalance; post-outcome exclusions or adjustment labelled exploratory; underpowered readout with intervals reported; short run-in with possible novelty effect; segment heterogeneity without an interaction test | Downgrade confidence, state the caveat in the verdict, close before rollout |
| INFO | Extra robustness or sensitivity cuts; additional guardrail metrics; longer-run novelty follow-up planned | Track as follow-up; does not change the verdict |

## 12. Anti-Patterns

- Peek-until-significant: checking daily and stopping at the first favourable p-value, reported as a fixed-horizon result.
- Metric shopping: promoting whichever secondary metric moved after the primary metric disappoints.
- Exclusion after results: dropping users, days, or segments post hoc until the effect is significant.
- SRM hand-wave: noting uneven arm counts and interpreting outcomes anyway without an assignment or logging investigation.
- P-value-only verdict: a threshold crossing with no interval, no counts, no power context, and no correction.
- Segment rescue: one significant subgroup presented as the real result while the corrected primary analysis is null.

## 13. Edge Cases

- Mid-flight logging outage or bot spike: SRM and exclusion counts shift together; freeze interpretation until the affected window is isolated or excluded by a predeclared rule.
- Ramp-up with changing splits: run the SRM check per ramp step and per exposure window, not only on final totals.
- Very low baseline rates: exact or count-based intervals are mandatory; normal approximations on single-digit conversions mislead.
- Interference between arms (marketplaces, shared inventory, social features): user-level intervals understate uncertainty; cluster-level analysis or a stepped design is required.
- Seasonal or weekday effects with a short window: a fixed-horizon readout shorter than one weekly cycle confounds day mix with treatment.
- Lost session context: re-read the supplied readout, plan, and current decisions before continuing; do not reconstruct a predeclared plan from memory.