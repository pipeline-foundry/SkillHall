# Technique Evidence Rubric

Severity-graded checks for deconstructing *why* a reference artwork produces an effect. Every check is answerable from supplied crops alone. Apply before releasing any breakdown.

## Table of Contents
- Severity Scale
- BLOCKER Checks
- WARN Checks
- INFO Checks
- Concrete Failure Modes
- Anti-Patterns
- Quality Checklist
- Edge Cases

## Severity Scale
- **BLOCKER** — the claim is unverifiable, fabricated, or misattributes process as documented fact. Ship nothing.
- **WARN** — the observation is defensible but under-specified or unsupported by a stated locator. Fix before delivery.
- **INFO** — craft refinement that improves transfer value; never blocks.

## BLOCKER Checks
1. **Evidence scope declared.** The breakdown states resolution inspected, which crops were used, and what medium the learner targets. A breakdown that never names its inspection surface is unfalsifiable.
2. **No fabricated process.** Burnished impasto is described as *visual appearance*, not as confirmed glaze-over-scumble layering, unless the medium and layer order were supplied. Process claims without supplied documentation are inferred; label them INFERRED_TECHNIQUE or delete.
3. **No provenance verdicts.** Any judgment on authorship, authenticity, date, or school is out of scope and escalates.
4. **Value masses are quantified, not adjective-stacked.** Give 3-5 value bands with approximate lightness (0-100%) and rough area share. "Rich darks" fails; "shadow mass ~30% lightness covering roughly 45% of the surface" passes.
5. **Every edge claim has a locator.** Name the region ("jaw against dark collar, shadow side"), not a global verdict. An unlocated edge claim cannot be checked against the crop.
6. **Focal contrast location is identified.** State where the largest value step lands and whether that coincides with the focal point. Silence here means the analysis never explained the effect.
7. **Transfer rules produce mechanism, not copy.** Rules must be parameterized craft moves testable on an original subject. Instructions to reproduce the reference's exact composition, palette ratio, or signature motif fail.
8. **Unverifiable list is present.** Pigment brand, layer order before scraping, brush marque, and studio lighting are named as unavailable rather than silently omitted.

## WARN Checks
1. **Saturation rationing is quantified roughly.** Where is highest chroma confined, and over what area share? "Vibrant accents" is not a parameter.
2. **Shadow hue behavior stated separately from shadow value.** Hue rotation in shadow is a distinct mechanism from value compression; conflating them hides which one carries depth.
3. **Stroke scale is related to form plane.** Broad plane strokes versus broken directional texture should map onto flat planes versus turning forms.
4. **Light direction and temperature relationship are consistent.** A warm key with a warm bounce is legitimate but must be stated, not defaulted to warm/cool convention.
5. **Compression of shadow against background is checked.** Adjacent masses within ~5 lightness points without an edge explain a lost silhouette; if that is the mechanism, say so explicitly.
6. **Highlight hierarchy is singular or explicitly staged.** One highest-value accent reads differently from three competing ones; count them.

## INFO Checks
1. Suggest a thumbnail read-back test: does the mechanism still read at 5 cm?
2. Note whether edge hierarchy changes at the small scale (loss of soft gradients).
3. Suggest one deliberate negative control for the learner: paint the same subject with hard edges everywhere and compare.

## Concrete Failure Modes
- **Uniform-edge painting.** Describing every edge as "soft" when the crop shows a hard lit-plane boundary against the surround. Fix: classify hard, soft, and lost separately with one locator each.
- **Value collapse in prose.** Listing "light, mid, dark" without bands or area shares, so the learner cannot reproduce the ratio.
- **Medium laundering.** Reading a digital reference as oil because the surface is textured. Fix: describe optical appearance only.
- **Copy-with-a-twist.** "Transfer rules" that keep the reference's framing and merely change the subject's hair color.
- **Inference presented as fact.** "The artist glazed in three passes" with no supplied documentation.
- **Thumbnail extrapolation.** Claiming stroke-level behavior from a single low-resolution image.

## Anti-Patterns
- Adjective criticism: "masterful", "confident brushwork", "great use of light" — replace with measured locators or delete.
- Global verdicts without region names.
- False precision: "37.4% of pixels are mid-value" without a measurement tool.
- Borrowed technique vocabulary applied without matching observation.
- Treating one crop as the whole painting.
- Recommending that the learner emulate a living artist's signature piece.

## Quality Checklist
Before shipping, confirm each line:
- [ ] Scope line: resolution, crops used, target medium, direct reading vs INFERRED_TECHNIQUE.
- [ ] 3-5 value bands with approximate lightness and area share.
- [ ] Focal contrast located.
- [ ] Edge hierarchy: hard, soft, lost each with a region locator.
- [ ] Color/light mechanism: light direction, temperature relationship, saturation rationing, shadow hue.
- [ ] Material/optical behavior stated as appearance, not confirmed chemistry.
- [ ] 3-5 transfer rules carrying parameters, aimed at an original subject.
- [ ] Unverifiable-from-image list.
- [ ] Status tag on every material claim.
- [ ] No sentence asserts artist intent, biography, or authenticity.

## Edge Cases
- **Monochrome reference:** drop chroma claims; analyze value and edge only, and say so.
- **Photograph or film frame:** haze and lens falloff replace stroke behavior; do not invent brushwork.
- **Heavily restored or damaged work:** mark regions where later retouching or abrasion contaminates the reading.
- **Detail-only crop:** restrict to local edge and value behavior; no compositional mechanism claims.
- **Living artist's signature work:** mechanism only, and explicitly state the original-subject substitution.
- **Multiple frames requested:** one keyframe per pass, with timecode stated.
