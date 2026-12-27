---
name: editorial-metaphor-mapper
description: "Maps an abstract editorial or policy thesis into concrete, non-cliché visual metaphor concepts. Use when you have a causal claim from an article (economics, policy, science, technology) and need cover, opener, or feature art ideas that carry the argument's mechanism with explicit property mappings, a stated misleading misreading, and a breakdown boundary. Do not use for execution-level illustration briefs with render, color, or brush specifications (route to an illustration brief director), decorative pattern or logo design, art direction of finished artwork, or writing the article's body prose."
license: MIT
compatibility: "agentskills.io/v1 portable; no tool, shell, or script dependency"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "visual-metaphor,editorial-illustration,concept-mapping,anti-cliche,misleading-metaphor"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Editorial Metaphor Mapper

A usable editorial metaphor carries the argument's **mechanism**, not its mood. This skill converts a thesis into three or more concept directions, each with an explicit claim-to-visual mapping, the strongest misreading a viewer could form, and a boundary where the metaphor stops being true.

Status: `LAYER1_ONLY`, depth tier `playbook`, empirical tier `UNVERIFIED`. Judgment quality is graded by the rubric in `references/editorial-metaphor-rubric.md`; no measured effectiveness claim is made here.

## Use when

- An article thesis with two to four causal claims needs cover, opener-spread, or feature art concepts.
- An existing concept must be stress-tested for the misleading position it implies.
- An editor rejects a concept and needs orthogonally different directions, not a recolor.

## Do not use for

- Execution-level illustration briefs (render specs, palette, brush or line treatment) — that is downstream work.
- Logo, wallpaper, pattern, or brand identity design.
- Judging a finished painting's composition or color balance.
- Editing the article's argument or prose.

## Inputs to collect

1. Thesis paragraph or at least one causal claim sentence.
2. Nuance or tradeoff the writer forbids losing.
3. Placement and aspect ratio (cover, opener, inline spot).
4. Clichés already rejected by the editor.
5. Banned stances: anything the publication will not appear to endorse.

## Protocol

1. **Extract the mechanism.** Write one sentence of the form "X does A to Y, therefore Z follows, because W." If the input names only a topic ("semiconductor export policy", "AI in healthcare"), the mechanism is missing — go to STOP.
2. **Freeze the banned list.** Record the editor's rejected tropes plus stock defaults: lightbulb for ideas, jigsaw for solutions, handshake for deals, tightrope or lifebuoy for risk, greenhouse for climate. Banned tropes never return, including "ironic" or recolored versions.
3. **Generate three to four directions across distinct physical families** — hydraulic or pressure, geological or erosive, optical or refractive, acoustic, mechanical gearing, botanical graft, thermal. Distinctness is checked by family, not by subject matter.
4. **Build the mapping table per concept.** Three columns minimum: claim element, visual element, process or tension rendered as an action or physical state. Add a fourth row group for what the image leaves out.
5. **Run the misreading test.** State the strongest way a viewer could read the image as arguing the opposite or an unintended policy position. Then either adjust the visual or escalate.
6. **Write the breakdown boundary.** One sentence naming where the physical analogy stops holding (e.g. wind sorts by weight; markets sort by price expectations subject to policy).
7. **Rank and recommend one primary concept** on mechanism fidelity first, thumbnail legibility second. Flag any concept that needs a writer fact-check.

## Failure Modes / Anti-Patterns

| Failure mode | Signature | Correction |
| :--- | :--- | :--- |
| Topic-noun substitution | Concept depicts the sector instead of the claim | Rewrite concept from the mechanism sentence, not the subject |
| Direction reversal | Causal arrow points opposite to the thesis | Redraw flow, re-test mapping table |
| Orphan visual | Element in the picture maps to no claim | Cut it or map it explicitly |
| Vibes-first drift | Elegant image, thesis retrofitted to it | Discard; regenerate from claim |
| Symbol stacking | Three metaphors in one frame | Split or cut to the single dominant tension |
| Irony laundering | Banned trope admitted as parody or restyle | Remove; parody is a separate editorial decision, not this skill's call |
| Stance leakage | Blame assigned to a group the text never blames | Neutralize the blamed element, flag the decision |
| Boundless metaphor | No breakdown line, or one that only restates the image | Write a boundary naming a real disanalogy |
| Mapping inflation | Ten-plus rows for a one-sentence claim | Compress to the load-bearing rows |
| Fabricated mechanism | A cause appears that the writer never wrote | Tag `[UNRESOLVED]` and ask the writer |

## Worked Example (compressed)

Thesis: "Cheap reusable components let a thousand companies ship fast, but the whole stack depends on two volunteer maintainers, so one exhaustion empties every shelf."

- Mechanism: eliminating redundant independent parts concentrates systemic failure in one weakly supported node.
- Banned: jigsaw, handshake.
- Concept A, hydraulic family: a warehouse of identical shelves fed by one hairline-short valve held by two hands. Mapping: shelves→downstream products; valve→shared component; hands→maintainers; fast fill→speed of reuse. Misreading: rust on the valve implies slovenliness rather than under-support — draw the valve precise and clean. Boundary: pressure transmits instantly through fluid, whereas code faults propagate per dependency path.
- Concept B, botanical: an orchard of identical grafts on one shallow rootstock, two gardeners. Misreading: monoculture blamed as unnatural cheating rather than accepted as efficient; keep the orchard high-yield and legitimate. Boundary: roots regrow over a season; dependency breaks in milliseconds.
- Concept C, mechanical: a single brass bearing carrying a thousand flat bedplatens. Misreading: implies wear-out over time rather than sudden single-point failure. Boundary: bearings degrade continuously; code fails discretely.
- Primary: Concept A for thumbnail clarity and direct mapping of the two-hands constraint. Writer fact-check: does the text blame maintainers or funders?
- Rubric check: R1–R6 pass; two items tagged `[ASSUMED]` (aspect ratio, series continuity).

## Output Contract

1. **Mechanism sentence** (or `[UNRESOLVED]` with the missing claim quoted back).
2. **Banned-cliché list** applied, plus stock tropes auto-banned.
3. **Three or four concepts**, each labelled `Concept N — <title> (<physical family>)` with: mapping table (claim element, visual element, process or state, omitted element), a "Misleading Implication" paragraph, a "Breakdown Boundary" sentence.
4. **Primary recommendation** plus one line of rationale tied to mechanism fidelity and small-size legibility.
5. **Fact-check questions** for the writer, each naming the claim and the risk of misstatement.
6. **Status tags** on every material claim: `[VALIDATED-INPUT]` when traced to supplied text, `[ASSUMED]` when inferred, `[UNRESOLVED]` when evidence is missing.
7. **Rubric verdict** per concept: pass, or the specific R-coded defect with severity.

## Verification Before Finishing

Apply `references/editorial-metaphor-rubric.md` and report the grade explicitly:

- No R1 BLOCKER: every concept traces to a causal claim and no direction reversal survives.
- No R2 BLOCKER: each mapping table is complete and names at least one omitted element.
- No R5 BLOCKER: banned tropes absent, at least three distinct physical families present.
- Each concept carries a misreading and a breakdown boundary.
- Exactly one primary recommendation, with the reasoning visible.
- No invented script, render specification, or palette is present in the deliverable.
- Every `[ASSUMED]` and `[UNRESOLVED]` tag has a named owner and a next action.

## STOP and Escalate

Stop instead of improvising when:

1. **No causal claim exists** — only a topic noun or vague theme. Emit the missing-claim request; at most three clearly labelled `[ASSUMED]` exploratory directions, none recommended.
2. **The requested image contradicts the article** — the writer asks for a stance the text denies. Refuse the stance, offer aligned alternatives.
3. **Only a banned or exclusive cliché satisfies the brief** — a trope on the editor's rejected list appears to be the sole option.
4. **The concept requires a stronger claim than the text supports** — the visual would assert an outcome the article hedges.

Emit on any halt: `[ESCALATE] REASON: <blocker> | EVIDENCE: <quoted text or locator> | REQUIRED_DECISION: <owner and the choice to make>`.

## Degraded-Mode Fallback and Re-Anchoring

- **Missing placement data**: assume vertical cover 4:5, tag `[ASSUMED]`, state responsive crop risk in one line.
- **All directions collapse into one family**: discard the weakest two and regenerate from a different physical domain (hydraulics, optics, acoustics, thermal, ecology).
- **Culture-specific object needed**: attach a localization note and one alternative object for non-domestic editions.
- **Tight token budget or small model**: emit one concept at a time in plain lines (`CONCEPT:`, `MAP:`, `MISREAD:`, `BOUNDARY:`) instead of tables; never drop the misreading or the boundary.
- **Session resumed or compacted**: re-read the thesis text and any saved brief on disk before continuing; restate the mechanism sentence and confirm banned tropes before adding concepts.
- **Verifier unavailable**: this skill has no executable check; state that grading is manual against the rubric and tag the result `[UNVERIFIED-LOCAL-RUN]`.
