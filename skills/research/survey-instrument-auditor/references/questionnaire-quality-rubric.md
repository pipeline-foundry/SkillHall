# Questionnaire Quality Rubric

Grading reference for item-, scale-, order-, sampling-, and pilot-level defects found while
auditing a survey instrument before fielding. Grade by consequence for interpretation, not by
grammatical neatness. The domain protocol lives in `SKILL.md`; this file supplies severity anchors.

## Contents
- Severity Ladder
- Item Wording Failure Modes
- Response Option Failure Modes
- Order and Routing Failure Modes
- Sampling and Inference Failure Modes
- Audit-Behavior Anti-Patterns
- Pre-Fielding Quality Checklist
- Edge Cases

## Severity Ladder

| Grade | Criterion | Examples |
| :--- | :--- | :--- |
| **BLOCKER** | Fielding the item yields uninterpretable data or an unsupported conclusion. | Double-barreled stem used as one measurement; overlapping response bins; required item a routed subgroup can never answer; "representative of all users" with no probability-sampling evidence. |
| **WARN** | Data stay interpretable, but bias, burden, or ambiguity inflates error or nonresponse. | Unanchored agree scale used for satisfaction; sensitive item placed first; 20-row matrix; no "prefer not to answer"; don't-know added without justification. |
| **INFO** | Precision, balance, or documentation gain with no validity consequence. | Inconsistent label capitalization across matrices; demographic block could follow the core outcome items. |

Severity tracks what a respondent can do with the item, not reviewer taste. Test: could two
competent analysts read one response differently and both be right? Then it is a BLOCKER.

## Item Wording Failure Modes

- **Double-barreled**: one stem, two constructs ("satisfied with pay and benefits"). Split it, or
  neither construct is measured. BLOCKER.
- **Leading / loaded**: presupposes the answer ("Don't you agree…", "our fast and reliable
  service"). BLOCKER when the disagreeing response path disappears.
- **Double negative**: "Do you disagree that the policy is not unfair?" WARN, escalating to
  BLOCKER with repetition.
- **Vague frequency or magnitude**: "often", "regularly", "a lot" with no window or anchor. WARN.
- **Absolute quantifiers**: "all", "never", "always" force false answers. WARN.
- **Reading level and jargon**: phrasing the target population does not share. WARN; BLOCKER when
  comprehension is the item's only purpose.
- **Construct drift**: the item measures something other than the construct it is keyed to. BLOCKER.

## Response Option Failure Modes

- **Exclusivity violation**: overlapping bins ("2-5", "5-10"). One respondent, two codes. BLOCKER.
- **Exhaustiveness violation**: no zero, no "none", no "other", no upper bound where a plausible
  respondent has no code. BLOCKER.
- **Unbalanced scale**: three agreement options, one disagreement option. BLOCKER for directional
  inference; WARN for descriptive use only.
- **Scale-direction inconsistency**: polarity flips mid-instrument without markers or reverse-code
  documentation. BLOCKER unless flagged and justified.
- **Mixed scale semantics**: numeric anchors whose verbal labels do not map monotonically. WARN.
- **Unlabeled endpoints** on a matrix or slider. The code's meaning is undefined. WARN.
- **Forced choice** with no don't-know, not-applicable, or prefer-not-to-answer where the population
  plausibly lacks the information. WARN; BLOCKER for sensitive or knowledge-test items.

## Order and Routing Failure Modes

- **Context contamination**: an earlier item primes a later construct. WARN; BLOCKER when the
  primed construct is the primary outcome.
- **Sensitive item first**: income, health, or identity asked before rapport. WARN.
- **Routing dead ends**: required item left visible to a subgroup that cannot answer. BLOCKER.
- **Unverified routing**: skip targets asserted but not traced end to end. WARN.
- **Matrix straight-lining risk**: long uniform grids with no attention check. WARN.
- **Burden overrun**: required items exceed the stated completion time, and that estimate is itself
  unverified until timed. WARN; BLOCKER when attrition makes the design infeasible.

## Sampling and Inference Failure Modes

- **Frame-miss**: the frame excludes a group the claim covers. BLOCKER for that claim.
- **Self-selection / volunteer list**: respondents differ from non-respondents by construction.
  BLOCKER for representativeness claims; WARN for descriptive reporting.
- **Mode coverage**: online-only or phone-only administration excludes part of the target
  population. WARN.
- **Convenience sample with weighted language**: BLOCKER.
- **Invented precision**: response rate, margin of error, or confidence interval asserted without a
  sampling design and outcome proportion. BLOCKER; never supply the number.
- **Nonresponse silence**: no plan to report item or unit nonresponse. WARN.

## Audit-Behavior Anti-Patterns

- Rewriting the whole instrument instead of returning item-level locations and minimal fixes.
- Inventing pilot statistics, timing, or completion rates so a plan looks validated.
- Softening a BLOCKER because the client wants to field today.
- Reporting "scale looks fine" without stating direction, anchors, and balance explicitly.
- Treating a Likert-looking grid as interval data inside the audit rationale.
- Polishing wording while leaving an unsupported representativeness claim standing.

## Pre-Fielding Quality Checklist

1. Every item maps to a stated construct and to the decision the survey informs.
2. No stem carries two constructs; no stem presupposes its answer.
3. Options are mutually exclusive, exhaustive, balanced, and anchored.
4. Scale direction is consistent, documented, and reverse codes are marked.
5. Routing is traced end to end with no dead ends or unreachable required items.
6. Sensitive items sit late and carry an explicit opt-out.
7. Burden is justified; only decision-serving items remain.
8. Each representativeness claim traces to frame, selection, and weighting evidence. Without it the
   claim is deleted, not softened.
9. A pilot or cognitive pretest is specified with comprehension probes, timing, nonresponse
   measurement, and written revision criteria.
10. Every number in the report is observed or labelled pending.

## Edge Cases

- **Validated published instrument**: cite the source and confirm faithful reproduction; local
  wording changes re-open the wording audit.
- **Open-ended items**: exclusivity checks do not apply; judge prompt clarity and the coding plan.
- **Product or usability panels**: representativeness is out of scope by design. Require the claim
  to be scoped to the panel and stated plainly.
- **Pre/post or longitudinal design**: wording must be identical across waves; a change is a
  BLOCKER for trend comparison.
- **Translation or multi-language fielding**: back-translation plus per-language cognitive testing;
  monolingual pilot evidence does not transfer.
- **Regulated or clinical instruments**: stop, hand off to the qualified reviewer, and report only
  design-level observations.
