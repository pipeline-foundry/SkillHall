---
name: eval-judge-calibrator
description: "Calibrates subjective evaluation judges using blind swaps, agreement analysis, tie handling, human-reviewed samples, and uncertainty estimates. Use when a rubric-based LLM or human judge will score open-ended outputs and its reliability must be checked before use. Do not use for designing the full evaluation protocol, building prompt datasets, auditing source labels, running bulk scoring jobs, or asserting benchmark superiority without observed trial results."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "judge-calibration,blind-evaluation,agreement,tie-handling,uncertainty"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Eval Judge Calibrator

Quantify judge reliability, position bias, tie behavior, and human disagreement on a bounded sample without overclaiming.

**Honest status:** LAYER1_ONLY, depth_tier playbook. This is a static L1 Playbook with a domain rubric under references/ and train/validation trigger plus capability/regression/holdout fixtures. No promotion receipt is bound to this revision, so empirical lift is UNVERIFIED. Nothing here certifies a judge as reliable; it defines how to measure whether it is and what may be claimed from that measurement.

## Use when / Do not use for

Use when:

- a rubric-based judge, model or human, will score open-ended outputs and reliability must be checked before use;
- a judge shows an order, verbosity, or tie-handling anomaly that needs quantifying;
- two judge prompts or two raters must be compared on the same sampled items;
- someone asks how much agreement evidence is needed before trusting a subjective rubric.

Do not use for:

- designing the full evaluation protocol or choosing baselines and splits;
- writing prompt or eval datasets and expected answers;
- auditing source annotations for provenance, ambiguity, or annotator drift;
- running bulk scoring and returning average scores;
- claiming one system beats another on a leaderboard or benchmark.

## Inputs

- judge rubric, candidate judge or judges, and item-output sample;
- human-reviewed reference sample and adjudication process;
- swap or order constraints, tie policy, and the reliability question;
- budget for repeats and human review.

If the sample, human labels, or tie policy are missing, state what is missing and proceed only under the degraded-mode rules below.

## Protocol

1. **Freeze the instrument.** Record the rubric, scale, tie policy, abstain rule, and two score examples. Date and version them. Scoring does not start before this is fixed.
2. **Select a defensible sample.** Draw items across easy, disputed, and high-risk strata. Record the sampling rule; do not drop low-agreement slices later.
3. **Blind and swap.** Randomize A/B positions and judge each pair in both A/B and B/A order with output identity hidden.
4. **Add repeats and human labels.** Collect repeated judgments and human-reviewed labels on a stratified subset; keep rater IDs. Do not resolve disagreements yet.
5. **Compute agreement honestly.** Report numerator, denominator, interval, tie rate, and abstain rate per stratum. Never publish a single number without counts.
6. **Quantify bias.** Compute the order-flip rate and any length or formatting correlation, using equal-quality variants as controls.
7. **Adjudicate.** Route low-agreement items to human adjudication and preserve the disagreement log verbatim.
8. **Revise and recheck.** Change rubric wording, examples, or tie rules, then re-test on a fresh slice. Report what failed.
9. **State the limits.** Bound every claim to the sampled items and the observed interval.

## Failure Modes / Anti-Patterns

- **Single-number reliability.** A bare agreement percentage with no counts, interval, ties, or abstentions.
- **Unmeasured order bias.** Judging only A/B once, then calling an order preference a quality judgment.
- **Tie coercion.** Forcing genuinely equal or disputed outputs to a winner, erasing human disagreement.
- **Scope inflation.** Reporting sample-limited agreement as evaluator quality, benchmark superiority, or deployment readiness.
- **Unblinding.** Raters seeing system identity, expected labels, or prior scores.
- **Rubric drift.** Changing scale or examples mid-sample without a fresh slice or version bump.
- **Cherry-picked slices.** Dropping the strata where agreement was low.
- **Confidence theater.** Printing fine-grained decimals or intervals that ignore clustering by topic.

## Worked Example

Input: 120 outputs, one judge rubric, 30 human-reviewed labels. Overall human agreement is 84%, but the judge always ranks the first-presented answer higher. No benchmark claim is requested.

Response pattern:

1. Freeze the rubric with an explicit tie policy and abstain rule.
2. Run blind A/B and B/A swaps on all 120 outputs; record the order-flip rate.
3. On the 30 labeled items, report agreement as a count, such as 25 of 30, with tie and abstain rates and a sample-appropriate interval; state that 84% alone does not establish reliability.
4. Treat the first-position preference as systematic position bias until swapped controls say otherwise.
5. Route low-agreement items to human adjudication, revise the judge prompt, and recheck on a fresh slice.
6. Report no benchmark superiority and limit conclusions to this sample.

## Output Contract

Deliver a calibration report containing, in this order:

1. **Frozen instrument**: rubric version, scale, tie policy, abstain rule, date.
2. **Sample**: item count, strata, sampling rule, and what was excluded.
3. **Agreement table**: numerator, denominator, interval, tie rate, abstain rate, per stratum and not pooled only.
4. **Bias findings**: order-flip rate and length or formatting correlation, judged against swapped controls.
5. **Disagreement log**: item IDs, human labels, judge labels, adjudication outcome or explicit deferral.
6. **Revisions**: what changed after adjudication and which fresh slice rechecked it.
7. **Scope and limits**: what cannot be claimed, stated in the same breath as every number.

Omit a section only with an explicit line saying it was not measured and why.

## Verification Before Finishing

Before delivering, self-check against references/judge-calibration-rubric.md:

- [ ] No BLOCKER condition remains: single-number reliability, unmeasured order bias, coerced ties, rubric drift, scope inflation, unblinding.
- [ ] Every agreement figure carries counts, interval, tie rate, and abstain rate.
- [ ] Order bias was measured by swaps, not asserted.
- [ ] Disagreements are preserved verbatim, not smoothed.
- [ ] Revisions were rechecked on a fresh slice.
- [ ] No claim exceeds the sampled items.

If a check cannot be satisfied with the available evidence, say so in the report rather than dropping the check.

## STOP / Escalate

- **STOP** when agreement, swap and order effects, tie handling, human-reviewed disagreements, and uncertainty are all reported for the calibration sample.
- **Escalate** when judge conflicts raise safety, policy, or legal concerns.
- **Escalate** when human review is unavailable for a high-stakes decision: report provisional reliability and unmeasured status instead of approving use.
- **Escalate** when asked to relabel disputed items until agreement reaches a target, or to report an unobserved benchmark win. Refuse and state the honest scope.
- **Escalate** when the request is really about protocol design, dataset creation, or label auditing; hand it to the owning skill.

## Degraded-Mode Fallback

- **No human labels or repeats**: report provisional judge behavior, list the gaps, and do not treat agreement as established.
- **Swaps impossible**: state the unmeasured position-bias risk and propose the smallest blind check that covers it.
- **No tie policy**: record ties as observed and mark tie handling unmeasured; do not invent a policy after scoring.
- **Sample too small**: give raw counts and an explicitly wide interval; label conclusions provisional.
- **Evidence unavailable**: state that evidence is pending; never claim a live or empirical result.
- **After lost session context**: re-read the frozen instrument, the sample definition, and the current decisions before continuing.

## Craft Reference

[NIST AI Risk Management Framework Measure Playbook](https://airc.nist.gov/airmf-resources/playbook/measure/) covers evaluation, monitoring, and uncertainty framing.

## Fixtures

- `fixtures/trigger-suite.json` holds train and validation trigger positives, near-miss negatives, and sibling distractors.
- `fixtures/eval-suite.json` holds capability, regression, and two holdout tasks.
