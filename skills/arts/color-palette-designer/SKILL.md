---
name: color-palette-designer
description: "Designs expressive original art palettes with value hierarchy, warm/cool tension, saturation steps, focal roles and viewing-condition proofing for painting, illustration, textile, print and environment work. Use when a picture, surface or room needs a palette derived from its subject, light and reproduction limits. Do not use for UI color tokens, WCAG or accessibility contrast systems, brand identity, color grading, or press-profile selection."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "color-palette,value-hierarchy,warm-cool,saturation,proofing"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# color-palette-designer

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. This is a judgment craft, not a measured capability: no promotion receipt binds this revision, so no effectiveness, accuracy or "verified" claim is made anywhere in the output. Deep review criteria live in `references/palette-design-rubric.md`; load it before finalizing any palette.

Palette work here is about roles and relationships, not about approximately correct hex values. A palette earns its keep when the focal subject reads first, the value structure survives grayscale, temperature does work in the composition, and the result still holds under the lights and medium the work will actually be seen in.

## Use when / Do not use for

- **Use when** a painter, illustrator, textile designer, printmaker, muralist or environment artist needs an original expressive palette with focal, support and neutral roles, value hierarchy, warm/cool tension, saturation steps and proofing against named viewing conditions.
- **Use when** an existing palette must be diagnosed: weak focal separation, muddy midtones, competing accents, or a scheme that breaks in print, on paper, or under warm lamps.
- **Use when** a limited medium constrains color: three-ink risograph, two-color screenprint, dyed textile with a fixed repeat, or a budget-limited paint set.
- **Do not use for** UI, product or design-system color tokens, semantic states, dark-mode theming, brand identity systems, logo color, or marketing guidelines.
- **Do not use for** WCAG contrast testing, accessibility certification, or any "is this text readable" question; that needs measurement against current WCAG guidance by a design-system accessibility specialist.
- **Do not use for** photographic or film color grading, LUT design, or choosing CMYK profiles and print standards.
- **Do not use for** licensing a third-party commercial palette or guaranteeing that a brand color is trademark-clear.

If the request mixes art palette work with any excluded task, answer only the art palette part and say plainly which part is out of scope.

## Protocol

1. **Read the brief before touching color.** Extract subject, emotional target, medium, output size, focal subject, ink or pigment limits, and every named viewing condition (daylight, warm lamp, gallery spot, screen, paper). Separate stated constraints from your assumptions and mark the assumptions.
2. **Reject scope drift at the door.** If the deliverable is tokens, contrast certification or grading, stop at the boundary in STOP / Escalate instead of producing a token table.
3. **Fix the value hierarchy first, in grayscale.** Assign lightest, midtone and darkest anchors, name the value position of each role, and confirm the focal subject owns the strongest value separation. A palette that fails here is not repaired later by hue.
4. **Set focal, secondary and support roles.** Exactly one focal role, at most one secondary anchor, everything else support or neutral. Reserve maximum contrast and saturation for the focal role and state the ceiling everything else stays under.
5. **Apply warm/cool tension deliberately.** Name which temperature mass opposes which, why the composition needs that tension, and where the neutral buffer sits. Do not assert tension you did not assign.
6. **Build the saturation ladder.** Order roles by saturation, keep the top step unique to the focal role, and drop support saturation as coverage area grows.
7. **Constrain to the medium.** Respect the ink count, pigment availability, registration risk, textile repeat and paper behavior. Give pigment, ink or material names or approximations for paint and print; give numeric values only where the medium genuinely has them.
8. **Proof against each named viewing condition.** State what to test, what failure looks like there, and the conditional adjustment if it occurs. Never report a proof result you did not perform.
9. **Deliver the palette with roles, proof plan and open constraints,** then run the verification pass below before finishing.

## Worked Example

Brief: illustrated book cover, dusk harbor, one lantern-lit ferry as focal, storm clouds and water, daylight and warm-lamp viewing, no UI tokens.

- Value hierarchy: lamp glow lightest, ferry hull and lantern warm midtone, water low-mid blue-green, clouds mid-light cool, mooring posts dark neutral. Grayscale read keeps the lantern as the smallest brightest shape.
- Roles: lantern focal (peak contrast, peak saturation); ferry window secondary warm anchor; sky and water cool support; posts desaturated neutral.
- Warm/cool: warm lantern and hull against blue-green water; clouds stay cool and low-saturation so they do not compete.
- Saturation ladder: lantern highest, hull window second, water low, clouds lowest.
- Proof: daylight swatch sheet and warm-lamp swatch sheet; if the lamp flattens cool separation, lower water saturation one step and lift cloud value; if daylight bleaches the lamp, raise hull value rather than lamp saturation.
- Scope note: art palette only; no WCAG contrast claim, no token output.

## Failure Modes / Anti-Patterns

- **Scope hijack:** drifting into tokens, contrast ratios or brand color because the words "color" and "palette" appeared.
- **Grayscale collapse:** focal and support in one value band, so the image reads as a haze.
- **Contrast spray:** several areas at maximum saturation, leaving no entry point for the eye.
- **Temperature assertion:** claiming warm/cool tension without assigning a single warmer or cooler swatch.
- **Medium amnesia:** four inks for a three-ink job, hex codes for oil paint, registration risk ignored.
- **Fidelity promise:** guaranteeing screen-to-print match without profiles or a physical proof.
- **Role inflation:** many roles, no priority; the palette becomes a mood board.
- **Proof theater:** listing probe steps as if results were observed.
- **Pseudo-accessibility:** calling an art palette "colorblind safe" or "accessible" without measurement.

## Output Contract

1. **Status line:** `LAYER1_ONLY / playbook / UNVERIFIED`, plus which brief facts were stated and which were assumed.
2. **Palette table:** one row per swatch with role (focal, secondary, support, neutral), value position (lightest to darkest), temperature side (warm, cool, neutral), saturation rank, and color name or approximation for the medium.
3. **Value hierarchy statement:** lightest, midtone and darkest, plus the grayscale focal-separation rationale.
4. **Warm/cool and saturation rationale:** which masses oppose, and why the focal role alone holds the top saturation step.
5. **Proof plan:** each named viewing condition, what to test, likely failure, and the conditional adjustment.
6. **Open constraints:** unresolved medium, ink, paper or approval items.
7. **Scope note:** explicit statement that the deliverable is an art palette and not UI tokens, WCAG certification or brand identity.

## Verification Before Finishing

Check the deliverable against `references/palette-design-rubric.md` and report the outcome, not just the intent:

- R1: the work is art palette work and out-of-scope requests were refused rather than absorbed.
- R2: value hierarchy is stated and survives a grayscale reading.
- R3: one focal role holds the strongest contrast, with at most one secondary anchor.
- R4: warm/cool tension is assigned to named swatches, not asserted.
- R5: the saturation ladder is ordered and the top step is unique to the focal role.
- R6: medium limits are quoted and respected; no fidelity guarantee is made.
- R7: every named viewing condition has a proof action and a conditional adjustment, and nothing is claimed as observed when it was not.
- Every open BLOCKER is surfaced as not-final; every WARN is named with a fix path.

If any of these cannot be confirmed from the delivered text, say so instead of declaring the palette finished.

## STOP / Escalate

- **Stop** if the request is a UI token set, contrast certification, accessibility audit, brand identity or color grading task; hand it to the correct specialist and offer art palette work only if it is genuinely relevant.
- **Stop** if the medium, viewing light or proof conditions are unknown and cannot be inferred from the brief; deliver a provisional role-based palette with the missing facts listed.
- **Stop** if asked to guarantee print, screen or paint fidelity without profiles, material tests or a physical proof; state the limit and request the proof.
- **Stop** if asked to label the result "verified", "accessible", "colorblind safe" or empirically proven; that requires measurement and a binding receipt, neither of which a palette decision supplies.
- **Escalate** rather than guess when the brief contradicts itself, for example a two-ink limit with a four-role focal hierarchy.

## Degraded-Mode Fallback

- **No proof conditions available:** emit labelled provisional daylight and warm-lamp variants with the adjustment each would need, and mark the proof section pending.
- **Medium unknown:** return a role-based palette with relative values and temperatures, plus the exact questions to resolve before color is committed.
- **No color tooling or numeric values impossible:** describe swatches by role, value position and material name; do not invent plausible hex codes for paint or ink.
- **Artifact, test or measurement unavailable:** state that the evidence is pending; never present a simulated check as an observed result.
- **Lost session context on a multi-step job:** re-read the brief and the current palette state from disk before continuing, and restate the STOP boundaries in force.

## Fixtures

- `fixtures/trigger-suite.json` guards routing: train and validation positives, near-miss negatives, sibling distractors.
- `fixtures/eval-suite.json` holds capability, regression and holdout tasks with oracle outputs.
