---
name: chart-caption-writer
description: "Write accurate, data-grounded chart captions and takeaway sentences that state units, denominators, time windows, and correlation-versus-causation limits. Use when supplied chart or table values must become concise caption prose that says what the numbers show without overstating causality or extrapolating trends. Do not use for auditing whether report figures bind to certified query IDs (route to data/chart-report-binding-auditor), checking perceptual distortion in chart encodings (route to data/perceptual-encoding-auditor), or running hypothesis tests on raw samples."
license: MIT
compatibility: "Needs the chart values, unit labels, population or denominator, and time window supplied by the requester; degrades explicitly when any of these are absent."
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "chart-captions,data-storytelling,denominators,causation-guardrails,technical-writing"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Chart Caption Writer

Turn supplied chart or table values into caption prose a reader can verify. A caption earns
trust by naming the quantity, its unit, its denominator, its window, and what the chart
cannot prove. It never upgrades an association into a cause, and it never prints a figure
it cannot trace to a supplied cell.

**Honest status:** Layer 1 playbook. The contract, rubric, and fixtures are static; field
effectiveness is unmeasured for this revision. No promotion receipt exists, so no empirical
tier is claimed.

## Use when / Do not use for

**Use when** you hold the underlying values (table cells, plotted series, or an exported
data frame), the population or denominator behind them, and a requested caption length or
takeaway angle — and you must write the caption, headline sentence, or figure note.

**Do not use for** verifying that report numbers match certified queries, diagnosing
truncated axes or misleading area encodings, designing the chart itself, or performing
statistical inference (tests, confidence intervals, power). Route those to the owning
specialists.

## Inputs

- Chart type and title, plus the values behind each series
- Unit of each axis and column (currency, persons, percent, index base)
- Population or denominator per category and per time point, including `n`
- Verbatim time window and collection method (survey, telemetry, randomized experiment)
- Caption length budget and the takeaway angle the author wants emphasised

If an input is absent, do not invent it — apply the degraded-mode rule at the end.

## Protocol

1. **Pin the quantity.** For each axis, name the measured quantity, its unit, and its
   numerator/denominator pair. "Conversion" is meaningless until it is "orders per
   checkout visit".
2. **Compute both deltas.** Produce the absolute difference in native units, the
   percentage-point delta for rate quantities, and the relative percent change
   (`delta / baseline`). Label which one appears in the prose; never print "up 2%" when
   the rate moved 2 points.
3. **Bind the population.** State `n` or the covered scope, flag subgroups that swing on
   tiny samples, and name exclusions (paid tier only, excludes free tier, three of five
   regions).
4. **Bind the window.** Quote both endpoints. If intermediate periods dipped, describe the
   net change plus the dip; never smooth a volatile series into "steadily rising".
5. **Classify the causal license.** Randomized assignment with a predeclared metric permits
   causal verbs for that metric, population, and window only. Survey, telemetry, opt-in,
   and cross-sectional data permit descriptive verbs only — "was associated with",
   "coincided with", "was higher among". Never "drove", "caused", "boosted".
6. **State the limit.** One sentence naming the specific thing the chart cannot show: the
   confounder, the excluded segment, the short follow-up, the missing denominator.
7. **Reconcile the arithmetic.** Every numeral and every subgroup rate must reproduce the
   headline figure. If group denominators do not sum to the reported total, keep the
   headline comparison, move the split into the data-check line as unresolved, and raise
   the discrepancy.

## Failure Modes and Anti-Patterns

Load `references/caption-evidence-rubric.md` for the graded catalogue. The recurring ones:

- **Point-percent conflation** — reporting a percentage-point move as a percent change, or
  the reverse. Both are computed; one is labelled.
- **Causal verb on observational data** — "the feature boosted conversion" from an opt-in
  rollout with self-selection.
- **Denominator-free rate** — "conversion improved" with no counts.
- **Invented unit** — assigning currency or persons to an unlabelled axis.
- **Extrapolation** — projecting the next period past the last supplied point.
- **Across-the-board claim** — summarising a mixed series as uniformly up.
- **Unweighted mean sold as total** — averaging group rates without group sizes.
- **Horizon drift** — a 14-day measurement described as a 30-day effect.
- **Hedge-stack** — "may have somewhat potentially increased" in place of the measured
  effect and its interval.
- **Decorative caveat** — "results may vary" appended after an overclaim instead of naming
  the confounder.

## Worked Example

Input: paid-plan monthly active subscribers from product telemetry — 41,200 (Jan 2026),
40,100 (Feb 2026), 43,300 (Mar 2026); no control group; 60-word budget.

Caption: "Paid-plan monthly active subscribers moved from 41,200 in January 2026 to 43,300
in March 2026 (+2,100, +5.1% relative), after falling to 40,100 in February (−1,100,
−2.7%). These figures cover the paid tier only, from product telemetry rather than a
controlled test, so they show the size and direction of the change but not what produced
it."

Data-check: 43,300 − 41,200 = +2,100; 2,100 / 41,200 = +5.10%. 40,100 − 41,200 = −1,100;
−1,100 / 41,200 = −2.67%. Trajectory named as a dip, not "steady growth"; causal verb
withheld because no assignment exists.

## Output Contract

Deliver exactly these parts, in order:

1. **Caption** — within the stated word budget, containing the lead comparison, the
   population/denominator qualifier, the window endpoints, and the causal framing.
2. **Computed Deltas** — absolute difference, percentage-point delta where the quantity is
   a rate, and relative percent change, each with its formula.
3. **Limitations sentence** — the specific scope, confounder, or window bound.
4. **Data-Check line** — every caption numeral restated with the arithmetic that produced
   it, tagged `[VERIFIED]`, `[UNVERIFIED]`, `[SAMPLE SIZE NOT SUPPLIED]`, or
   `[UNRESOLVED]`.
5. **Flags** — any unit, denominator, or year label that needs the analyst's confirmation,
   with the artefact locator it came from.

## STOP and Escalation

Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artefact locator> | REQUIRED_DECISION: <owner and choice>`
and halt the caption when:

- **Units are missing** — the axis carries no unit label and publishing would require
  guessing. Caption may be drafted only with "unit not specified on chart" and the
  escalation attached.
- **The denominator is missing or non-reconciling** — a rate has no counts, or group
  denominators do not sum to the stated total.
- **Causation is being demanded from observational data** — the requester insists on
  causal wording for a survey, opt-in, or telemetry series. Refuse and offer the
  association phrasing.
- **A forecast is being demanded** — projecting beyond the last supplied point is the model
  owner's decision, not the caption's.
- **A source figure contradicts another supplied figure** — do not average the conflict
  away.

## Verification Before Finishing

Check, in this order, before returning the caption:

1. Re-read `references/caption-evidence-rubric.md` and score each sentence against the
   BLOCKER list. Any BLOCKER present means the caption is not done.
2. Recompute every figure in the caption from the supplied cells; confirm the point-delta,
   the percent delta, and the relative change all agree with the data-check line.
3. Confirm each rate in the caption shows its numerator and denominator, and each rate's
   scope is stated.
4. Confirm both window endpoints are printed and no period beyond them is implied.
5. Confirm the verb register matches the supplied method.
6. Confirm the word count is inside the budget and the limitation sentence names something
   specific.

## Degraded Mode and Re-Anchoring

- **No sample size supplied.** Omit numeric `n` from published prose, use the axis
  population label, and tag `[SAMPLE SIZE NOT SUPPLIED]` in the data-check line.
- **Unit only in the chart title.** Reuse the title's unit verbatim; if two columns share
  an unlabelled unit, tag the ambiguity rather than picking one.
- **More than twenty rows.** Caption the two or three comparisons named in the takeaway
  angle; never summarise every row.
- **No takeaway angle supplied.** Lead with the largest verified change and say that is the
  selection rule.
- **After compaction or session resume.** Re-read the supplied values and the draft caption
  from the workspace, then re-run the verification list before changing any finding. Do not
  reconstruct numbers from memory.
