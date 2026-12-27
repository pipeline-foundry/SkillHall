---
name: lighting-composition-director
description: "Design light direction, light quality, value grouping, depth, practical fixtures and visual intent for a photograph, film still, stage-like set or illustration. Use when the visual problem is how light shapes focus, mood and separation. Do not use for electrical, rigging, fire-safety or certification decisions, photo shoot logistics, palette creation or whole-world visual development."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "lighting-design,value-structure,depth,practical-fixtures,visual-intent"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Lighting Composition Director

Produce a lighting and value plan that a photographer, cinematographer, set designer or illustrator can execute: where the light comes from, how hard it is, which zone the eye enters, how the planes separate, and what the practicals are doing narratively. Electrical and safety judgment stays outside this skill.

Layer 1 playbook status: this package passes static contract lint and ships a domain rubric, but empirical effectiveness across models and harnesses is unmeasured.

## Use when

- A brief states subject, scene or mood and the open question is light direction, light quality, value structure or depth.
- Practical fixtures (windows, lamps, lanterns, sconces, screens) must be placed as narrative elements inside the frame.
- A value plan must make the subject separate from a busy or competing background.
- A set, shoot or illustration needs one written lighting intent that others can execute.

## Do not use for

- Wiring, load, breaker, clearance, fire-safety or rigging decisions, or any request to confirm a rig is safe.
- Shot lists, call sheets, scheduling or crew logistics.
- Colour palette construction, brand identity or whole-world visual development.
- Film grading recipes, LUT selection or post colour matching.
- Generic composition rules offered without a lighting problem.

## Inputs

- Scene or image brief, subject priority, camera or audience viewpoint, intended mood.
- Existing sources and practicals, plus placement or visibility constraints.
- Target depth and contrast, proofing conditions, and explicitly marked unknowns.
- A separate list of electrical, rigging and safety questions for licensed review.

## Capability Contract

- `read_target` to inspect the brief, source artifacts and binding constraints.
- check: run only the checks that actually exist for the task at hand, record the real outcome, and mark anything else as pending rather than assumed.
- `verify_state` to keep provenance, separate observations from assumptions, and confirm the output against its constraints.
- `emit_report` to deliver the plan with evidence, open questions and the next action.

## Protocol

1. Restate the brief: subject priority, viewpoint, mood, existing sources, and every binding constraint. Mark anything unknown as unknown, not as decided.
2. Choose the key: state direction relative to the camera and subject (for example "45 degrees camera-left, slightly above eye line") and quality (hard or soft, source size, falloff). One sentence each.
3. Set fill intent: name bounce, negative fill or ambient lift, each with a purpose and a relative amount against the key (for example "negative fill camera-right, roughly one stop of shadow lift removed").
4. Define separation: state how the subject leaves the background through value, edge or falloff, and reject colour-only separation.
5. Group values into focal, support and dark zones; place peak contrast at the focal zone and say where the darkest area sits relative to the subject.
6. Plan depth with one cue per plane: foreground element, midground anchor, background recession. Every cue must exist in the given geometry.
7. Place practicals as narrative elements: position, visibility, spill role, and dimming behavior described as visual intent only.
8. Route every electrical, rigging, fire or certification item out of the plan to licensed review, and say so in the output.
9. Record how the plan is checked: thumbnail or value sketch, test frame, exposure offset to compare. If no check can run, write "verification pending".
10. Close with open questions, each with the decision owner and what changes once it is answered.

## Failure Modes and Anti-Patterns

- **Second sun.** Multiple hard sources at key strength; highlights double and modelling collapses.
- **Flat wash.** Front soft light plus bounce plus ambient with no negative fill; everything reads as one midtone.
- **Practical wallpaper.** Fixtures scattered for texture with no role in direction, value or story.
- **Depth by effect only.** Haze or vignette substituted for spatial cues the set cannot support.
- **Silent beam.** "Focused" or "soft" with no intent for edge, falloff or spill.
- **Scope creep.** Dimming, driver or cabling guidance drifting into a visual brief.
- **Unmotivated rim.** A rim that separates the subject but implies a fixture the set cannot hold.
- **Value lottery.** "Bright subject, dark background" with no ordering across the frame.
- **Proof theatre.** Claiming a test image confirmed the plan with no observation recorded.
- **Mood by adjective.** "Cinematic" or "moody" standing in for direction and quality.

## Worked Example

Brief: night-market portrait, three lantern stalls as warm practicals, wet pavement, subject walking toward camera, one off-camera source allowed, no electrical advice.

- Key: one large soft source 45 degrees camera-left, slightly above eye line; it models the face and does not compete with the lanterns.
- Fill: ambient from the stalls at roughly two stops below the key; negative fill camera-right keeps the cheek shadow from going grey.
- Separation: subject held a light midtone against stalls in warm mids and a far alley in cool lows; background one to two stops under the face.
- Values: face and near hand focal; lantern shades and pavement streaks support; far alley dark.
- Depth: nearest puddle reflection in the foreground, lantern stall as midground anchor, darker receding corridor behind.
- Practicals: lanterns visible, warm, narrative; dimming behavior described as intent only.
- Routed out: fixture wiring, driver and load questions go to a licensed electrician.
- Check: two test frames one stop apart; adjust key distance if cheen shadows lose detail.

## Output Contract

1. **Lighting brief** - key direction and quality, fill/bounce intent with amounts, subject-background separation.
2. **Value group map** - focal, support and dark zones, peak-contrast location, darkest-area position.
3. **Depth plan** - one cue per plane, each tied to real geometry.
4. **Practical fixture list** - placement, visibility, spill role, dimming behavior as intent.
5. **Routed-out items** - electrical, rigging, fire and certification questions named as external review.
6. **Verification note** - what was checked, what it showed, or "verification pending".
7. **Open questions** - each with owner and the change it triggers.

## Verification Before Finishing

Grade the plan against `references/lighting-value-rubric.md` before delivering, and fix rather than ship anything the rubric marks BLOCKER or WARN. Confirm at minimum: key direction and quality both stated; fill has a purpose and a relative amount; separation names value, edge or falloff, not colour alone; focal zone named with peak contrast; darkest area placed; one depth cue per plane; practicals carry placement and dimming intent; no electrical, rigging or safety specification anywhere; verification stated or marked pending; open questions listed with owners. If any item cannot be satisfied, say which and why instead of leaving a silent gap.

## STOP and Escalate

- Stop and refuse wiring, breaker, load, clearance, fire-safety or rigging content, and any request to certify a rig as safe. Route it to a licensed electrician or the local authority and keep the answer to visual intent.
- Stop if subject priority or viewpoint is missing: return two provisional blockouts with the decisions the author must make.
- Stop if the request is actually palette, logistics or visual development work, and name the adjacent skill instead of stretching this one.
- Never claim a live test, measurement or empirical result that was not run.

## Degraded-Mode Fallback

- Unknown geometry: deliver a soft-frontal blockout and a directional-side blockout with value and depth notes, and state which decisions separate them.
- Practicals cannot be placed as described: propose a hidden off-camera source as a visual option and flag the electrical review.
- No test image, sketch or measurement available: write "verification pending", keep the plan provisional, and list what a proof frame would resolve.
- After lost session context, re-read the supplied brief and the recorded decisions before continuing; never reconstruct decisions from memory.
- If only part of the brief survives, deliver the partial plan explicitly labelled partial, plus the missing inputs needed to finish.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
