# Theme Traceability Rubric

Severity grading and audit criteria for thematic-analysis traceability judgments. This file is the verification authority cited by SKILL.md.

## Contents

- Severity scale
- R1 Claim-to-excerpt traceability
- R2 Codebook boundary integrity
- R3 Theme structure
- R4 Counterexample and negative-case handling
- R5 Quantitative language
- R6 Process evidence and reflexivity
- Quality checklist
- Edge cases

## Severity scale

- **BLOCKER** - claim cannot be reproduced from supplied artifacts; fix or retract before the report is usable.
- **WARN** - claim is reproducible but overstated, ambiguously bounded, or silently missing a safeguard.
- **INFO** - reporting-hygiene improvement; no effect on the truth of the claim.

## R1 Claim-to-excerpt traceability

- BLOCKER: theme claim has zero excerpt IDs behind it, or IDs resolve to no supplied excerpt.
- BLOCKER: quoted text is absent from the supplied excerpt record (fabricated or silent paraphrase).
- WARN: excerpt supports the code label rather than the interpretation being asserted.
- WARN: excerpt IDs present but no participant/case identifier, so provenance stops at the table.
- INFO: traceability table lacks a column for what the excerpt actually says.

Failure mode: **label substitution** - citing a code as evidence. A code records that text was categorized; it does not show the text says what the theme claims.
Anti-pattern: quoting a vivid phrase that never appears in the excerpt table and calling it illustrative.

## R2 Codebook boundary integrity

- BLOCKER: a code has no definition, so coding is unreproducible and every claim resting on it is unverifiable.
- WARN: two codes overlap so most segments qualify for both; reported frequencies are not separable.
- WARN: a priori versus emergent origin unstated; analyst framing cannot be separated from participant framing.
- WARN: inclusion rules exist with no exclusion rule, letting a catch-all code absorb residual data.
- INFO: definitions lack positive and negative exemplars.

Failure mode: **absorbing code** - a code broad enough ("burnout", "context") to capture most segments, yielding topics instead of claims.
Anti-pattern: resolving overlapping codes by renaming rather than re-bounding them.

## R3 Theme structure

- BLOCKER: the theme has no shared feature beyond topic; it is a heading, not a finding.
- WARN: internal homogeneity unchecked; cited excerpts inside one theme contradict each other unreconciled.
- WARN: external differentiation unchecked; two themes would be coded identically on the same excerpt.
- WARN: sub-theme presented as an independent theme, inflating apparent breadth.
- INFO: theme ordering implies hierarchy or causation the analysis never asserts.

Failure mode: **topic masquerade** - "Experiences of X" offered as an analytic theme. A topic organizes material; a claim asserts a relationship, mechanism, or range.
Anti-pattern: promoting a heading to a finding because it recurs.

## R4 Counterexample and negative-case handling

- BLOCKER: causal or universal wording ("causes", "always", "all participants") with no disconfirming-case search reported.
- WARN: negative cases exist in the coded data but are excluded from the memo without stated rationale.
- WARN: deviant cases mentioned but not analyzed for their implication for the claim's scope.
- INFO: no search procedure documented even where absence of negative cases is plausible.

Failure mode: **confirmation-only coding** - searching for instances of the theme, never for instances that should have coded into it but did not.
Anti-pattern: turning a deviant case into a limitation sentence instead of a scope constraint.

## R5 Quantitative language

- BLOCKER: "most", "majority", "dominant theme" asserted with no count and no denominator.
- WARN: counts given without the eligible-participant denominator, so proportion is undeterminable.
- WARN: frequency language used where cases, not utterances, were counted (one participant double-counted).
- INFO: raw counts reported without stating the counting unit (participant, segment, document).

Failure mode: **denominator drift** - counts collected on segments reported as if they measured participants.

## R6 Process evidence and reflexivity

- BLOCKER: coder disagreement asserted as resolved while disagreement records are absent.
- WARN: reflexivity statement is a credential, not an account of how position shaped coding decisions.
- WARN: member checking cited as validating an interpretation the members never reviewed in that form.
- WARN: saturation claimed without stating which new information stopped appearing.
- INFO: audit trail undocumented although the described process was coherent.

Failure mode: **assumed rigor** - describing "two coders reached consensus" without records, converting an absent artifact into a present claim.

## Quality checklist

1. Every theme claim has at least one resolved excerpt ID, or is graded BLOCKER.
2. Every quoted string is verifiable against supplied excerpt text.
3. Every code used in a claim has a definition and a boundary.
4. Each theme has a shared feature beyond a shared topic.
5. A negative-case search is reported, or its absence is flagged.
6. Every quantity has a unit and a denominator, or is flagged.
7. Process claims point to a record or are downgraded to unverified.
8. Severity is assigned per finding, not per section.
9. Claims depending on raw data not supplied are marked as provenance gaps.
10. The audit states what it could not check.

## Edge cases

- **Only theme summaries supplied.** Audit consistency and quantitative language, grade traceability BLOCKER-pending, and name the missing excerpt table. Never infer excerpts.
- **Excerpt IDs reused across participants.** Provenance failure unless a case identifier disambiguates; reuse of "P3" invalidates counts.
- **Translation between coding and reporting language.** Quote fidelity is uncheckable in the reporting language: INFO if a back-translation record is cited, WARN if not.
- **Secondary analysis of archived data.** Original analyst reflexivity is out of scope; grade only what the current report asserts.
- **One participant dominating a theme.** Not a defect if stated; BLOCKER only when the claim generalizes to the sample.
- **Coded by an automated tool.** Definitions and disagreement handling still apply; grade the codebook as if a human produced it.
- **Participant withdrew consent.** Any quote from that participant is a BLOCKER regardless of analytic merit.
