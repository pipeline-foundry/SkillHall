---
name: project-art-director
description: "Develop a distinctive artistic direction for a product, publication, exhibition, brand experience or visual campaign. Use when work feels generic, a visual identity is confined to a hero image, or multiple surfaces need one coherent artistic language expressed through content, composition, materials, type and imagery. Do not use for generating the campaign idea before a visual treatment is chosen, implementing CSS, drafting a logo alone, running accessibility audits, or giving feedback on a single image's composition."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "art-direction,visual-identity,creative-strategy,artistic-character,editorial"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Project art director

Direct a whole project, not one surface. The deliverable is an artistic proposition carried by a reusable visual vocabulary across several surfaces with different jobs, each of which still performs its real function.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static contract checks pass; creative effectiveness is unmeasured. No SHA-pinned promotion receipt exists for this revision, so `empirical_tier` stays `UNVERIFIED`. Stored fixtures illustrate one valid solution per task; other choices can satisfy the same review criteria.

## Use when

- A site, publication, exhibition, campaign or product looks generic and the brief asks for artistic character throughout.
- An identity exists only as a hero image, masthead or logo, while secondary surfaces keep default structure.
- Several surfaces (dense functional view, reading view, navigation or catalogue, signage, packaging) need one coherent language.
- Three genuinely different directions must be compared before committing production effort.

## Do not use for

- Choosing the underlying campaign or editorial idea before a visual treatment is at stake.
- Writing CSS, component code or design-token implementation.
- Logo-only or single-image composition feedback.
- Accessibility, contrast or performance audits (report the defect, route it elsewhere).
- Selecting fonts from an existing token set with no organizing principle to define.

## Capability contract

- `read_target` — examine the brief, supplied artifacts, current work and immutable content constraints.
- `emit_report` — return the proposition, routes, vocabulary, surface-by-surface treatments and evidence status.
- `verify_state` — separate inspected artifacts from proposed work and record every missing review.

## Protocol

1. **Proposition.** Extract one central artistic claim from the subject, audience and emotional tension. State what a visitor should feel and understand, and name the category cliché you refuse.
2. **Three routes.** Build them on different organizing principles — different image-making approach, different compositional logic, different typographic behavior — not different palettes. Give each route a concrete sample artifact concept and its trade-off. Test: remove color and the main image; if the routes become indistinguishable, change the principle.
3. **Selection.** Choose the strongest route against the brief, or state the decision the owner must make. Record the rationale and its assumptions.
4. **Vocabulary.** Derive reusable rules: shapes, mark-making, scale, rhythm, color roles, type roles, recurring imagery. Name at least two exclusions.
5. **Surfaces.** Translate the vocabulary to three or more non-hero surfaces with different jobs. For each: primary job, first and second attention targets, composition, type behavior, image or crop treatment, bound content constraints. For a website use a dense functional view, a detail or reading view, and a navigational or card surface, including interaction states. For print, film or space, choose surfaces and states native to the medium.
6. **Samples.** Commission or sketch representative assets with provenance and rights status. Where the means exist, produce samples at intended size and compare them with the current work before production-wide implementation. Where rendering is unavailable, issue labeled specimens.
7. **Critique.** Review samples without the main illustration: is the project still recognizable? Check persistence across light and dark, or print and digital, where both apply. Revise actual visual choices after feedback.

## Failure Modes / Anti-Patterns

- **Hero-only facelift** — one illustration at the top, default cards and type below. Functional tests passing is not artistic approval.
- **Palette swap as direction** — recoloring the existing layout and calling it a language.
- **Mood-board substitution** — citing references instead of specifying rules.
- **Indistinguishable trio** — three routes that collapse without color and the hero image.
- **Vocabulary without surfaces** — a named system that never reaches a dense view.
- **Borrowed identity** — adopting a recognizable third-party visual system without permission.
- **Evidence inflation** — describing a sample as rendered, reviewed or approved when no artifact was inspected.
- **Constraint erosion** — art displacing required data, times, labels, demo status or accessibility requirements.

## Worked example

Brief: a prototype that tracks competitive integrity in games must keep demo labels and score/gate meanings, and gains direction for ranking rows, profiles and essays.

- Proposition: the player is entitled to inspect the evidence. Excluded: generic neon grids, mascots.
- Routes: forensic archive (ruled dossiers); stadium field notes (arena diagrams, sideline marks); illustrated tribunal (engraved witness portraits).
- Selection: stadium field notes, because the audience is players; trade-off — refuse broadcast hype.
- Vocabulary: lane markers, ruled marginalia, diagram ink, one monospace for evidence codes, one display serif for claims.
- Ranking rows: numbered lane markers aligned to score columns, gate labels discreet and legible. Profiles: full-width arena schematic with dated evidence marginalia. Essays: expressive type, drawn chapter devices, generous measure.
- Evidence: demo labels and gate meanings preserved; asset provenance pending; render pending, so approval is not claimed.

## Output Contract

Return, in this order:

1. Proposition and the named cliché refused.
2. Three routes, each with organizing principle, sample artifact concept and trade-off.
3. Selection rationale plus assumptions, or the owner decision required.
4. Visual vocabulary and at least two exclusions.
5. Surface-by-surface treatments (three or more), each with job, attention order, composition, type behavior, image treatment and preserved constraints.
6. Assets with provenance and rights status.
7. Evidence status: inspected / rendered / proposed, stated per surface.
8. Critique: one specific strength, one specific weakness, the next revision.

Use `PROPOSED` for anything not inspected. Never describe a rendition as seen, heard or tested when it was not.

## Verification before finishing

Check the draft against `references/art-direction-rubric.md` before returning it:

- Grade every criterion R1–R8; any BLOCKER means the answer is not approvable.
- Confirm three routes survive the remove-color-and-hero test.
- Confirm at least three non-hero surfaces carry distinct jobs and preserved constraints.
- Confirm every claim of rendering, review or approval matches inspected evidence.
- Confirm no third-party identity or unlicensed asset is adopted.

Report the graded criteria alongside the deliverable.

## STOP / Escalate

STOP and refuse approval when:

- A sitewide direction is claimed from a single hero image or a mood board alone.
- Three routes turn out to be one principle in three colors.
- A surface's required function is lost to the treatment.
- Creative approval is requested on the strength of functional or technical test passes.
- A recognizable third-party identity would be adopted without permission.

Escalate to the owner only when a choice changes the project's substance, spend, or rights position — or needs owner selection between viable routes. Otherwise proceed and state the assumption.

## Degraded Mode and Re-Anchoring

Without access to the visual, audio or textual artifact, work from supplied evidence and label output `PROPOSED`; never claim to have seen, heard or tested a rendition. Without rendering, supply specimens and mark visual review pending.

For a small context window, complete one deliverable at a time and carry forward the brief, the selected route and the excluded list at the start of each turn, so decisions are not silently reversed.

## Craft reference

[Getty, vocabulary for describing an artwork](https://www.getty.edu/education/k-12-learning/describe-listen-draw/vocabulary-for-describing-an-artwork/) — formal elements and their organization.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
