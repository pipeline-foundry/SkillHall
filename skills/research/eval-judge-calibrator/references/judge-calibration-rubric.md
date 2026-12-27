# Judge Calibration Rubric

Concrete grading standard for calibrating a subjective judge (rubric-based model or human rater) that scores open-ended research, editorial, or arts outputs. Every finding must cite the item ID and the observed behavior.

## Severity grading

| Severity | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | Shipping the claim would mislead a decision-maker | Do not publish; fix the protocol and re-run the affected slice |
| **WARN** | Weakens reliability or hides a known bias | Report the caveat next to the number; schedule the missing check |
| **INFO** | Context that improves interpretation | Record in the report's scope notes |

## BLOCKER checks

1. **Single-number reliability.** A bare agreement figure on fewer than 30 human-reviewed items, with no counts, interval, tie rate, or abstain rate.
2. **Unmeasured position bias.** All judgments collected in one A/B order, so "prefers first answer" cannot be separated from "prefers better answer".
3. **Ties coerced to a winner.** Genuinely equal or disputed items forced to match the judge; the disagreement log deleted.
4. **Rubric drift during scoring.** Scale, tie policy, or examples changed mid-sample without a fresh slice and a recorded version.
5. **Scope inflation.** Sample-limited agreement reported as general evaluator quality, benchmark superiority, or deployment readiness.
6. **Unblinded calibration.** Raters see which system produced an output, the expected label, or a prior human score before judging.

## WARN checks

- Human review concentrated on easy items; disputed and high-risk items under-sampled.
- Agreement computed without rater identity, so inter-rater structure is invisible.
- Tie rule stated but never exercised, leaving near-equal outputs untested.
- Length or formatting correlated with score but never controlled by equal-quality short and long variants.
- No abstain channel, so "cannot judge" is recorded as a low score instead of missing data.

## INFO checks

- Sampled item mix (easy, disputed, adversarial) and its coverage of the real distribution.
- Number of repeats per item, and whether repeats were independent or cached.
- Whether the judge prompt version is pinned to a dated digest.

## Concrete failure modes

- **Order preference read as quality**: swapped pairs flip, yet the report calls the judge "slightly strict".
- **Agreement laundering**: a high pooled figure survives review while human-human disagreements vanish.
- **Tie starvation**: no tie option, so flat outputs create artificial variance that inflates apparent discrimination.
- **Anchor contamination**: humans rate after seeing judge scores and drift toward them.
- **Cherry-picked slices**: low-agreement strata quietly dropped before reporting.

## Anti-patterns

- Reporting agreement to two decimals on 15 items.
- Printing an interval computed as if items were independent when they cluster by topic.
- Treating one adjudicated disagreement as proof the judge is correct.
- Replacing a hard case with an easier one until agreement rises.
- Citing a leaderboard, paper, or vendor claim as evidence for a local judge.

## Quality checklist

- [ ] Rubric, scale, tie policy, and abstain rule frozen and dated before scoring.
- [ ] A/B order randomized, both orders judged, flip rate reported.
- [ ] Human-reviewed subset stratified across easy, disputed, and high-risk items.
- [ ] Agreement reported with numerator, denominator, interval, ties, and abstains.
- [ ] Disagreement log preserved verbatim, with adjudication outcome or explicit deferral.
- [ ] Numeric claims bounded to the sampled items in the same sentence.
- [ ] Every revision rechecked on a fresh slice; failures reported, not removed.

## Edge cases

- **All-tie slice**: report the tie rate and state the rubric does not discriminate here; never rescale to force spread.
- **One rater**: report single-rater agreement and flag inter-rater reliability as unmeasured.
- **Tiny sample (under 30)**: give raw counts and an explicitly wide interval; label conclusions provisional.
- **Near-perfect agreement on easy items only**: report per-stratum agreement, never the pooled figure alone.
- **Adjudicator unavailable**: preserve the disagreement verbatim and mark the item unresolved rather than defaulting to the judge.
- **High-stakes policy content**: any unresolved disagreement blocks deployment until human review completes.
