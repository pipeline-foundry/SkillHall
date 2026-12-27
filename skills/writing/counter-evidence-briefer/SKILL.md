---
name: counter-evidence-briefer
description: "Builds an evidence-backed counter-case brief that tests a one-sided claim, pitch memo, or board proposal against disconfirming primary evidence, rating each counterexample by scope overlap and refutation strength. Use when a high-stakes decision needs the strongest honest case against a thesis, including the steelman rebuttal the proponent would raise. Do not use for copyediting argument flow or prose of a manuscript, writing neutral literature reviews, or attacking people rather than evidence."
license: MIT
compatibility: "Portable across agent harnesses; requires read access to supplied artifacts and optional web/corpus search. No bundled scripts or network dependency."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "counter-evidence,steelman-opposition,red-team-claims,refutation-strength,evidence-testing"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Counter-Evidence Briefer

A real counter-brief hunts for **disconfirming primary evidence**, not rhetorical nitpicks. It separates a direct falsification of a claim from a boundary condition where the claim merely works less well, and it never manufactures opposition to look balanced.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. Static lint plus a domain rubric only. No promotion receipt binds this revision, so measured effectiveness is unknown.

## Use when ... Do not use for ...

**Use when** the user wants the strongest honest evidence-based case *against* a defined claim, pricing pitch, architecture proposal, or strategy thesis, and a real decision depends on that claim being true.

**Do not use for:**
- Copyediting prose, transitions, or argument flow (route to a structural text reviewer).
- Neutral literature reviews or balanced option comparisons with no adversarial stance.
- Attacking people, motives, or a team's competence instead of testing evidence.
- Deterministic checks (arithmetic, schema, hash validation) that a script should own.

## Inputs

- Target claim or memo, with explicit figures and stated scope (population, conditions, timeframe).
- The proponent's own evidence base, so the brief addresses rather than ignores it.
- Supplied primary sources, datasets, postmortems, or permission to run corpus/web searches.
- The decision at stake: what changes if the claim is false.

## Protocol

1. **Decompose.** Split the thesis into falsifiable sub-claims `C1..Cn`. Preserve the exact strength wording: `always/never` is universal; `usually/improves by X%` is probabilistic; `can improve` is existential and is *not* falsified by one failure case.
2. **Audit the proponent's best evidence.** Score design, sample size, control group, and source tier (primary vs advocacy). State plainly which claims survive scrutiny.
3. **Search three counter classes.**
   - (a) Direct counterexamples inside claimed scope: the claim predicts success, the measurement failed.
   - (b) Boundary reversals: holds in condition A, reverses in B. Tag `CONDITIONAL_BOUNDARY`, not universal falsification.
   - (c) Alternative causal explanations: correlation better explained by confounder Z. Tag `ALTERNATIVE_MECHANISM`; note the design that would separate them.
4. **Map each counter to the claim.** Record locator/URL, publication date, study or system scope, the exact counter finding, and overlap tag: `EXACT_SCOPE_MATCH`, `PARTIAL_SCOPE_OVERLAP` (name the differing parameter), or `OUTSIDE_SCOPE` (discard or relegate).
5. **Grade refutation strength.** `STRONG_REFUTATION`, `MODERATE_CHALLENGE`, `WEAK_OR_ANECDOTAL`, or `NO_MATERIAL_COUNTER_FOUND`. Record the last one honestly when the search finds nothing.
6. **Steelman the rebuttal.** For every strong counter, write the proponent's best legitimate explanation and the additional evidence that would settle the dispute.
7. **Close on decision risk.** State what breaks if `C1`/`C2` fails in *this* decision, and propose concrete pre-commitment tests or pilots to resolve contested points.

## Failure Modes / Anti-Patterns

- **Fabricated opposition:** invented studies, links, sample sizes, or failure rates.
- **Strawman claim:** restating the thesis broader or weaker, then refuting the restatement.
- **Strength inflation:** commentary or a single anecdote graded `STRONG_REFUTATION`.
- **Metric substitution:** answering an activation claim with a cost finding and calling the claim refuted.
- **Silent omission:** dropping proponent evidence that holds up, or counterexamples the rebuttal survives.
- **False balance:** manufacturing opposition instead of reporting `NO_MATERIAL_COUNTER_FOUND`.
- **Verdict drift:** ending with "clearly false" instead of decision risk and a resolving test.

Full severity grading, scope caps, and edge cases: `references/counter-evidence-rubric.md`.

## Worked Example

Claim: *"Removing onboarding steps always increases new-user activation for mobile apps."*

- `C1` is universal ("always"), so one in-scope counterexample falsifies it.
- Proponent evidence: one internal A/B test on a casual puzzle game, activation 12% → 14% (+2 points). Real but narrow: it supports removing *tutorial* screens in *one* app class.
- Counter `K1`: n=3,200 new-user RCT in a mobile banking app; removing an identity-verification explainer dropped activation 82% → 69% (−13 points, 95% CI wholly below zero). Mobile-banking activation is the claimed outcome, so overlap is `EXACT_SCOPE_MATCH`; the differing element (security explainer) is named. Grade `STRONG_REFUTATION` against the universal wording.
- Counter `K2`: enterprise SSO case study, activation unchanged 64% vs 64%, support tickets +40%. This does **not** touch the activation metric, so grade `WEAK_OR_ANECDOTAL` for `C1` and report the ticket cost separately.
- Steelman: the proponent replies that security explainers are not "friction" in the claim's sense. That defence narrows `C1` to a claim about non-essential steps — which is a different, weaker claim.
- Decision risk: if the team removes a security explainer expecting activation gains, measured activation may *fall* and abandonment rise.
- Pre-commitment test: staged rollout of one explainer removal, activation and abandonment measured with a pre-declared minimum effect size.

## Output Contract

1. **Sub-claim decomposition and proponent evidence audit** (`C1..Cn` with scope and original strength wording).
2. **Counter-evidence matrix:** counter ID, source and locator, date, exact finding, mechanism class, overlap tag, refutation-strength tag.
3. **Steelman and adjudication:** strongest proponent rebuttal per strong counter, plus the evidence that would settle it.
4. **Decision risk implications** tied to the named decision.
5. **Pre-commitment tests or pilots**, or an explicit offline gap note.
6. **Status tags** on every material claim: the four strength labels, the three overlap labels, `[UNRESOLVED]` where evidence is missing, and `[UNVERIFIED-NO-WEB]` for offline gaps.

## Verification Before Finishing

Check the delivered brief against `references/counter-evidence-rubric.md`:

- Every sub-claim keeps the proponent's original strength wording.
- Every counter carries locator, date, scope, exact finding, overlap tag, and strength tag.
- No counter graded above its evidence bar; `PARTIAL_SCOPE_OVERLAP` capped at `MODERATE_CHALLENGE`.
- A steelman rebuttal exists for every `STRONG_REFUTATION`.
- No number appears without an attributed source.
- Decision risk and at least one resolving test are present.
- Any unverified or offline gap is tagged, never silently smoothed.

If a check fails, fix the brief before delivering. Do not downgrade the checklist to match the draft.

## STOP and Escalate

- **STOP** before inventing any study, URL, or statistic. Every counter needs a supplied locator or a real search result.
- **STOP** if asked for a hit piece that hides surviving rebuttals; deliver the steelman side-by-side instead.
- **STOP** and return the reason when the claim is a definition, preference, or value statement with no falsifiable content.
- **ESCALATE** when parties dispute raw data authenticity or allege fraud; route to a domain audit rather than adjudicating it here.
- **ESCALATE** when the decision hinges on evidence neither side can supply, so a pilot or data request must precede the decision.

Format: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback

- **Offline, no local primary sources:** build the counter-case from supplied material and internal logic, tag external empirical refutations `[UNVERIFIED-NO-WEB]`, and list the exact queries to run when online.
- **Emotional or rhetorical claim text:** restate it neutrally in falsifiable form, show the restatement to the user, then test that.
- **Opposing side is commentary only:** label `COMMENTARY-TIER` and cap strength at `WEAK_OR_ANECDOTAL`.
- **Post-compaction or session resume:** re-read the active target claim and the saved deliverable, restate current findings, and only then continue; never resume from a remembered rating.

## Edge Cases

- Claim has no measurable outcome → restate into a proxy and flag proxy risk.
- Only advocacy sources on both sides → state the evidence base is too thin to decide.
- Very broad claim plus narrow counterexample → give the boundary reading, not a false universal refutation.
- Metric definitions differ across sources → normalise to absolute percentage points and say so.