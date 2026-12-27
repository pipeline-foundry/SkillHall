# Evaluation Protocol Rubric

Severity-graded review rubric for model-evaluation designs. Apply to the protocol before any trial runs, never to a measured score.

## Contents

1. Severity grades
2. Dimension rubric
3. Concrete failure modes
4. Anti-patterns
5. Quality checklist
6. Edge cases

## 1. Severity grades

- **BLOCKER** — protocol cannot support the decision it claims to inform. Do not sign off; return for revision. Any BLOCKER in dimensions 1-4 invalidates the whole plan.
- **WARN** — protocol is usable but a stated gap will probably change the conclusion. Record it in the protocol's evidence-gaps section and name the owner.
- **INFO** — clarity and reuse improvement. Acceptable to defer; never let INFO work displace a BLOCKER fix.

## 2. Dimension rubric

| # | Dimension | Passes when | Grade if absent or vague |
| :--- | :--- | :--- | :--- |
| 1 | Decision and claim | A named decision, its owner, and a falsifiable claim with a pre-stated result that would change the choice | BLOCKER |
| 2 | Population and slices | Sampling frame, known coverage gaps, and slices named before modeling; unmeasured groups labeled exploratory | BLOCKER |
| 3 | Metric validity | Primary metric tied to error costs, with direction, aggregation, tie policy, and unit of comparison | BLOCKER |
| 4 | Comparators | Both a trivial comparator (most-frequent class or no-op) and a strong incumbent | BLOCKER |
| 5 | Split and contamination | Held-out construction, duplicate and near-duplicate checks, tuning isolation, and a named leakage risk | BLOCKER |
| 6 | Uncertainty | Pre-declared interval or test, its unit of resampling, and how ties or paired items are handled | WARN |
| 7 | Decision threshold | Threshold and rationale fixed before trials, not read off results afterwards | WARN |
| 8 | Safety separation | Prohibited inputs/outputs, refusal checks, and gate rules reported apart from capability scores | WARN |
| 9 | Sample size | Justification that the planned n can detect the pre-stated effect, or an explicit power gap | WARN |
| 10 | Evidence labeling | Measured values tagged as measured, reported values tagged as reported elsewhere, everything else labeled hypothesis | INFO |

## 3. Concrete failure modes

- **Single-number summary**: one accuracy figure with no baseline, slice, or interval. Grade BLOCKER on dimensions 3-5.
- **Population drift**: evaluating on last month's traffic while the decision concerns next quarter's. Grade BLOCKER on dimension 2 until the frame is restated.
- **Test-set reuse**: the same held-out set has informed two prior model choices. Grade BLOCKER on dimension 5; require a fresh holdout or an explicit contamination caveat.
- **Metric-cost mismatch**: optimizing top-1 accuracy where a false negative costs escalation. Grade BLOCKER on dimension 3.
- **Post-hoc threshold**: the decision cut picked after seeing the trial curve. Grade WARN on dimension 7 and require re-run or a stated exploratory label.
- **Averaged safety**: safety violations folded into a mean capability score and diluted. Grade BLOCKER on dimension 8.
- **Silent slice drop**: a slice with zero or near-zero examples reported as a pass. Grade WARN; report the count, not the rate.
- **Borrowed precision**: quoting another team's reported score as this evaluation's result. Grade BLOCKER on dimension 10.

## 4. Anti-patterns

- "We will see" offered as an uncertainty method.
- Reporting a rate over fewer than a handful of examples without the denominator.
- Treating a random split as contamination control.
- Choosing a metric because it is easy to compute rather than because it matches the cost of error.
- Declaring a winner from non-overlapping-looking point estimates with no interval.
- One overall score for a system with distinct failure classes.

## 5. Quality checklist

Before sign-off, confirm all of the following are written down:

1. Decision, owner, and the result that would reverse it.
2. Target population, frame, and named coverage gaps.
3. Primary metric with direction, aggregation, and tie policy.
4. Trivial and strong comparators named.
5. Held-out construction plus duplication and leakage checks.
6. Uncertainty method and resampling unit.
7. Decision threshold fixed in advance.
8. Safety gates separated from capability reporting.
9. Every number tagged measured, reported, or hypothesis.
10. Open gaps listed with owner and the minimum evidence needed to close them.

## 6. Edge cases

- **No labels and no budget**: return a provisional design; grade every unmeasured dimension as a gap, not as a pass.
- **Tiny slices**: report counts, mark the rate uninformative, and never let a 2-example slice gate a decision.
- **Regulated domain**: stop at the safety boundary and route to human legal or safety review rather than writing the gate yourself.
- **Multi-turn or agentic system**: score the trajectory and the terminal state separately, and keep containment failures out of the capability mean.
- **Human-in-the-loop**: specify who overrides the model and how often, then measure the joint system, not the model alone.
