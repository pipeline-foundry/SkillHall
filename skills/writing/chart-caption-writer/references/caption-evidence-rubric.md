# Chart Caption Evidence Rubric

Load this file before finalizing any caption, and whenever a caption states a change, a
comparison, or a causal claim. Grades apply to the caption text, not to the chart.

## Severity Grading

- **BLOCKER** — the caption is factually wrong, unlicensed causally, or unattributable.
  Never ship. Either fix the sentence or escalate to the analyst who owns the data.
- **WARN** — the caption is defensible but ambiguous: a careful reader could draw the
  wrong magnitude, denominator, or trajectory. Fix before external publication.
- **INFO** — stylistic tightening that does not change the claim. Fix opportunistically.

## BLOCKER Failure Modes

1. **Point-percent conflation.** "Up 2%" when the rate moved 4.0% -> 4.4% (that is
   0.4 percentage points and 10% relative). Both numbers must be computed separately and
   the label must say which one is printed.
2. **Causal verb on observational data.** "drove", "caused", "because of", "boosted",
   "lifted" applied to survey, telemetry, cross-sectional, or opt-in data with no
   randomized assignment. Substitute "was associated with", "coincided with",
   "was higher among".
3. **Missing denominator.** A rate with no numerator/denominator pair ("conversion
   improved") is unfalsifiable. State counts where supplied: 22,880 of 520,000.
4. **Invented units.** Assigning dollars, users, or percent to an unlabeled axis. If no
   unit label exists, write "unit not specified on chart" and escalate.
5. **Extrapolation past the last data point.** Projecting next quarter or next year from
   a supplied window. Forecasts belong to the model owner, not the caption.
6. **Aggregate arithmetic that does not reconcile.** Group denominators that do not sum
   to the reported total, or subgroup rates that cannot reproduce the headline rate.
   Flag the gap, exclude the split from the caption, do not silently average.
7. **Counter-directional total.** "Across the board" when at least one series moved the
   other way. Name each direction explicitly.

## WARN Failure Modes

- **Tiny-n swing.** A rate computed on n=2 or n=3 presented as a trend. Say how many
  subjects produced the movement.
- **Unstated scope.** "Users" without "paid plans only", region set, or device filter.
- **Silent trajectory smoothing.** "Rose steadily" over a window with intermediate dips.
  Report net change plus volatility.
- **Unweighted mean presented as total.** Averaging per-group rates without group sizes
  is not overall growth; label it "unweighted mean across the N groups".
- **Horizon drift.** An experiment measured at 14 days described as a 30-day effect.
- **Unhedged comparison across unequal populations.** Comparing a clinic or cohort with a
  different case mix as if the populations were equivalent.
- **Dropped uncertainty.** A confidence interval supplied in the source but absent from
  the caption.

## INFO Failure Modes

- Rounding a figure in the caption without noting the rounding.
- Redundant restatement of the chart title.
- Adverb inflation ("surged", "rocketed", "smashed") on a 1–3% movement.

## Anti-Patterns

- **The confident opener.** "X transformed retention." Verdict first, evidence never.
- **The percent hedge stack.** "May have potentially somewhat increased" — hedges do not
  substitute for stating the measured effect, its denominator, and its window.
- **The orphan comparison.** "Better than last year" with no prior-period figure printed.
- **The decorative caveat.** "Results may vary" appended after an overclaim. A limitation
  sentence must name the specific confounder, exclusions, or window.
- **Data-check theater.** A verification line that repeats the caption instead of showing
  the arithmetic that produced each figure.

## Quality Checklist

- Every numeral in the caption traces to a supplied cell or a shown computation.
- Percentage-point delta and relative percent change are both computed; only the labeled
  one appears in prose.
- Population qualifier present: n, covered scope, or explicit "[SAMPLE SIZE NOT SUPPLIED]".
- Time window bound verbatim with both endpoints.
- Causal license matches the supplied method, not the author's enthusiasm.
- One limitation sentence naming what the chart cannot show.
- Word count within the requested budget.

## Edge Cases

- **Rate with no denominator but a count:** state the count and mark the rate unverified.
- **Only two time points:** describe the difference; never call it a trend or acceleration.
- **Randomized experiment with supplied CI:** causal language is licensed for the tested
  metric, population, and window only; the CI bounds are quoted, not paraphrased.
- **Subgroup split that fails to reconcile:** keep the headline comparison, move the split
  into the data-check line as unresolved.
- **Missing year labels:** state the month and flag the year as pending confirmation.
- **Densities, indices, or ratios:** name the base explicitly (per 100,000, index 2019=100).
