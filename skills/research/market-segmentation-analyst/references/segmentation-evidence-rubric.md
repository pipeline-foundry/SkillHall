# Segmentation Evidence Rubric

Severity-graded review standard for market and customer segmentation work. Grade findings BLOCKER (claim must not ship), WARN (ship only with an explicit caveat), or INFO (improvement). Load this file when producing, reviewing, or defending a segment table.

## 1. Base and Denominator Integrity

| Check | Severity if violated |
| :--- | :--- |
| Every percentage names its base and the base count | BLOCKER |
| Counts appear alongside percentages, not instead of them | BLOCKER |
| Numerator is a subset of the stated denominator | BLOCKER |
| "Population" and "convenience sample" are distinguished | BLOCKER |
| Rows excluded from the base (nulls, test accounts, internal users) are counted and named | WARN |
| Percentages sum to 100% or the residual is explained | WARN |

Failure mode: a percentage whose base is a filtered subset presented as the whole market.

## 2. Cell Size and Claim Strength

- BLOCKER: any growth rate, churn rate, or "fastest-growing" claim computed from fewer than 5 accounts in either period.
- BLOCKER: a segment described as a market opportunity when its count is under 30 and the action depends on prevalence.
- WARN: a cell between 30 and 100 used for a rate without a stated interval or a stated caution.
- INFO: report the smallest actionable cell size for the decision instead of a general threshold.

Rule of thumb: counts below the action threshold are labeled **provisional**, never deleted. Deleting a small segment hides real signal.

## 3. Basis Validity

- Basis must be tied to the decision. Need, behavior, and usage are defensible; demographics are only defensible when the decision is about who to reach, not what to build.
- BLOCKER: inferring unobserved psychographics, willingness to pay, or intent from usage counts.
- BLOCKER: a segment defined by the outcome variable it is used to explain.
- WARN: overlapping definitions that let one account sit in two segments without a stated priority rule.
- WARN: a basis borrowed from a template without checking whether the supplied fields can support it.

## 4. Confounding and Within-Segment Variance

- BLOCKER: a causal or targeting claim where two segment attributes move together and the data cannot separate them.
- WARN: segment averages reported without a spread measure or an explicit "we have not checked variance" disclosure.
- WARN: a segment difference that disappears once tenure, plan, channel, or region is held constant.
- INFO: name the confounder explicitly and state the cross-tab needed to resolve it.

## 5. Decision Rule Quality

A decision rule is actionable only when it states all four: the segment, the action, the threshold that triggers the action, and what would change the decision.

- BLOCKER: a recommendation with no segment reference.
- BLOCKER: a recommendation whose trigger cannot be observed in the supplied data.
- WARN: a decision rule that treats a provisional segment as validated.

## 6. Market Size and Forecast Boundaries

- BLOCKER: any TAM, SAM, revenue, or demand forecast derived from segment shares alone.
- BLOCKER: extrapolating a convenience sample to a market population.
- WARN: "opportunity" language attached to a count that has no price or reach data behind it.
- INFO: state the measurement needed to size the segment instead of sizing it.

## 7. Anti-Patterns

- **Base-of-one growth**: "+300%" from one added account.
- **Denominator drift**: base silently changes between the segment table and the narrative.
- **Segment relabeling**: renaming a cluster with no new evidence to sound more strategic.
- **Confounder laundering**: presenting a joint effect as a single-attribute driver.
- **Prevalence overreach**: sample shares read as market shares.
- **Orphan holdout**: naming a validation step that never gets an owner or threshold.
- **Decimal theater**: 99.7% precision on a 40-account cell.

## 8. Quality Checklist

- [ ] Base and base count stated for every percentage.
- [ ] Counts shown next to each percentage.
- [ ] Small cells flagged provisional with the action threshold stated.
- [ ] Basis tied to the decision, not to available columns.
- [ ] Confounders named; unresolved ones marked unresolved.
- [ ] Each retained segment has a need, an evidence strength, and a decision rule.
- [ ] No market size, TAM, or forecast created from segment shares.
- [ ] Validation step has an owner, a threshold, and a data request.

## 9. Edge Cases

- **Single-segment data**: if one group dominates 90%+, report it and treat the remainder as provisional rather than forcing a three-segment story.
- **Missing totals**: percentages without a total count are not analyzable; request the count before ranking segments.
- **Overlapping multi-label segments**: state the priority rule, then report each overlap count.
- **Renamed or merged segments between periods**: refuse trend claims until the mapping is documented.
- **Zero-variance field**: a field with one value cannot define a segment; say so instead of splitting arbitrarily.
- **Supplied base already filtered**: treat the filter as a definition, not an assumption, and name it in every table.
