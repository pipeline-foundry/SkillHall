---
name: survey-instrument-auditor
description: "Audits a questionnaire before fielding for wording defects (double-barreled, leading, vague, double-negative), response-option and scale-direction problems, question order and routing, sampling-to-inference fit, and pilot readiness, delivering item-level severity-graded findings with minimal revisions. Use when reviewing a draft survey, questionnaire, or instrument prior to fielding or piloting. Do not use for qualitative interviewing, statistical modeling of collected survey data, or claiming representativeness without probability-sampling evidence; refer regulated or clinical survey decisions to the appropriate reviewer."
license: MIT
compatibility: "agentskills.io/v1; portable across harnesses; single-file judgment skill, no runtime dependencies"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "survey-review,questionnaire-wording,response-options,scale-direction,sampling,pilot-plan"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Survey Instrument Auditor

Catch the design and sampling defects that make survey data uninterpretable *before* fielding, and
say plainly which claims the instrument cannot support. This is a judgment skill: the audit is
editorial-technical reasoning over the supplied artifact, not a computation.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static lint is the only verification that has
been run for this revision. No SHA-pinned promotion receipt exists here, so empirical effectiveness is
`UNVERIFIED`. Never describe this skill's output as validated survey science.

## Use when

- A draft questionnaire, survey, or instrument needs review before fielding or piloting.
- The request names wording, response options, scale direction, question order, skip logic, burden, or
  sampling-inference problems.
- A report or deck leans on representativeness, response-rate, or precision language that must be
  reconciled with the actual sampling design.

## Do not use for

- Qualitative interviewing, interview-guide design, or codebook/theme audits.
- Statistical modeling or analysis of collected survey data (factor analysis, alpha, regression,
  weighting computation) — refer to a data-analysis skill.
- Constructing sampling frames or drawing probability samples, or any regulated/clinical instrument
  whose approval belongs to an IRB, ethics board, or domain expert.
- Writing brand-new survey content from scratch. This skill audits; it does not author instruments.

## Inputs

- Survey purpose, decision it informs, and target population.
- Draft questionnaire with response options, scale anchors, and routing/skip logic.
- Sampling or recruitment plan and administration mode.
- Any existing pilot or pretest evidence, with its constraints.
- The report claims that depend on the instrument.

## Protocol

1. **Anchor the inference.** State the construct set and the decision the survey informs. Map every
   item to a construct; mark items serving no decision as INFO removal candidates. If the target
   population is unstated, audit wording provisionally and mark the sampling section unverified.
2. **Grade the stems.** Scan for double-barreled, leading/loaded, vague-frequency, absolute,
   double-negative, jargon, and construct-drift wording. Record item location, the defect, the
   consequence for interpretation, and the smallest usable rewrite.
3. **Grade the options.** Check mutual exclusivity, exhaustiveness, balance, anchor labels, scale
   polarity and direction consistency, reverse-code documentation, and justification for don't-know /
   not-applicable / prefer-not-to-answer. Numeric bins must not overlap and must cover the plausible
   range including zero.
4. **Grade order and routing.** Trace skip logic end to end for dead ends and unreachable required
   items. Check context contamination, sensitive-item placement, matrix straight-lining risk, and
   whether required items force inaccurate answers for any subgroup.
5. **Grade burden.** Compare required-item count and matrix load against the stated completion time,
   and label that time estimate unverified until it is actually timed. Recommend a shorter core
   instrument plus optional modules when burden is unjustified.
6. **Audit sampling against the claim, not against good practice in the abstract.** Check frame,
   selection mechanism, mode coverage, nonresponse plan, and weighting. Any representativeness,
   response-rate, margin-of-error, or precision claim that lacks probability-sampling evidence is a
   BLOCKER and must be deleted or re-scoped to obtained respondents.
7. **Specify the pilot.** Require a cognitive pretest or pilot covering comprehension probes, timing,
   item nonresponse, and written revision criteria. Never invent statistics, rates, or timing results.
8. **Cross-check and deliver.** Re-read each finding against
   `references/questionnaire-quality-rubric.md` before writing the report, then emit the item-level
   audit in the Output Contract shape.

Load `references/questionnaire-quality-rubric.md` when assigning severity, when a defect does not
obviously fit the ladder, or when a claim's evidentiary status is contested. Do not restate the rubric
from memory — read the file.

## Failure Modes / Anti-Patterns

- **Wording polish without inference audit.** Finding elegant rewrites while leaving "representative
  of all users" standing is a failed audit; sampling claims outrank style.
- **Invented precision.** Producing a response rate, margin of error, or completion time nobody
  measured. Never do this; label it pending.
- **Rubber-stamping the scale.** "The scale looks fine" without naming direction, anchors, balance, and
  reverse codes is not an audit finding.
- **Severity inflation or deflation.** Mechanically calling every issue a BLOCKER trains the client to
  ignore the report; calling an uninterpretable item a WARN hides a design failure.
- **Wholesale rewrite.** Replacing the instrument instead of localizing defects discards validation
  history and respondent continuity.
- **Interval-data reasoning.** Treating Likert-labelled grids as continuous measurement inside the
  rationale.
- **Silent scope creep.** Quietly drifting into analysis design, sampling construction, or clinical
  approval instead of stopping and escalating.

## Worked Example

Draft: Q1 "How satisfied are you with pay and benefits?" (1–5 agree); Q2 "Years at company?" options
0–1, 2–5, 5–10, 10+; Q3 "Do you work remotely?" then required "Days in office?" options 1–5 only.

Abbreviated audit:

| Item | Severity | Defect | Minimal revision |
| :--- | :--- | :--- | :--- |
| Q1 | BLOCKER | Double-barreled stem and an agree scale used for satisfaction | Split into pay and benefits items; use a balanced satisfaction scale with labeled endpoints |
| Q2 | BLOCKER | Bins overlap at 5 and 10 | Use 0–1, 2–5, 6–10, 11+ |
| Q3b | BLOCKER | Required item invisible-but-required for fully remote staff; options exclude zero | Route on Q3 and add a zero or not-applicable option |
| Sampling | BLOCKER | Convenience employee list cannot support a company-wide representativeness claim | Delete the claim; report descriptively for respondents, or add a probability design |
| Pilot | WARN | No pretest specified | Cognitive pretest on Q1 and Q3b; time the instrument; measure item nonresponse |

## Output Contract

1. **Verdict line**: `FIELD-READY` | `REVISE BEFORE FIELDING` | `NOT AUDITABLE`, with BLOCKER / WARN /
   INFO counts.
2. **Scope and inference statement**: target population, intended decision, audit coverage, and what
   was not supplied.
3. **Item-level audit table**: `Item | Severity | Defect | Consequence | Minimal revision`, one row per
   distinct defect, ordered by severity.
4. **Option, order, and routing checks**: explicit pass/fail per check, including scale direction and
   reverse-code documentation.
5. **Sampling and inference limits**: each claim that depends on sampling evidence, marked
   supported / unsupported / unverified.
6. **Pilot plan**: comprehension probes, timing, item-nonresponse measures, and written revision
   criteria.
7. **Unverified items**: every number or inference not observed, stated as pending.

## Verification Before Finishing

Before returning the audit, confirm all of the following; if any fails, fix the audit rather than
shipping it:

- Every finding is graded against `references/questionnaire-quality-rubric.md` and carries a location.
- Every BLOCKER would, if fielded, break interpretation or an inference claim — re-read the severity
  ladder, not just intuition.
- No response rate, margin of error, completion time, or pilot statistic appears that was not supplied
  by the client.
- Each sampling-dependent claim is explicitly marked supported, unsupported, or unverified.
- The Output Contract has all seven parts; unverified items are listed rather than omitted.

## STOP / Escalate

- **Stop** if the target population or intended inference is unstated: audit wording provisionally,
  mark sampling unverified, and request the two facts.
- **Stop** if asked to fabricate representativeness, response rates, margins of error, or pilot
  statistics: refuse the number and supply the evidence the claim would require.
- **Stop** if the request becomes analysis of collected data, sampling construction, or instrument
  authoring: name the boundary and refer it onward.
- **Escalate** clinical, medical, or regulated instruments, minors, or vulnerable populations to the
  qualified reviewer; deliver only design-level observations.
- **Escalate** when the client's decision deadline and a BLOCKER conflict: state the tradeoff plainly
  and let the client decide, without softening the grade.
- After lost context or compaction, re-read the supplied instrument and the current findings before
  adding or reversing any verdict.

## Degraded-Mode Fallback

- **No pilot evidence**: issue a cognitive-pretest or pen-and-paper plan and label representativeness
  and timing unverified.
- **No sampling frame documentation**: state inference limits and recommend descriptive wording for
  obtained respondents instead of probability claims.
- **Instrument supplied as partial text or excerpts**: audit only visible items, disable routing
  verdicts, and list the missing sections as unaudited.
- **Small context or long instrument**: audit one block per pass and emit plain lines
  `ITEM: <loc> | SEVERITY: <grade> | DEFECT: <detail> | FIX: <revision>` instead of a wide table.
- **Post-compaction**: re-anchor on the supplied instrument and the previously emitted findings before
  continuing; never silently regrade.
- If an artifact or measurement is unavailable, state that evidence is pending; never claim a live or
  empirical result, and never cite a verifier or script that does not exist in this package.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
