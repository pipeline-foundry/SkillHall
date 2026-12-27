# Design Threat Rubric — Nonclinical Study Design Review

Operating rubric for `study-design-reviewer`. Every finding maps to one severity line and
one threat class below. Cite the class id (e.g. `T3`) in the review table.

## S0. Severity grading

| Severity | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | The stated question cannot be answered by the design as written; collection spent on it is wasted or misleading. | Stop at "pause"; name the minimal design change. |
| **WARN** | Answerable, but the inference is weakened or the claim is stronger than the method supports. | Record the revision and the wording the design can honestly carry. |
| **INFO** | Raises resolution or replicability without changing the inference. | Note it; never pad the table to look thorough. |

Severity follows the *claim*, not reviewer taste: a convenience sample is BLOCKER only when
population-level generalization is claimed, WARN when the claim is already scoped to context.

## S1. Threat classes

- **T1 Question–method misalignment.** Causal question answered by a single-group pre/post;
  a "how many" question answered by 12 interviews; bundled outcomes no single result settles;
  target inference never named.
- **T2 Unoperationalized constructs.** Outcome named only as a construct ("stress", "trust")
  with no instrument, scale, timing, or scoring rule; exposure defined by a self-report label
  participants cannot verify; two reviewers would score the same case differently.
- **T3 Sampling and selection.** Frame excludes the target population (volunteers, one
  employer, one platform); self-selection correlates with the outcome (teams opting into
  walking meetings are already the energetic teams); denominator unstated so response rate is
  unknowable; convenience defended by "but it is exploratory" without narrowing the claim.
- **T4 Confounding and alternative explanations.** Comparison group differs on the variable
  that plausibly drives the outcome; seasonality, history, testing, maturation untreated in a
  before/after design; confounding "controlled" with no named covariates or measurement plan;
  a proxy treated as the construct.
- **T5 Attrition, missingness, nonresponse.** No plan for who leaves, so analysis conditions
  on completers; missingness mechanism asserted rather than examined; incomplete cases
  dropped without stating how many or whether they differ; nonresponse treated as random.
- **T6 Analysis logic and uncertainty.** Test chosen before the unit of analysis is fixed
  (individual vs. team); multiple outcomes without a decision rule; precision unstated, only
  a point estimate and a threshold; no result would falsify the claim.
- **T7 Feasibility and plan integrity.** Recruitment arithmetic that cannot reach the stated
  n in the stated window; access assumed but unconfirmed; consent, incentive, or data-handling
  steps absent; the design needs precision inputs (effect size, base rate) that do not exist.

## S2. Anti-patterns in the review itself

- **Fabricated precision.** A sample-size calculation or citation with no pilot data, prior
  estimate, or verifiable source. State that precision is unverified instead.
- **Severity inflation.** Everything marked BLOCKER so the review reads decisive; it destroys
  the reader's ability to prioritize.
- **Verdict without location.** "Measures are weak" with no quote or section anchor.
- **Method transplant.** Prescribing randomization to a team with no capacity for it, or a
  design the stated constraints already exclude.
- **Silent scope creep.** Reviewing ethics approval, legal exposure, or clinical safety instead
  of the design; those are handoffs, not findings.
- **Confirmation rescue.** Rewriting the question to fit a weak design rather than flagging
  the mismatch.

## S3. Quality checklist (run before emitting)

1. Target inference named (describe / compare / explain / predict / cause).
2. Every outcome and exposure has a measurable definition with timing.
3. Sampling frame mapped to target population; denominator stated.
4. At least one named alternative explanation per causal claim, plus its handling.
5. Attrition and missingness plan present, with the analysis consequence stated.
6. Unit of analysis fixed before the test is named; uncertainty reporting specified.
7. Falsification condition stated: what result would count against the claim.
8. Every finding carries severity, class id, location, and a concrete revision.
9. Recommendation is exactly one of go / adjust / pause, with the reason attached.
10. Unresolved items are labelled assumptions needing external review, not findings.

## S4. Edge cases

- **Protocol silent on the question.** Review provisionally; grade the absence BLOCKER T1 and
  stop short of a full verdict.
- **Sample size missing but question descriptive.** Do not demand precision; require the claim
  stay descriptive and recommend a pilot if inference is later wanted.
- **Secondhand artifact (grant summary, slide deck).** Review what is present, mark sections
  that cannot be judged as pending, never infer their content.
- **Request for ethics, legal, or clinical judgment.** Escalate; do not opine.
- **Request to invent results, citations, or power figures.** Refuse; offer the bounded design
  review plus gap list.
- **Constraints exclude every defensible design.** Say so and name the weakest acceptable
  claim the current constraints can support.
