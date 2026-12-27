---
name: creative-concept-ideator
description: "Generate and develop original alternative concepts under a real creative brief for an artwork, campaign, story, experience, game or performance. Use when early ideas converge on clichés, the brief is abstract, or different creative mechanisms need to be explored before selecting one. Do not use for translating a chosen idea into a multi-surface visual identity, choosing a fixed brand's CSS tokens, technical philosophical claims, quantitative brainstorming scores or polishing a completed work."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "ideation,creative-thinking,concepts,originality,creative-brief"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# creative-concept-ideator

Divergent concept development under a real brief: at least four mechanisms that
differ in what the audience does, notices or experiences, then one selected and
developed concept with a first tangible deliverable.

Status: `LAYER1_ONLY`, `depth_tier: playbook`. Static contract checks plus a
domain rubric only; creative effectiveness is unmeasured
(`empirical_tier: UNVERIFIED`) and no promotion receipt is bound to this
revision. The stored oracle in `fixtures/eval-suite.json` is one illustrative
solution; other choices may meet the same review criteria.

## Use when / Do not use for

**Use when**

- A brief exists and early ideas converge on one cliché, or on one mechanism with
  different surface.
- The brief is abstract enough that "what does the audience actually do" is still
  unanswered.
- Competing mechanisms (narrative viewpoint, interaction, format, sensory channel,
  staging, participation) need exploration before selection.
- A concept set must be stress-tested against hard brief constraints before any
  production work starts.

**Do not use for**

- Translating a chosen concept into a multi-surface identity, style tokens or
  visual canon; that is downstream art-direction work.
- Polishing, editing or restructuring a completed work.
- Technical or philosophical claim development, citation work, or quantitative
  scoring of ideas.
- Requests where the answer is already fixed and only approval is wanted.

## Inputs

- Brief with purpose, intended audience, medium and non-negotiable constraints
  (budget, duration, size, permissions, materials, moderation, ethics).
- Existing ideas and examples of unwanted clichés when available.
- Review criteria and selection authority when they exist; if missing, propose
  defaults labelled `[PROPOSED-CRITERIA]`.

## Protocol

1. **Anchor the brief.** Restate the underlying tension in one sentence, the
   intended audience response, and every non-negotiable constraint as a
   verbatim-checkable list. Constraints copied from the brief stay word-for-word;
   never paraphrase a limit into something softer.
2. **Pick two independent dimensions.** Name two dimensions that genuinely change
   the mechanism (for example *who acts* and *what the audience physically does*)
   and say why these two, not others, control the outcome for this brief.
3. **Diverge into at least four concepts.** Each must differ in mechanism, not
   surface. For each give: mechanism, what the audience does or notices that
   produces the effect, one concrete moment or prototype, and a cost/risk band. If
   two share a mechanism, keep the stronger and replace the other.
4. **Run the trope check.** Name the nearest familiar trope or precedent per
   concept and state the exact delta. Claim "differs from X in Y", never
   "nobody has done this".
5. **Stress against constraints.** Mark every hard constraint per concept as
   `PASS`, `REPAIR` (with the repair) or `DISCARD`. Discard violating concepts
   instead of renegotiating the brief.
6. **Compare the survivors.** Compare by brief fit, distinctness of mechanism,
   medium feasibility, audience legibility and creative risk. Argue trade-offs in
   words; no invented precision scores.
7. **Develop one.** Execution sketch: first tangible deliverable, smallest test
   that would show the concept working, feasibility unknowns, and one alternative
   direction if the choice fails review.

Load `references/concept-ideation-rubric.md` before step 3 and keep it in view
through step 7; its checklist is the pass condition for the deliverable.

## Failure modes and anti-patterns

| Failure mode | What it looks like | Correction |
| :--- | :--- | :--- |
| Surface variation | Four titles, palettes or taglines over one idea | Rewrite until the audience action differs |
| Cliché with an adjective | "A bold, disruptive take on ..." | Name the trope, state the delta |
| Brief drift | Concepts that quietly exceed budget, size or permissions | Re-run the constraint matrix, discard |
| Unfalsifiable novelty | "Nothing like this exists" | Replace with a comparison to a named precedent |
| Audience-free concept | Describes the object, never what a person does | Add the audience-mechanism line |
| Score theater | 8.7/10 creativity ratings | Trade-offs in prose only |
| Single-concept dodge | One idea plus weak decoys | Re-diverge across a second dimension |
| Feasibility hand-wave | "Production will figure it out" | Name the first deliverable and the unknown |

Anti-patterns: idea lists with no mechanism column; ideating when the brief is
merely underspecified; inventing audience research; presenting the selection as
the only responsible choice.

## Worked example

Brief: four concept directions for a small library installation on silence.
Constraints, verbatim: no amplified sound, no permanent alteration, no blocked
circulation.

1. Tension: silence is a shared condition, not an empty one. Dimensions: *what the
   visitor physically does* and *where the effect lives* (space vs. object).
2. Concepts: (a) **Borrowed pauses** — removable cards offering timed minutes of
   inward attention; mechanism is voluntary timing. (b) **Shadow archive** —
   freestanding layered translucent sheets that hide and reveal text as visitors
   move; mechanism is movement-driven reveal. (c) **Unwritten scores** — printed
   notation of imagined sounds read silently; mechanism is notation. (d) **Quiet
   correspondence** — anonymous written responses on a tabletop with staff review;
   mechanism is exchange.
3. Trope check: (b) recalls stained-glass narrative panels; delta is that the
   visitor's body, not light, does the revealing.
4. Constraint matrix: (c) passes; (d) passes with a moderation repair; (a) and (b)
   pass pending freestanding footprint checks.
5. Comparison: (b) is most legible from a distance and cheapest to fabricate; (d)
   carries misuse risk but leaves the library a record.
6. Selection (b). First deliverable: paper mockup at true footprint. Unknown:
   sheet opacity under existing light. Alternative: (c).

## Output contract

Return, in this order:

1. `Tension:` one sentence; `Constraints:` list quoted verbatim; `Criteria:`
   with `[PROPOSED-CRITERIA]` tagged when the skill supplied them.
2. `Dimensions:` the two mechanism dimensions and why they control the outcome.
3. `Concepts:` at least four entries, each with `Mechanism:`, `Audience:` (what
   the person does or notices), `Moment:` (concrete instance or prototype),
   `Cost/Risk:` band, `Trope:` nearest precedent plus exact delta, and
   `Constraints:` PASS/REPAIR/DISCARD.
4. `Comparison:` prose trade-offs across the five criteria; no numeric scores.
5. `Selection:` chosen concept, rationale, rejected alternative.
6. `Execution sketch:` first deliverable, smallest test, feasibility unknowns,
   fallback direction.
7. `Evidence status:` `[UNVALIDATED-DRAFT]` unless an artifact was actually
   reviewed; never imply observed audience response.

## Verification before finishing

Check the deliverable line by line against `references/concept-ideation-rubric.md`
and answer each explicitly:

- Do at least four concepts differ in audience mechanism, or is the reason fewer
  are defensible stated?
- Is every hard constraint present verbatim and marked PASS/REPAIR/DISCARD?
- Does each concept name a trope and a concrete delta instead of a novelty claim?
- Are all comparisons in words, with no numeric creativity scores?
- Does the selection name a first deliverable and at least one feasibility unknown?
- Does the output separate proposed work from anything actually observed or tested?

Any "no" means revise before returning. If revision is impossible without missing
input, mark the gap and continue in degraded mode.

## STOP and escalation

Emit `STOP` and halt when:

1. **Palette-only spread** — every idea changes title, color or vocabulary while
   keeping one mechanism. Re-diverge; do not select the least boring variant.
2. **Brief contradiction** — constraints conflict (for example "no projections"
   with "requires live footage"). Escalate the conflict; never silently drop a
   constraint.
3. **Specification disguised as ideation** — the answer is already fixed and
   approval is wanted. Say so and stop.
4. **Rights or harm risk** — a concept needs a real person's likeness, unlicensed
   work, or a safety-risky physical interaction. Escalate before developing it.
5. **No brief** — no purpose, audience or medium at all. Ask for the one element
   that blocks sketching, then stop.

Escalation line: `[ESCALATE] REASON: <tag> | DETAIL: <one line> | NEEDED: <decision>`.

## Degraded mode and post-compaction re-anchoring

- **No artifact access** (cannot see, hear or hold the work): work from supplied
  evidence only, tag the result `PROPOSED`, and never claim a rendition was seen,
  heard or tested.
- **No audience or review data**: label audience-response claims `[UNVERIFIED]`
  and propose the smallest test instead of asserting the effect.
- **Small or quantized context window**: produce one output-contract item per pass
  as compact lines (`ITEM: <name> | CONTENT: <text>`), then assemble; re-read the
  brief before assembling.
- **After compaction or handoff**: re-read the brief and the current concept set
  from disk, then resume at the first unwritten contract item. Never reopen a
  concept a reviewer already accepted or rejected.
- **No reviewer available**: return the set with `Evidence status:
  [UNVALIDATED-DRAFT]` and name the largest open uncertainty.

## Fixtures and craft reference

- `references/concept-ideation-rubric.md` — severity-graded divergence, trope,
  constraint, legibility and edge-case rubric.
- `fixtures/trigger-suite.json` (train/validation split) and
  `fixtures/eval-suite.json` (capability, regression, holdout).
- [Getty, vocabulary for describing an artwork](https://www.getty.edu/education/k-12-learning/describe-listen-draw/vocabulary-for-describing-an-artwork/) — formal elements and their organization.
