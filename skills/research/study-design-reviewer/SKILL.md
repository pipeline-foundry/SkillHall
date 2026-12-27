---
name: study-design-reviewer
description: "Reviews a nonclinical research design for question-method alignment, operational definitions, population and sampling, measures, bias and confounding, uncertainty, and feasibility. Use when the artifact is a protocol, sampling plan, or analysis plan that needs a defensible pre-collection review. Do not use for medical or legal advice, ethics-board approval, statistical modeling of collected data, or fabricating findings; refer regulated or ethics decisions to the appropriate board."
license: MIT
compatibility: "Any harness that can read a supplied protocol and return a prioritized written review."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "research-design,operational-definitions,sampling-bias,confounding,feasibility-review,nonclinical"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Study Design Reviewer

Stress-test a nonclinical study design and surface fixable threats to validity before data
collection. This is a judgment playbook: it grades what the protocol claims against what the
design can actually support. Static contract only — empirical effectiveness is unmeasured.

## When to use / when not

**Use when** the artifact is a draft protocol, sampling plan, recruitment plan, or analysis
plan for a nonclinical study and the ask is a pre-collection review: "is this defensible",
"what breaks before I collect", "what can I claim from this".

**Do not use for** ethics-board or IRB approval, medical or legal advice, statistical
modeling or diagnostics on collected data, drafting instruments or recruitment copy, or any
request to invent results, citations, or power figures. Hand those off; do not opine.

## Inputs

- Research question and the inference actually intended (describe / compare / explain /
  predict / cause)
- Draft protocol or design narrative
- Population, sampling frame, recruitment, and measure details
- Constraints: time, budget, access, incentive, ethics-review status

## Capability contract

- `read_target` — read the supplied protocol and the binding constraints; never review a
  protocol from memory.
- `verify_state` — separate what the protocol states from what you are assuming, and check
  each finding against the actual text.
- `emit_report` — deliver the review in the Output Contract shape with evidence and next step.

## Protocol

Work in this order; each step feeds the next and each finding is graded with the rubric.

1. **Frame the question (T1).** Restate the question and the target inference. Verify every
   measure and every comparison traces to it. If causal wording is used, name the design that
   would license it.
2. **Fix the definitions (T2).** Rewrite each construct into observable inclusion/exclusion,
   exposure, outcome, and analysis variables: instrument, scale, timing, scoring rule,
   and the threshold for "changed". Flag any construct that stays a word.
3. **Map the sample (T3).** Place the sampling frame against the target population. State the
   denominator. Name selection, coverage, recruitment, self-selection, attrition, and
   nonresponse risks, and the claim each one narrows.
4. **Hunt alternative explanations (T4).** For each outcome, list what else could produce the
   same result: history, seasonality, maturation, testing, selection, differential
   measurement. Separate measured, unmeasured, and proxy variables, and say which confounders
   the design can actually address.
5. **Audit the analysis plan (T5, T6).** Fix the unit of analysis before any test is named.
   Check comparison groups, confounding control, missing-data plan, multiple outcomes,
   uncertainty reporting, and the result that would falsify the claim.
6. **Test feasibility (T7).** Compare recruitment arithmetic, access, window, and incentives
   against the stated n. Where resources fail, name the minimum viable design or the weaker
   claim the constraints still support.
7. **Emit graded findings.** Each item: class id, severity, location (quote or section),
   inference threat, concrete revision, and whether it is a finding or an assumption.

## Failure modes / anti-patterns

Review failures, not protocol failures; protocol-level threat classes live in the rubric.

- **Fabricated precision.** A sample-size number, effect size, or citation with no pilot data
  or verifiable source. Precision is unverified; say so and recommend a pilot.
- **Severity inflation.** Marking everything BLOCKER so the review reads decisive. It
  destroys the reader's ability to prioritize; grade against the claim.
- **Verdict without location.** Unanchored criticism ("measures are weak") is unfalsifiable.
- **Method transplant.** Prescribing randomization to a team with no capacity for it.
- **Scope creep.** Turning a design review into ethics, medical, or legal advice.
- **Confirmation rescue.** Rewriting the research question to fit a weak design instead of
  flagging the mismatch.

## Worked example

Protocol: "Does a 20-minute mindfulness video reduce remote-worker stress?" Sixty employees
from one company, convenience recruitment. Everyone watches the video. Stress is measured
only after watching; a paired t-test is planned; no control group, no attrition plan, consent
missing.

- BLOCKER T1 — single-group post-only design cannot attribute change to the video; history
  and testing remain live alternatives. Revision: measure at baseline and follow-up, or add
  a comparison arm; otherwise the claim drops to descriptive.
- BLOCKER T2 — "stress" has no instrument, scale, timing, or scoring rule. Revision: name the
  measure and the threshold for improvement before collection.
- WARN T3 — one-company convenience sample scopes generalization to that company; state it in
  the claim rather than defending it.
- WARN T6 — a paired test with no baseline measurement is not executable as written. Revision:
  fix the unit of analysis (employee), then state the comparison and the interval reported.
- INFO T7 — 60 employees is reachable; consent and attrition handling are the real gaps.

Recommendation: **adjust** before collection; ethics review is required and is not part of
this review. Nothing here verifies a precision figure, because none exists yet.

## Output contract

1. **Verdict line:** go / adjust / pause, with the one-sentence reason.
2. **Review table:** `id | class (T#) | severity | location | inference threat | concrete fix`.
3. **Operational-definition map:** construct → instrument → timing → scoring → threshold.
4. **Sampling map:** frame → population → denominator → named biases → claim narrowing.
5. **Assumptions and handoffs:** what could not be judged, and to which reviewer it belongs.
6. **Falsification statement:** the result that would count against the claim.

## Verification before finishing

Re-read the protocol and check the review against `references/design-threat-rubric.md`:

1. Run the S3 quality checklist; every unresolved line becomes a finding or an assumption.
2. Cite a class id for every row, and a location for every row — no unanchored criticism.
3. Confirm no row asserts an empirical result, power figure, or citation that the inputs do
   not support.
4. Confirm the verdict matches the worst surviving BLOCKER: any BLOCKER present means pause or
   adjust, never go.
5. Confirm no row strays into ethics, medical, or legal judgment.

## STOP and escalate

- **Stop** when the question or outcome is unstated; review the available sections
  provisionally and request the missing section rather than inventing it.
- **Stop** when the request requires ethics-board approval, medical advice, or legal advice;
  hand off to the proper reviewer.
- **Stop** when asked to invent results, sample sizes, or citations; offer a bounded design
  review plus a gap list instead.
- **Emit `[ESCALATE]`** when constraints already exclude every defensible design: state that
  plainly and name the weakest claim the constraints can still support.

## Degraded-mode fallback

- **Incomplete protocol:** return a bounded gap list and provisional design options, not a
  full verdict.
- **Missing precision inputs:** state that precision and feasibility are unverified; recommend
  a pilot or explicit labelled assumptions.
- **Artifact unavailable or unreadable:** state that evidence is pending; never claim a live or
  empirical result.
- **Lost session context:** re-read the supplied protocol and the current decisions before
  continuing; do not review from a summary of your own earlier review.
- **Small context window:** emit one line per finding
  (`ID | CLASS | SEVERITY | LOCATION | FIX`) instead of the table.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`

## Reference

- `references/design-threat-rubric.md` — severity grading, threat classes T1–T7,
  anti-patterns, quality checklist, edge cases.
