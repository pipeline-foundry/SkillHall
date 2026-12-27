# Metric Brief Translation Rubric

Domain rubric for `metric-brief-translator`. Grade a finished brief against every row before delivery. A single BLOCKER means the brief is not deliverable, no matter how well it reads.

## Severity scale

| Grade | Meaning | Action |
| :--- | :--- | :--- |
| BLOCKER | A reader could act on a conclusion the supplied statistics do not support. | Do not emit. Fix it, or emit under `[ESCALATE]`. |
| WARN | The claim is supportable, but a reader could misread it or a required qualifier is weakly placed. | Fix before delivery or tag `[UNRESOLVED]`. |
| INFO | Style, ordering, or emphasis that cannot change the decision. | Optional. Note it, never block on it. |

## BLOCKER failure modes

1. **Uncertainty dropped.** A point estimate appears without its interval, or a bound is rounded so it crosses zero or crosses the practical threshold. Example: interval `[-0.2%, +2.6%]` restated as "between 0% and +2.6%", deleting the downside.
2. **p-value misread.** Any sentence treating a p-value as the probability the null is true, the probability the treatment won, or `1 - p` as "probability of being better". A p-value is the probability of data at least this extreme given the null, nothing about the hypothesis.
3. **Reversal suppressed.** The aggregate favours treatment while a material segment moves the other way, and the headline is stated without `SEGMENT_REVERSAL` beside it. A footnote entry under a uniform-win headline is the same failure.
4. **Practical significance confused with statistical significance.** "Significant, therefore ship" while the whole interval sits below the decision owner's minimum practically important difference (MPID).
5. **Guardrail ignored.** A predeclared harm metric breached its threshold and the brief reports only the winning primary metric.
6. **Fabricated statistics.** Any p-value, interval, effect size, or sample size absent from the supplied readout and not marked as recomputed from supplied raw counts.
7. **Subgroup fishing promoted.** One unadjusted post-hoc slice out of many tested is presented as a discovered winner without the multiplicity caveat and the exploratory label.

## WARN failure modes

1. Segment numbers quoted with no per-segment `n`, hiding that the slice is tiny.
2. Interval translated into business units without stating the conversion or the denominator.
3. Effect given only in relative terms ("+30%") where the absolute change drives the decision.
4. The wording implies an action (launch, roll back) the decision owner has not been asked to choose.
5. A missing threshold silently replaced by an invented one instead of `MPID NOT SUPPLIED`.
6. The estimate is quoted at more precision than the readout supplied, implying accuracy the source lacks.

## INFO notes

1. Bullet order departs from the five-part contract while every part is still present and labelled.
2. The glossary line for the interval runs longer than one sentence.
3. Two equivalent phrasings of the same bound appear; harmless redundancy.

## Anti-patterns

- **Reassurance rounding**: "risk is essentially zero" used to absorb a negative interval bound.
- **Averages as verdicts**: reporting a blended rate when the segment mix differs between arms, without saying the mix moved.
- **Heroic recomputation**: deriving a pooled interval from two segment intervals and presenting it as supplied.
- **Deference framing**: writing "statistically significant" as an endorsement rather than a statement about evidence against a null.
- **Confidence laundering**: "95% confident the true lift lies in this range" phrased as a probability about the parameter rather than about the procedure.

## Quality checklist

- [ ] Every number in the brief traces to a supplied readout cell.
- [ ] Every material claim carries at least one status tag (`SEGMENT_REVERSAL`, `UNADJUSTED_SUBGROUP_HYPOTHESIS`, `GUARDRAIL_BREACH`, `BELOW_PRACTICAL_THRESHOLD`, `PRACTICAL_THRESHOLD_UNCERTAIN`, `MPID NOT SUPPLIED`, `[UNRESOLVED]`).
- [ ] The interval is stated in the metric's own units with both bounds visible.
- [ ] The MPID comparison is explicit twice: point estimate against threshold, then interval against threshold.
- [ ] Any breached predeclared guardrail appears in bullet 1, not only in bullet 5.
- [ ] The evidence-limits bullet names a concrete next verification step and who owns it.
- [ ] No sentence makes the decision owner's choice for them.

## Edge cases

- **Interval straddles the MPID.** Tag `PRACTICAL_THRESHOLD_UNCERTAIN`, state how much of the interval clears the bar and how much falls short. Never round toward the friendlier side.
- **Arms with different segment mixes.** Report the reversal and flag the mix for the experiment auditor; the mix-adjusted aggregate stays `[UNRESOLVED]` until re-stratified.
- **Guardrail breach with a non-significant primary.** The guardrail still blocks. A weak primary does not neutralise measured harm.
- **Only a segment was supplied, no overall estimate.** Report the segment and state plainly that no aggregate claim is possible.
- **Readout already flagged invalid** (peeking, sample-ratio mismatch). Stamp the brief header `READOUT VALIDITY FLAGGED` and treat nothing in it as decision-grade.
- **Owner demands a yes/no while the interval straddles the threshold.** Refuse the binary: give the interval, the threshold comparison, and the owner's explicit choice.
