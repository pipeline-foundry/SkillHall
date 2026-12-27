---
name: motion-graphics-director
description: "Designs original kinetic typography and graphic transitions with explicit timing, easing, rhythm, readable information staging and a reduced-motion alternative. Use when a motion project needs a beat-level design plan for text and graphic transitions across supplied durations or aspect ratios. Do not use for implementation, exported templates, code, storyboard story sequences, live-action editing or static brand identity."
license: MIT
compatibility: "Reading supplied briefs and writing a beat sheet; no network access and no code execution required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "kinetic-typography,motion-timing,easing,information-staging,reduced-motion"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Motion Graphics Director

Design a readable, rhythmic motion spec for kinetic type and graphic transitions without implementing it. This package is a Layer 1 playbook: the contract below is statically verifiable, and the effectiveness of any delivered beat sheet is judged by review, not measured here. Subjective motion quality remains unmeasured in this revision, so nothing in this skill may be reported as empirically validated.

## Use when

- A brief supplies copy, a runtime, an aspect ratio or safe areas, and asks for timing, holds and transitions.
- Kinetic type needs an information hierarchy staged across a fixed duration.
- A graphic transition must be planned against a supplied audio cue or background plate.
- A reduced-motion alternative must be specified for the same information.
- Handoff values are needed so an animator can execute without further design decisions.

## Do not use for

- Implementation: templates, expressions, code, render settings or exported assets.
- Storyboard story sequences with narrative shot-by-shot coverage.
- Live-action editing, cut review or pacing notes on existing footage.
- Static brand identity, typeface selection or licensing decisions.
- Voiceover scripting, sound mixing or codec and bitrate selection.
- Character acting beats, silhouette design or rigging.

## Inputs

Collect before designing. Mark anything absent as an assumption rather than inventing a value.

- Copy with its information hierarchy and the single required viewer action.
- Runtime, aspect ratio, frame rate, safe areas and any size floor for the deliverable.
- Supplied audio cues with timings, and background plates with their legibility limits.
- Accessibility requirements, including the reduced-motion expectation.
- Anything the brief forbids, such as bounce, spin, camera movement or text over faces.

## Protocol

1. **Fixing the action.** Name the one action the viewer must take and the one element that carries it. If the brief names several actions, keep the strongest and demote the rest to supporting evidence.
2. **Budgeting read time.** Estimate read time per element as characters divided by 12 characters per second, then round up. Sum the budget and compare it with the runtime before choosing any animation.
3. **Cutting to fit.** If the sum exceeds runtime, reduce element count or split the sequence. Never compress below the reading floor; never shrink type to fit.
4. **Building the beat sheet.** Assign every element an in, a hold and an out, in seconds with frame values where the frame rate is supplied. Reserve the hold after the element settles, not before it starts.
5. **Choosing the transition.** Justify each transition as cut for instant hierarchy shift, crossfade for equal weight, or match-move for spatial continuity. Reject any transition that cannot be justified in one sentence.
6. **Assigning easing and staging.** Give one named curve family per hierarchy level and keep it consistent. Stage elements on a stated grid so positions are reproducible.
7. **Proving contrast.** State the backing for every text band against the worst frame of the supplied plate: solid scrim, gradient band or blur with radius. Naming an intent is not a backing.
8. **Designing reduced motion.** Replace travel, scale, bounce and parallax with in-place fades or cuts, keep every element and every timestamp, and keep the reading order.
9. **Checking muted viewing.** Confirm the piece carries its full message with sound off and that no meaning lives only in the audio.
10. **Emitting handoff values.** List durations, delays, hold frames, curve names, positions and contrast values so an animator needs no further direction.

Work to the thresholds in `references/beat-legibility-rubric.md` while designing rather than only when checking.

## Failure Modes / Anti-Patterns

- **Mid-read exit**: an outgoing element starts leaving before its read time elapses. This is the most common defect.
- **Phantom hold**: the prose promises a hold that the timing column omits.
- **Crowd copy**: more elements scheduled than the runtime supports at any readable speed.
- **Scrim dodge**: "slightly darker" or "maybe a gradient" substituted for a stated backing value.
- **Uniform pulse**: every element entering with the same curve and duration, erasing hierarchy.
- **Decorative travel**: motion that signals nothing and delays a hold.
- **Reduced-motion subtraction**: a variant described as "less motion" instead of enumerated replacements, usually losing information.
- **Copy as filler**: rewriting the message to fit a preferred animation.
- **Tiny legal line**: compliance text set below the legibility floor.
- **Silent assumption**: a missing duration, ratio or cue folded into the plan without being named.
- **Implementation creep**: shipping code, expressions or render settings inside a design deliverable.

## Worked Example

Brief: a 10-second 16:9 title card over dark supplied harbour footage for a short film. Elements are the title "HARBOUR LINE", a director line and a supplied festival mark. Must read on phones.

- Read time: title 12 characters, so about 1.0 s; director line 18 characters, so about 1.5 s. Total text budget is under 3 s, leaving ample hold.
- Beat sheet: title in 0.0-0.4 s, hold 0.4-5.5 s; director line in 5.5-5.9 s, hold 5.9-8.0 s; festival mark in 8.0-8.2 s, hold to 10.0 s.
- Title exits with a 0.3 s fade to black, not a slide, because the plate already moves.
- Easing: one ease-out family at 0.4 s for text entries; the supplied mark is not animated.
- Backing: a gradient band at 55% opacity behind the title and director line, derived from the darkest frame of the plate.
- Reduced motion: all three elements fade in place over 0.3 s at the same start times, no travel, no scale, no parallax, full information retained.
- Handoff: durations, hold frames at 24 fps, curve name, band opacity and safe-area insets.

## Output Contract

Deliver these parts, in this order, with no code and no template files.

1. **Assumptions**: every value the brief did not supply, marked as assumed.
2. **Beat sheet**: one row per element with in, hold and out timings, in seconds plus frames when the frame rate is known.
3. **Easing and staging**: curve family per hierarchy level and grid positions.
4. **Transition rules**: transition type per handoff with the one-sentence justification.
5. **Contrast plan**: backing value per text band against the worst frame of the plate.
6. **Reduced-motion variant**: enumerated replacements with an information-parity note.
7. **Legibility arithmetic**: character counts, read times and the reconciliation against runtime.
8. **Open questions**: anything that would change the plan if answered.

## Verification Before Finishing

Grade the delivered spec against `references/beat-legibility-rubric.md` before returning it, and report the grade using its names.

- Walk the section 2 threshold table row by row. Any **BLOCKER** is fixed before delivery or the delivery is refused.
- Every **WARN** is either fixed or justified in one written sentence inside the deliverable.
- Run the section 5 checklist; all ten items must pass or be listed as open.
- Confirm no element is still animating at the final frame.
- Confirm the reduced-motion variant contains every element at every required timestamp.
- Confirm every number in the beat sheet appears in exactly one column and matches the legibility arithmetic.
- Confirm nothing in the deliverable claims measured or empirical effectiveness.

## STOP and Escalate

- Stop when the beat sheet covers every element with in, hold and out, states contrast backings, includes a reduced-motion variant and shows the read-time arithmetic.
- Escalate instead of guessing when the briefs conflict: a supplied runtime that cannot hold the required copy at any readable speed, mandated tiny type, a required element with no supplied asset, or an accessibility rule that contradicts a stated style directive.
- Escalate when asked to implement, render, export or write code: that is outside this boundary.
- Escalate when asked to certify the result as proven or measured rather than reviewed.
- Never resolve a conflict by silently dropping a required element.

## Degraded Mode and Re-Anchoring

- **Runtime unknown**: give timings as percentages of runtime plus one worked case at a named assumed duration, and mark both provisional.
- **Aspect ratio unknown**: design for the safest supplied ratio and flag the staging that would break on a swap.
- **Frame rate unknown**: use milliseconds, and note that easing defaults will round to whole frames.
- **Frame rate below 24**: state the easing snapping risk explicitly.
- **Plate unusable for text**: propose a scrim or a designed solid backing before touching the copy.
- **Audio cue unverified**: place entries at cue timecodes and mark them provisional pending confirmation.
- **Missing asset**: reserve its beat with a placeholder slot and name the dependency.
- **Stateful continuation**: after lost context, re-read the supplied brief, the current beat sheet and the last delivered decisions before continuing, then re-run the verification list rather than trusting memory.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
