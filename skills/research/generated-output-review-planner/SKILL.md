---
name: generated-output-review-planner
description: "Designs a reviewer workflow for AI-generated artifacts, covering sampling, reviewer roles, escalation, evidence capture, and reproducible provenance. Use when planning human review of AI-generated summaries, code, reports, or public-facing copy before release, or when redesigning a review process that has collapsed into rubber-stamping. Do not use for generic AI governance audits, model monitoring, serving API design, or for performing the review itself."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "review-workflow,sampling-plan,escalation,provenance,evidence-capture"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Generated Output Review Planner

Turn AI output review from an unstructured approval gesture into an executable workflow with traceable evidence, calibrated sampling, and escalation that can actually block a release.

**Honest status of this package:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract lint only; this package ships no verifier and no SHA-pinned `promotion-receipt.json` bound to this revision, so empirical lift is unmeasured. Lint alone never justifies a `VERIFIED` label.

## Use When

- Designing first-pass or replacement review for AI-generated summaries, reports, code changes, marketing copy, or legal- and health-adjacent text.
- Reviewers approve by clicking "looks good" and evidence, decision codes, and an audit trail are missing.
- Review volume must be reconciled with finite reviewer capacity without pretending full coverage is possible.
- Model or version churn is making earlier verdicts non-reproducible.

## Do Not Use For

- Organization-wide AI governance, policy audits, or compliance documentation review.
- Runtime model monitoring, drift alarms, or serving and API design.
- Performing the content review itself, copyediting artifacts, or grading model benchmarks.
- Certifying production accuracy or quality from a sample; this skill plans review effort, it does not validate measurement.

## Inputs

- Artifact types, consequence of a bad artifact, reversibility, and the release gate.
- Volume, reviewer count and throughput, turnaround constraint.
- Available generation metadata: prompts, model and version, sources, transforms, existing logs.
- Reviewer roles, qualifications, and who may authorize a block.

Missing inputs are recorded as gaps; they are never filled with plausible defaults.

## Protocol

1. **Classify.** Give every artifact class a risk tier, the concrete consequence of an error, and a review depth: full, sampled, or post-release audit. Irreversible or externally visible classes default to full review.
2. **Budget capacity honestly.** Compare high-risk volume against reviewer throughput. When high-risk volume exceeds capacity, state what is blocked or queued and get that accepted before sampling anything else.
3. **Design the sample.** Fix the sampling unit, frame, rate, stratification, and selection method. Record volume, artifact version, selection seed, and the selected IDs so a third party can reproduce the sample.
4. **Specify provenance per artifact.** Prompt, model and version, generation timestamp, source inputs or citations, transforms, and an immutable record or hash. Where provenance is missing, record the gap and route that class to full review.
5. **Define reviewer evidence.** Each checklist item points at a source to compare against: ticket, diff, citation, test run. Enumerate decision codes with next action and owner. Free-form approval is not a decision.
6. **Set escalation.** Triggers: low confidence, sensitive domain, conflicting evidence, policy edge case, reviewer disagreement. Name the authority role. Unresolved high-risk artifacts block release; silence resolves to block, not pass.
7. **Close the loop.** Track defect rates by class, reviewer, and batch; recalibrate sampling from that data; store decisions with the workflow version used.

## Failure Modes and Anti-Patterns

| Failure | Symptom | Fix |
| :--- | :--- | :--- |
| Coverage fiction | "Review all 5,000 daily" with 350 slots | Capacity arithmetic plus an overflow rule |
| Sampling theater | Random sample with no frame, seed, or selection log | Record frame, seed, selected IDs |
| Rubber-stamp approval | Approval field is a checkbox or "LGTM" | Evidence fields and decision codes |
| Provenance laundering | Missing sources averaged into a sample rate | Mark class unauditable; full review |
| Orphan escalation | Triggers exist, nobody is named, nothing blocks | Named authority plus blocking rule |
| Version drift | One checklist pools verdicts across model versions | Split frame by version; re-baseline |
| Reviewer self-approval | Generator also signs off on high-risk output | Independence rule per class |

## Worked Example

Brief: 6,000 support summaries per day, 350 review slots, refund summaries high-risk.

- **Risk:** refund summaries are high risk and get full review; general summaries are standard and are sampled.
- **Capacity:** refund volume of 500 per day exceeds 350 slots, so 150 per day queue and refund release is held until cleared. General summaries cannot borrow that capacity.
- **Sample:** general summaries sampled at 8% of the day's frame with a recorded seed, stratified by support queue.
- **Provenance:** source ticket, prompt template, model and version, timestamp, generation config hash.
- **Evidence:** the reviewer maps each factual claim to the ticket, records the claim-to-source mapping, selects a decision code, and names the owner when returning an artifact.
- **Escalation:** conflicting amounts, legal or safety wording, and reviewer uncertainty escalate to the support lead; unresolved refund summaries do not ship.

## Output Contract

Return these sections in this order:

1. **Artifact classes and risk tiers** - class, consequence, reversibility, review depth.
2. **Capacity arithmetic** - volume, throughput, overflow rule, what is blocked.
3. **Sampling design** - unit, frame, rate, strata, seed, selection record.
4. **Provenance schema** - required fields per artifact and the gap procedure.
5. **Reviewer checklist and decision codes** - evidence required per item, next action, owner.
6. **Escalation matrix** - trigger, authority role, blocking condition, resolution rule.
7. **Audit and recalibration** - tracked metrics, review cadence, versioning of decisions.
8. **Open gaps** - every missing input, flagged, with the conservative assumption used.

Figures come from the brief. Any number not read from a supplied source is tagged `[UNVERIFIED]`.

## Verification Before Finishing

Check the plan against `references/review-workflow-rubric.md` before delivering:

- Every BLOCKER item in R1-R5 is satisfied or explicitly escalated as unsatisfiable.
- No sampled class carries an artifact with missing provenance.
- Capacity arithmetic uses the supplied numbers and shows an overflow rule.
- Escalation names a role and a blocking condition.
- No claim of measured defect rates or empirical effectiveness appears anywhere.

Report unmet BLOCKER items as `FAIL / NOT SHOWN`; do not soften them into suggestions.

## STOP and Escalation Rules

Emit `[ESCALATE]` and stop instead of delivering a plan when:

1. **No named authority.** The requester cannot name who may block a release. Return the plan with a blocking escalation-role placeholder; never assume approval power exists.
2. **Provenance absent at class level.** No prompt, model version, or source records exist and none can be captured. Mark the class unauditable and require source snapshots before release.
3. **Risk tiers undefined and consequence unknown.** Apply conservative provisional triage (full review), tag it `[UNVERIFIED]`, and require owner confirmation.
4. **Requester asks to certify quality from a sample.** Refuse; a sampling plan governs review effort and does not prove accuracy.
5. **Demand for full coverage beyond stated capacity.** Record the contradiction and the overflow rule; never write a plan that depends on unpaid capacity.

## Degraded-Mode Fallback

- No sampling frame: use a consecutive batch with timestamps and state plainly that it is not probabilistic.
- No model version metadata: require source snapshots and a manual provenance log before release; never infer a version.
- No defect data: state that defect rates are unmeasured and recalibration is pending rather than inventing a baseline.
- Reviewer throughput unknown: model capacity as a range and flag every conclusion that depends on the upper bound.
- Deterministic checks unavailable: state which checks remain pending and tag the plan `[UNVERIFIED-LOCAL-RUN]`.
- After lost session context: re-read the supplied brief and the decisions already recorded before continuing; do not restate earlier assumptions as findings.

## References

- `references/review-workflow-rubric.md` - severity grading, R1-R6 criteria, anti-patterns, quality checklist, edge cases.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`