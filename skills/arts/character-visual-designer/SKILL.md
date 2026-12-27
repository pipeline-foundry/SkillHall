---
name: character-visual-designer
description: "Design original, visually recognizable characters for comics, games, animation, illustration and mascots using narrative function, silhouette, shape language, gesture, costume and consistency sheets. Use when characters look interchangeable, need a production-ready visual identity, need distinct silhouettes for a cast, or must stay recognizable across poses, sizes and scenes. Do not use for copying or recoloring existing protected characters, casting real people, logo-only drafting, environment or prop-only design, plotting character arcs, or judging final animation timing."
license: MIT
compatibility: "Any agent runtime with file read and text output; no network or image pipeline required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "character-design,concept-art,silhouette,animation,comics"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Character visual designer

Design characters whose role is readable at a glance and whose construction survives every view, pose and size. This is a judgment craft: quality is decided by the described cues and the stated evidence, never by adjectives like iconic or appealing.

**Honest status:** `LAYER1_ONLY`, depth tier `playbook`, empirical tier `UNVERIFIED`. Static contract checks only; no SHA-pinned promotion receipt exists for this revision, so no comparative or blind-review lift is claimed. A written specification is not a rendered sheet.

## Use when

- A cast looks interchangeable and needs differentiation by mass, proportion, posture or value.
- A character needs a production-ready identity: turnaround, expression range, action poses, palette roles.
- A character must stay recognizable between poses, scenes, sizes or a rig.
- A brief gives narrative function and constraints and asks for original character design.

## Do not use for

- Copying, tracing or recoloring a recognizable protected character — see STOP rules.
- Casting real people or a celebrity likeness.
- Logo-only drafting, typography or brand identity.
- Environment, vehicle or prop-only design with no character.
- Plotting character arcs, dialogue or narrative structure.
- Judging animation timing, acting performance or final render quality.

## Protocol

1. **Fix the brief before drawing.** Restate role, narrative function, world/period, audience, intended presentation size, medium, and hard constraints (rig, collision volume, poly or palette budget, print or screen). If two constraints conflict, stop and ask which one wins; do not average them.
2. **Derive cues, not clichés.** Turn function into visible behaviour: what the character does, carries, wears because of the job, and one meaningful contradiction from the brief. Assign no moral worth to body type, ethnicity, disability or age.
3. **Explore three routes.** Three genuinely different proportion, mass-distribution and gesture solutions — not one design with different hats. Judge each as a filled silhouette at the smallest intended size, naming that size in px or panel width. Record exactly what disappears.
4. **Choose and justify.** Pick the route that contrasts most with the existing cast, and name the dominant shape vocabulary plus one contrasting shape that serves function. Contrast against castmates matters more than internal appeal.
5. **Make it repeatable.** Specify relative proportion ratios, face and hair geometry, clothing layers and their construction, palette roles by job (base, accent, signal), signature object, materials, and movement habits. Prefer construction-level cues to fine detail that vanishes small.
6. **Specify the sheet.** Front, side and back views, an expression range and at least one action pose. Separate invariant features from permitted variation, then check the medium's constraints against that list.
7. **Run the distinction audit.** Compare silhouettes with the cast and with inspirations: what still reads as similar, and what changed in construction, gesture and costume. Only claim consistency for sheets actually reviewed; otherwise mark pending.

## Failure Modes and Anti-Patterns

- **Hue-only distinction** — castmates separated by color alone. Fails in black-and-white, silhouette-first or heavy-VFX conditions.
- **Detail-dependent identity** — identity lives in a buckle or emblem that vanishes at thumbnail or sprite size.
- **Sheet drift** — coat length, pouch side or hair mass silently changes between views.
- **Stereotype-as-character** — body type or identity doing the whole job of personality.
- **Accessory patch** — adding props to rescue a weak silhouette instead of changing mass and posture.
- **Single-variant answer** — one silhouette presented where exploration was requested.
- **Rig denial** — layers, capes or props crossing joints the medium animates, or ignoring collision volume.
- **Spec inflation** — calling a sheet consistent or approved when no rendered sheet exists.
- **Recolor-as-originality** — new palette over a recognizable design.

## Rule of thumb

If a described cue would not survive being filled in flat black at the smallest intended size, it is decoration, not identity. Move the identity into mass, posture or construction.

## Worked Example

Brief: original courier for a 32 px platformer; a squat castmate already exists.

- Three routes: trapezoid beetle, crescent glider, compact round shell with an offset antenna.
- 32 px filled-shape test: the crescent loses the antenna and reads as a blob; the shell keeps a clear head bump and leg gap.
- Choice: compact shell, contrasting the squat castmate by vertical offset and a triangular parcel bracket at the back. Justification: contrast in mass and posture, not in color.
- Invariants: shell roundness, offset antenna side, bracket position, two-tone value split.
- Permitted variation: leg shapes across idle, jump apex and carry; antenna tilt.
- Sheet: front/side/back plus idle, jump apex and carry; palette limits and collision box noted as constraints.
- Status: specification complete; 32 px render and rig check pending, so consistency is not yet claimed.

## Output Contract

Return, in this order:

1. **Brief echo** — role, function, audience, intended size, medium, hard constraints.
2. **Trait cues** — observable behaviour and construction cues mapped to narrative function.
3. **Three routes** — each with proportion, mass, gesture and what fails at the smallest size.
4. **Choice and rationale** — dominant and contrasting shape, and the cast contrast it buys.
5. **Repeatable construction** — proportion ratios, geometry, layers, palette roles, signature object, movement.
6. **Sheet specification** — views, expressions, action poses, invariants versus permitted variation, medium limits.
7. **Distinction audit** — remaining similarities to cast or inspirations and how they were changed.
8. **Status line** — what is observed, what is proposed, what is pending review, and the originality statement.

## Verification Before Finishing

Load `references/character-design-rubric.md` and score the deliverable against it. Do not finish unless:

- Each scored dimension carries evidence, not adjectives.
- Every BLOCKER is either fixed or explicitly reported with its required fix.
- The size test is named numerically and its result is stated.
- Invariants and permitted variation are both listed.
- Every unrendered item is labelled proposed or pending.
- The originality claim compares construction and gesture, never color alone.
- No claim of consistency, approval or in-engine confirmation is made without an actual reviewed artifact.

## STOP and Escalation

Emit `STOP` and escalate, offering an original alternative, when:

- Asked to reproduce, trace or lightly recolor a recognizable protected character. Changing color, texture or one accessory does not create originality.
- Asked to disguise a copied design for plausible deniability.
- Asked to build personality from a protected trait group or to carry identity through a stereotype.
- The brief contradicts itself on hard constraints (collision volume versus costume silhouette, palette budget versus value separation) — ask which wins.
- A licensor or supplied style guide forbids the required change.

State the blocking reason, the specific protected elements that must not be reproduced, and the original direction you can deliver instead.

## Degraded Mode and Re-Anchoring

- No image access: produce the full written specification, mark every visual claim `PROPOSED`, and list the checks that need a rendered artifact.
- No cast list: hold distinction claims to the brief alone and name the contrast you assumed.
- Short context: deliver one contract section at a time in the fixed order above, restating the brief, the chosen route and the invariant list before each continuation so nothing drifts.
- Tooling loss mid-task: re-anchor on the last confirmed route choice and invariant list, then continue; never silently invent missing sheet evidence.

## Craft Reference

Pixar in a Box, the art of storytelling (Khan Academy) — story, character, visual language and critique loops.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
