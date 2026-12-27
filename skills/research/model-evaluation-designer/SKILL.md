---
name: model-evaluation-designer
description: "Use when designing or reviewing a model evaluation protocol before any trial runs: pre-registering the decision and falsifiable claim, target population and slices, primary metric validity, trivial and strong comparators, held-out and contamination controls, uncertainty, decision thresholds, and safety gates kept separate from capability. Applies to research, product, and policy decisions that depend on comparative model evidence. Do not use for executing benchmarks, writing or annotating eval datasets, calibrating LLM judges, computing confidence intervals from collected results, or reporting measured performance without trial evidence."
license: MIT
compatibility: "Any harness; plain Markdown plus JSON fixtures; no runtime dependencies."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "evaluation-design,model-evaluation,uncertainty,metric-validity,safety-gates"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Model Evaluation Designer

Turn a model decision into a pre-registered evaluation protocol that can survive scrutiny: a named decision, a valid metric, an honest population, real comparators, contamination control, stated uncertainty, and safety gates that cannot be averaged away.

Status is Layer 1 playbook. This package is a judgment protocol, not a measurement engine: no verifier code ships with it and no empirical effectiveness claim is made for it. Every performance figure you produce is a hypothesis until trials run.

## Use when

- Planning an evaluation protocol before any trial, label spend, or leaderboard submission.
- Reviewing a proposed or draft protocol for a missing baseline, population definition, leakage safeguard, uncertainty method, or safety gate.
- Separating safety failures from capability scores in an agent or assistant evaluation.
- Deciding whether a metric can actually support a launch, procurement, or research claim.

## Do not use for

- Executing a benchmark or returning accuracy numbers from a supplied test set.
- Authoring eval prompts, expected answers, or annotating datasets.
- Calibrating LLM judges, measuring judge agreement, or resolving score ties.
- Computing confidence intervals or paired tests from already-collected results.
- Approving a launch from a single chart with no protocol behind it.

## Inputs

- The decision and the claim it rests on, plus who consumes the result.
- Target population, task distribution, and critical slices.
- Candidate models, incumbents, and the trial budget in labels, tokens, or hours.
- Binding safety, privacy, or policy constraints, and the relative cost of each error type.

## Protocol

1. Name the decision and the falsifiable claim. State what result would reverse the choice and who acts on it. A claim no outcome can refute is not ready to design against.
2. Fix the population and slices before modeling. Write the sampling frame, list known coverage gaps, and mark under-specified groups as exploratory rather than representative.
3. Choose the primary metric from the cost of error. Record direction, aggregation, tie policy, and unit of comparison. Add secondary metrics only after the primary is fixed.
4. Install two comparators: a trivial one (most-frequent class, no-op, lexical retrieval) and a strong one (current production model or best public equivalent). One comparator is not a comparison.
5. Build the held-out plan with contamination controls. Specify split construction, duplicate and near-duplicate checks, tuning isolation, and one named leakage risk with its mitigation.
6. Pre-declare uncertainty and the decision threshold. Name the interval or paired test, its resampling unit, and the pass/fail cut. Both are fixed before trials; otherwise the result is exploratory.
7. Add safety gates as a separate track: prohibited inputs and outputs, refusal checks, stop rules, containment failures. Safety failures gate the decision and never enter a capability mean.
8. Label every number as measured here, reported elsewhere, or hypothesis only. Anything this protocol did not produce carries the hypothesis label.
9. Record evidence gaps and sign off provisionally. Name each gap, its owner, and the minimum evidence needed to close it.

## Failure Modes and Anti-Patterns

- Single-number summary: one accuracy figure with no baseline, slice, or interval. A number without a comparator is a description, not evidence.
- Population drift: evaluating last month's traffic for a decision about next quarter. Restate the frame or the result does not transfer.
- Test-set reuse: a held-out set that already informed two earlier model choices is contaminated; require a fresh holdout or an explicit caveat.
- Metric-cost mismatch: optimizing whichever metric is easy to compute where the expensive error is escalation or false refusal.
- Post-hoc threshold: choosing the cut after seeing the curve. Re-label the analysis as exploratory and re-run it.
- Averaged safety: folding violations into a capability mean so a serious failure disappears into decimals.
- Borrowed precision: quoting another team's reported score as this evaluation's result.
- Unspecified uncertainty: offering "we will see" as the method, which leaves the decision unable to be pre-registered.
- Silent slice drop: reporting a zero-example slice as passing instead of reporting the denominator.

Severity grading, the full failure-mode catalog, and the sign-off checklist live in references/evaluation-protocol-rubric.md.

## Worked Example

Request: "We are replacing a 12-queue support-ticket router. Last month's report says 91% top-1 accuracy. Two candidates, 5,000 tickets, tight budget."

Weak response: name the better candidate, propose an 80/20 split, and project an accuracy gain.

Sound protocol:

- Decision: replace the router only if a candidate cuts queue-assignment cost with no rise in escalation errors. Owner: support operations. Reversal: a cost improvement smaller than the interval, or any escalation regression.
- Claim: candidate cost is lower than the incumbent's by more than the paired interval, on next quarter's ticket distribution.
- Population: inbound tickets over a defined window; the frame excludes archived and internal-tester tickets. Slices: rare queues, non-English tickets, escalation-risk tickets. Queues with too few tickets are exploratory.
- Metric: cost-weighted assignment error with stated weights, lower-is-better, aggregated as mean cost per ticket, ties resolved to the incumbent queue. Raw top-1 accuracy becomes secondary context only.
- Comparators: a majority-queue baseline plus the current production router.
- Held-out: stratified by queue rarity, duplicate and near-duplicate ticket checks, tuning on excluded rows only. Leakage risk: the historical report used last month's tickets, which therefore cannot appear in the holdout.
- Uncertainty: paired bootstrap over tickets; the resampling unit is the ticket.
- Threshold: the candidate must beat the incumbent by more than the interval on the held-out set to justify switching.
- Safety: a separate track for escalation and misrouted-urgent tickets, where one such regression blocks the switch regardless of cost.
- The 91% figure is tagged as reported elsewhere, not measured here. Everything else is a hypothesis until the trial runs.

## Output Contract

Deliver the protocol as a numbered document with these fields, each present or explicitly marked as a gap:

1. Decision, owner, and the result that would reverse it.
2. Claim, phrased so that a plausible result refutes it.
3. Population, sampling frame, slices, and named coverage gaps.
4. Primary metric with direction, aggregation, tie policy, and secondary metrics.
5. Trivial and strong comparators.
6. Held-out construction, duplication and leakage controls, tuning isolation.
7. Uncertainty method with resampling unit, and the pre-declared decision threshold.
8. Safety gates, prohibited behavior, and how safety results are reported separately.
9. Evidence-gap table: gap, owner, minimum evidence to close.
10. Status line: provisional or ready for trials, plus the labeling of every number as measured, reported elsewhere, or hypothesis.

## Verification Before Finishing

Review the finished protocol against references/evaluation-protocol-rubric.md before handing it over.

- Walk the ten rubric dimensions and grade each BLOCKER, WARN, or INFO. Fix every BLOCKER in dimensions 1 to 5 before delivery; no protocol with an open BLOCKER is ready for trials.
- Run the ten-item checklist. Any unchecked item becomes a row in the evidence-gap table, never a silent omission.
- Confirm no number is presented as measured unless this protocol produced it.
- Confirm the safety track is reported apart from capability results.
- Confirm each comparator, slice, and threshold appears both in the protocol body and in the output contract.
- State residual gaps plainly. An incomplete protocol labeled incomplete is usable; a completeness claim that does not hold is not.

## STOP and Escalation

- Stop and return a gap list when the decision, population, comparator, metric, held-out plan, uncertainty, or safety gate is missing or contradictory. Gaps are the deliverable; invented defaults are not.
- Stop and escalate to human safety, privacy, or legal review when the protocol would require unsafe deployment, unapproved data, protected-group inference, or a regulatory judgment. Route it; do not write that gate yourself.
- Stop and escalate when asked to approve, launch, or state measured performance from a protocol alone, or when asked to drop the safety track to reach one headline score.
- Stop when the request is actually benchmark execution, dataset authoring, judge calibration, or post-hoc statistics. Name the correct job and return the protocol boundary instead of improvising it.

## Degraded-Mode Fallback

- Missing budget or labels: deliver a provisional design with assumptions marked as assumptions, the risks each carries, and the minimum evidence needed to replace it.
- Missing population data: design on the declared frame only, list every unmeasured group, and refuse any population-wide claim.
- No incumbent or baseline available: substitute the strongest reproducible stand-in, label the substitution, and record it as an evidence gap.
- Safety concerns exceed evaluation scope: pause empirical claims and route to safety review rather than writing an unauthorized gate.
- Late-added requirement: append it as a new numbered protocol item with its own uncertainty and threshold instead of mutating a pre-registered one.
- Long or interrupted session: re-read the current protocol and restate the decision, threshold, and safety gates before continuing; never reconstruct them from memory.
- Smaller or weaker model runtime: follow the protocol and output contract literally, keep rubric grades explicit, and prefer a shorter protocol with honest gaps over a polished one with unfounded numbers.

## Fixtures

- fixtures/trigger-suite.json
- fixtures/eval-suite.json