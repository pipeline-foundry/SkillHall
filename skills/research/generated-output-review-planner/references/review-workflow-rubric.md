# Review-Workflow Rubric

Domain rubric for judging whether a proposed human review workflow for AI-generated artifacts is release-safe. Grade every plan against sections R1-R6 and cite the section ID in findings.

## Severity Grading

| Grade | Meaning | Release consequence |
| :--- | :--- | :--- |
| BLOCKER | Workflow cannot be executed or audited as written: no named authority, unreproducible sample, no evidence fields, unbounded high-risk acceptance. | Plan rejected; do not ship the review process as designed. |
| WARN | Workflow runs but drifts, is biased, or silently leaks risk: availability sampling, unversioned checklist, unrecorded seed. | Plan accepted only with a named remediation owner and date. |
| INFO | Maturity improvement that does not change release safety: dashboards, batch metrics, reviewer training. | Advisory only; no gate. |

## R1. Risk Classification

- **R1.1 BLOCKER** - Every artifact class carries a risk tier, the concrete consequence of an error, and a review depth. Irreversible or externally visible classes (payments, legal, health, auth, published copy) get full review, never sampling.
- **R1.2 WARN** - The tier rationale is recorded. "High risk" without the named consequence is not a classification.
- **R1.3 INFO** - Tiers are revisited when the model version or artifact class changes.

## R2. Sampling Design

- **R2.1 BLOCKER** - Sampling unit, frame, rate, stratification, and selection method are stated, and selection is reproducible from a recorded seed or an explicit inclusion list.
- **R2.2 BLOCKER** - Reviewer capacity is compared numerically to volume. When high-risk volume exceeds capacity, the plan states what is blocked or queued and never claims full coverage.
- **R2.3 WARN** - Availability or convenience sampling is permitted only when declared non-probabilistic with the bias direction named.
- **R2.4 WARN** - Sample rate is not defended by observed defect rate when defect data exists.

## R3. Provenance

- **R3.1 BLOCKER** - Per artifact: prompt or instruction, model and version, generation timestamp, source inputs or citations, transforms, and a hash or immutable record where available.
- **R3.2 BLOCKER** - An artifact class with unreconstructable provenance is marked unauditable and routed to full review or held. It is never sampled.
- **R3.3 WARN** - Provenance gaps are logged as gaps, not paraphrased into coverage language.

## R4. Reviewer Evidence and Decision Codes

- **R4.1 BLOCKER** - Approval requires structured evidence: what was checked, which source it was compared against, and the outcome. Free-form "looks good" is not a decision record.
- **R4.2 BLOCKER** - Decision codes are enumerated (accept, accept-with-edit, return-to-generator, block) and mapped to next action and owner.
- **R4.3 WARN** - Reviewer qualification per artifact class is stated: domain reviewer versus generalist.
- **R4.4 WARN** - Self-approval by the generating party is prohibited for high-risk classes.

## R5. Escalation

- **R5.1 BLOCKER** - Triggers are concrete: low confidence, sensitive domain, conflicting evidence, policy edge case, reviewer disagreement.
- **R5.2 BLOCKER** - A named authority role and a resolution rule exist. Unresolved high-risk items block release instead of defaulting to pass.
- **R5.3 WARN** - Reviewer disagreement resolves to the stricter outcome until adjudicated.

## R6. Feedback and Recalibration

- **R6.1 WARN** - Defect rates are tracked by artifact class, reviewer, and sampling batch, and sampling changes are justified from that data.
- **R6.2 WARN** - Decisions are stored with the workflow version so a past verdict can be reproduced.

## Anti-Patterns

| Anti-pattern | Why it fails | Grade |
| :--- | :--- | :--- |
| "Review everything" | Silent capacity violation; review degrades into rubber-stamping. | BLOCKER |
| Availability sampling labeled random | Bias and irreproducibility hidden behind vocabulary. | WARN |
| Checklist without evidence fields | Approval is unfalsifiable after the fact. | BLOCKER |
| Escalation "if the reviewer feels it is risky" | No trigger, no authority, no blocking rule. | BLOCKER |
| Sampling applied to missing-provenance artifacts | Unauditable output passes on a percentage argument. | BLOCKER |
| Plan that ignores model version drift | Checklist and defect history from an older version are misapplied. | WARN |
| Reviewer self-approval on high-risk work | The generating party certifies itself. | WARN |

## Quality Checklist

1. Every artifact class has a risk tier, a consequence, and a review depth.
2. Volume versus capacity arithmetic is shown, with a stated overflow rule.
3. Sample frame, method, seed, and strata are reproducible by a third party.
4. Provenance fields are enumerated per artifact, with an explicit gap procedure.
5. Checklist items map to source evidence, not to tone or fluency.
6. Escalation has triggers, a named authority, and a blocking condition.
7. Metrics and recalibration ownership are named.

## Edge Cases

- **Zero review capacity**: the plan states a blocking posture, not a reduced sample rate.
- **Model version change mid-batch**: split the frame by version; never pool verdicts across versions.
- **Regulated domain without a qualified reviewer**: route the class out; never authorize a generalist by silence.
- **Conflicting sources**: record both, escalate, and withhold the artifact from release.
- **Retroactive review of released artifacts**: label it a post-release audit; it does not satisfy pre-release gating.