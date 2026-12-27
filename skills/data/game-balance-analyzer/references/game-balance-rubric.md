# Game Balance Rubric

## Table of Contents

- [1. Rates: Numerator and Denominator Rules](#1-rates-numerator-and-denominator-rules)
- [2. Sample Size, Minimum Counts, and Uncertainty](#2-sample-size-minimum-counts-and-uncertainty)
- [3. Patch Baseline Comparison](#3-patch-baseline-comparison)
- [4. Segmentation by Mode, Skill Bracket, and Loadout](#4-segmentation-by-mode-skill-bracket-and-loadout)
- [5. Distribution and Outlier Handling](#5-distribution-and-outlier-handling)
- [6. Confounders and Association vs Causation](#6-confounders-and-association-vs-causation)
- [7. Economy Faucet and Sink Denominators](#7-economy-faucet-and-sink-denominators)
- [8. Severity Classes](#8-severity-classes)
- [9. Anti-Patterns](#9-anti-patterns)
- [10. Edge Cases](#10-edge-cases)

## 1. Rates: Numerator and Denominator Rules

- Every win rate states numerator and denominator as counts: `180/300 = 60.0%` wins, where the denominator is matches played with that weapon equipped at match start. Every pick rate does the same, for example `90/300` picks.
- Name the denominator unit every time: matches, unique players, rounds, sessions, or accounts. Matches and unique players are different denominators and must never be swapped silently.
- A pooled percentage without counts is not a result. An average of three percentages (55% across three modes) cannot be recomputed or pooled without each mode's numerator and denominator; an unweighted mean of percentages is not a match-level rate.
- Recompute a rate only from supplied numerators and denominators. Never average percentages without weights, and never invent a missing count to complete a table.
- Concrete failure mode: "win rate is 62%" with no denominator, so a 62/100 segment and a 620/1000 segment look identical when their uncertainty differs tenfold.

## 2. Sample Size, Minimum Counts, and Uncertainty

- State sample size per group and per segment: `n = 300` matches per weapon, matches per segment, and the minimum count rule applied before comparing groups.
- A segment below the predeclared minimum count is exploratory only: label it unstable, widen the stated uncertainty, and do not rank it against large segments as if equally measured.
- Report uncertainty for every compared rate, such as a confidence interval and the interval width, and carry that uncertainty into the conclusion sentence.
- Small samples make few-match gaps fragile: 26/40 (65%) versus 24/40 (60%) is a two-match difference, not a settled balance finding.
- Concrete failure mode: ranking a segment with 10 matches above one with 1,000 matches on point percentages alone, with no sample size or uncertainty stated.

## 3. Patch Baseline Comparison

- Compare against a named patch baseline: patch 1.2 results against the patch 1.1 baseline over a stated time window, with the same metric definitions in both periods.
- A patch baseline comparison states what else changed between periods (events, matchmaking pools, pricing, bot inclusion) or marks those changes as unknown confounders.
- Do not compare across a patch boundary as if one continuous sample; split the window at the patch change and label each side.
- Concrete failure mode: attributing a win-rate shift after patch 1.2 to the weapon when the patch also changed matchmaking, maps, or rewards.

## 4. Segmentation by Mode, Skill Bracket, and Loadout

- Segment by mode, skill bracket, and loadout before pooling: ranked versus unranked mode, each skill bracket, and each loadout segment gets its own numerator, denominator, and sample size.
- Report the pooled figure only after the segments, and check whether pooling reverses the segmented pattern (Simpson's paradox); if it does, lead with the segments.
- A segment is a condition supplied or defined in the brief, not a slice invented after seeing the outcome to flatter a claim.
- Concrete failure mode: one pooled win rate hiding that a weapon wins only in the lowest skill bracket and loses in every other segment.

## 5. Distribution and Outlier Handling

- Report the distribution, not only the mean: median, quantiles (p25, p75, p95), and the outlier share for session length, spend, damage, or matches per player.
- Mean far above median signals right skew pulled by outliers: mean gold spend 140 versus median 80 with the top 5% at 600 must be reported as a skewed distribution, not as a typical-player figure.
- State the outlier rule used (a stated quantile cut, a top-share report, or a supplied inclusion rule) and whether outliers were kept, flagged, or excluded; never delete outliers silently.
- Concrete failure mode: a mean-only balance claim where a handful of bot matches or marathon sessions move the average while the median match is unchanged.

## 6. Confounders and Association vs Causation

- List plausible confounders before any balance conclusion: matchmaking, skill bracket, player skill, loadout selection, team composition, lag and disconnects, bot inclusion, map, session length, and progression.
- State which confounders were held constant by the supplied conditions, which were segmented, and which remain unmeasured; unmeasured means named as a limit, not assumed away.
- An observed gap is an association until a design separates causes: write "associated with" for observational telemetry and reserve causal verbs for a controlled comparison the brief actually describes.
- Concrete failure mode: "the rifle caused the gap" from self-selected loadout data where stronger players chose the rifle, producing an association with no causal isolation.

## 7. Economy Faucet and Sink Denominators

- Economy observations use explicit denominators: purchases per player, gold minted (faucet) per active player-hour, gold removed (sink) per account in the window, and the count of players at zero as well as at each purchase level.
- Example shape: 500 players with 120 buying three potions, 80 buying two, and 300 buying none is 520 purchases across a 500-player denominator, or 1.04 per player.
- Report faucets and sinks separately with their own denominators; a net figure without both sides hides whether inflation or deflation comes from minting or removal.
- No monetization inference: gold spend, purchase counts, and sink rates describe the observed economy only. Do not infer willingness to pay, price elasticity, pricing, or paid-offer design from telemetry counts.
- Concrete failure mode: calling a potion a balance problem from mean spend alone, without the per-player denominator, the zero-buyer share, or the median.

## 8. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Win rate or pick rate with no denominator; no sample size or minimum count; no patch baseline where a patch comparison is claimed; mean-only claim with no distribution or outlier handling; confounders and segmentation conditions unstated; no uncertainty for a compared rate; unresolved placeholders | Fail the audit; publish a data-gaps review with the counts required, no quantitative balance claim |
| WARN | A segment below the minimum count reported as exploratory; association language slipping toward causation; lag, bots, or team composition named but unmeasured; pooled figure shown without the segments beneath it | Downgrade the conclusion, label the limit, and state the follow-up measurement |
| INFO | Extra quantiles supplied; a follow-up logging suggestion (loadout at match start, disconnect flags); a cleaner segment definition proposed for the next brief | Record for the next measurement; does not block the current review |

## 9. Anti-Patterns

- Bare percentages pooled or averaged without denominators, counts, or weights.
- Inventing synthetic metrics, targets, or outcomes to fill a missing denominator, segment, or baseline.
- Mean-only summaries that hide skew, outliers, and the median; outlier deletion without a stated rule.
- Causal verbs ("caused", "proves overpowered") attached to observational, self-selected telemetry.
- Monetization inference from economy counts: pricing, willingness to pay, or offer design drawn from faucet/sink telemetry.
- Placeholder tokens left in a brief presented as finished analysis.

## 10. Edge Cases

- Zero or tiny denominator -> report the count (for example 0/4), label the segment exploratory, and do not present the percentage as a finding.
- Simpson's paradox -> the pooled rate reverses every segment; lead with segments and name pooling as the cause of the reversal.
- Patch shipped mid-window -> split at the patch date; never pool pre- and post-patch matches into one baseline.
- Bots, lag, or disconnects in the sample -> state whether they are included, segmented, or excluded, with counts where supplied; unmeasured lag is a named confounder, not a footnote.
- Self-selected loadout or mode -> treat selection itself as a confounder and avoid causal claims until a matched comparison exists.
- Lost session context -> re-read the supplied brief and current decisions before continuing; do not carry numbers from memory.