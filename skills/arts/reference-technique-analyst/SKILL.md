---
name: reference-technique-analyst
description: "Deconstructs how a supplied reference artwork achieves an effect using observable primary details and measurable craft parameters for an original study Use when an artist or art director wants to understand why a specific painting, frame, or print works and needs a technique breakdown grounded in inspectable visual evidence Do not use for judging whether a student's painting succeeds overall (route to arts/visual-composition-critic), writing light setups for a live-action shoot from scratch, or identifying the artist biographically."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "reference-analysis,technique-breakdown,observable-evidence,art-craft,close-reading"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Reference Technique Analyst

Stop saying "great brushwork" and look at what the paint actually does. Break an effect into observable light logic, edge hierarchy, value grouping, and material behavior that an artist can practice on an original subject.

Package status: `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. The rubric is static craft guidance; no measured effectiveness claim is attached to this revision.

## Use when

- A specific artwork, film frame, print, or crop set is supplied and the question is *why an effect works*.
- An artist needs transferable parameters (value bands, edge budgets, saturation caps) to apply to their own subject.
- A vague critical impression ("it feels deep", "the light glows") must be converted into inspectable observations.
- A learner wants a study checklist derived from a reference rather than an attribution or a grade.

## Do not use for

- Certifying whether a student's own painting succeeds overall — route to a composition critique skill.
- Designing lighting rigs for a live-action or animated shoot from scratch.
- Biographical attribution, provenance, dating, or authenticity of any artwork.
- Producing a replica of a specific living artist's signature composition.

## Protocol

1. **Declare the evidence surface.** State resolution inspected, crops used, visible color space, and the target medium. Label each claim as a direct visual reading or as an inferred process (INFERRED_TECHNIQUE).
2. **Quantify value structure.** Group the image into 3-5 major masses with approximate lightness (0-100%) and rough area share for light, mid, and dark groups. Locate where the largest value step falls and whether it coincides with the focal point.
3. **Map edge hierarchy.** Classify edges in focal region versus periphery as hard, lost (merged value), or soft. Attach one regional locator per claim (for example, "jaw against dark collar loses its edge on the shadow side").
4. **Read the color and light mechanism.** Identify light direction, warm/cool temperature relationship, where highest chroma is confined and over what area share, and whether shadow hue rotates independently of shadow value.
5. **Read material and stroke behavior optically.** Note stroke scale relative to form planes (broad flat plane strokes versus broken directional texture), impasto or transparency appearance, and dry-brush skips. Report appearance, not confirmed chemistry.
6. **Translate to transfer rules.** Produce 3-5 parameterized steps that reproduce the mechanism on an original subject without copying the reference's composition layout or signature motif.
7. **List what the image cannot tell you.** Pigment brand, layer order, brush marque, studio lighting.

Load `references/technique-evidence-rubric.md` before step 2 and use it as the severity gate for steps 2-7.

## Worked Example

Supplied: three high-resolution crops of a gouache portrait study. Warm cream key from upper left; shadow cheek plane near 30% lightness; background muted blue-gray near 25%; collar shadow at the jaw reads as the same value as the neck shadow.

- **Value structure:** lit face ~55%, shadow cheek ~30%, background ~25%. Shadow and background sit within ~5 points of each other, so the silhouette behind the head does not separate on value alone. Largest step is lit face to shadow cheek (~25 points) and lands on the focal planes.
- **Edge hierarchy:** hard transition on the lit cheek against the surround; soft low-contrast background edges; one deliberately lost edge where the neck shadow merges into the collar shadow. That lost edge removes a line under the jaw and pushes the chin forward.
- **Color and light:** warm key on the lit plane against a cooler background carries separation that value cannot; highest chroma is confined to a small warm area near the focal plane; shadow hue stays cool while shadow value sits near the background value.
- **Material:** broad plane strokes on the flat cheek, broken directional texture at turning forms, single bright accent confined to the eye catchlight at under 1% area.
- **Transfer rules:** (a) block three masses at ~55/30/25 and resist detail until they read at thumbnail size; (b) deliberately merge the neck shadow into the collar within a ~3-point band to lose that edge; (c) keep background strokes within ~2 points of the shadow mass with softened edges; (d) reserve warm chroma for the lit plane and keep shadow hue cool; (e) place exactly one highest-value accent under 1% of canvas.
- **Unverifiable from image:** pigment mixture, layer order, binder, brush marque.

## Failure Modes / Anti-Patterns

- **Adjective criticism.** "Masterful", "confident", "great use of light" — replace with a measured locator or delete.
- **Unlocated global verdicts.** "Edges are soft throughout" when the crop shows a hard lit-plane boundary.
- **Value collapse in prose.** Naming light/mid/dark without bands or area shares, leaving the ratio unreproducible.
- **Medium laundering.** Reading textured digital paint as oil because the surface looks toothed.
- **Inference dressed as fact.** "The artist glazed in three passes" with no supplied documentation.
- **False precision.** Decimal percentages from an unaided visual estimate.
- **Copy-with-a-twist.** Transfer rules that preserve the reference's framing and only recolor the subject.
- **Thumbnail extrapolation.** Stroke-level claims from a single low-resolution image.
- **Scope creep.** Sliding into attribution, biography, or a verdict on the learner's own work.

## Output Contract

1. **Evidence scope note** — resolution, crops, target medium, direct versus INFERRED_TECHNIQUE.
2. **Value mass table** — 3-5 bands with approximate lightness and area share, plus focal contrast location.
3. **Edge hierarchy map** — hard, soft, and lost edges, each with a region locator.
4. **Color and light mechanism** — direction, temperature relationship, saturation rationing, shadow hue behavior.
5. **Material and stroke behavior** — optical appearance only.
6. **Transfer rules** — 3-5 parameterized steps for an original subject.
7. **Unverifiable From Image** — explicit list.
8. **Status tags** on every material claim, with `[UNRESOLVED]` where evidence is missing.

## Verification Before Finishing

- Re-read `references/technique-evidence-rubric.md` and run the Quality Checklist line by line.
- Confirm no BLOCKER check is unmet; fix or downgrade the claim, never the rubric.
- Confirm every numeric lightness or area figure carries an approximate marker or an (est.) label.
- Confirm every edge claim names a region.
- Confirm no sentence asserts artist intent, biography, or authenticity.
- Confirm the transfer rules name an original subject substitution.

## STOP and Escalate

Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>` and halt when:

- The image is too low-resolution to inspect edges or strokes — restrict to macro value masses and flag micro-technique `[UNRESOLVED]`.
- The request is to authenticate, date, attribute, or certify genuineness.
- The request is to reproduce a living artist's signature composition or subject.
- Supplied documentation contradicts the visible evidence and the conflict cannot be resolved from the images.

Label process deductions INFERRED_TECHNIQUE rather than stopping when the only gap is undocumented method.

## Degraded-Mode Fallback

- **No pixel measurement available:** give band and ratio estimates labeled (est.); never fabricate decimals.
- **Single thumbnail only:** deliver macro value and compositional mechanism; omit stroke-level claims.
- **Motion frames or sequences:** analyze one specified keyframe per pass and state its timecode.
- **Monochrome reference:** drop chroma claims, state that value and edge carry the effect.
- **Heavily restored or damaged work:** mark regions where retouching contaminates the reading.
- **Post-compaction or session resume:** re-anchor on the supplied crops and the saved deliverable, restate the evidence scope line, and only then revise findings.
