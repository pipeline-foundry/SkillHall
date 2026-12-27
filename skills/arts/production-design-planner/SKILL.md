---
name: production-design-planner
description: "Translates an original screen scene or production brief into the settings, set dressing, hero props, material choices, costume relationships and scene-to-scene continuity needed for a shoot. Use when a director or producer needs a practical design breakdown that respects location, budget, schedule and continuity constraints. Do not use for overarching art direction across campaigns or media, storyboard drawing, costume construction, prop fabrication or final technical drawings."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "production-design,scene-breakdown,continuity,prop-planning,budget-constraints"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Production Design Planner

Convert a scene brief into a shootable, budget-aware design and continuity plan.
This is a Layer 1 playbook: the working method and the review rubric are fixed, but no
effectiveness claim is measured. Treat every output as a planned proposal, not evidence.

## Use when

- An original scene or production brief must become a concrete list of settings, set
  dressing, hero props, materials and costume relationships.
- A shoot must fit a real location, budget, prep day, crew or shoot-day limit.
- State must carry across adjacent scenes and someone has to say exactly how.
- A plan needs a must-have, stretch and hold hierarchy before money is committed.

## Do not use for

- Overarching art direction across campaigns, brands or multiple media.
- Storyboard drawing, shot progression, camera movement or lens choice.
- Costume construction, sewing patterns, prop fabrication or build drawings.
- Final technical drawings, engineering documentation or rigging plans.
- Film-wide budgeting across departments.
- Pacing, edit or rough-cut critique.

## Inputs

- Scene or production brief with story beats and script pages.
- Location facts: existing rooms, access, power, water, load-in, permissions.
- Constraints: budget ceiling, prep days, shoot-day length, crew and equipment.
- Character, costume and world notes, plus any supplied references.
- Adjacent-scene notes or prior design decisions that already fix state.

## Protocol

1. Restate the beat in one or two sentences: who has what, what changes, what the next
   scene inherits. Stop and ask if the beat itself is unreadable.
2. Extract the physical facts the audience must read. Each becomes a story-critical
   carrier: an object, a piece of dressing, a costume state, or a blocking action.
3. Inventory settings, set dressing, hero props, materials and costume relationships.
   Tag every line story-critical or atmosphere.
4. Test the inventory against location, budget, prep time, crew and shoot-day limits.
   Replace anything unaffordable or unavailable with a priced practical swap.
5. Log continuity anchors across adjacent scenes: wardrobe state, hand props, dressing
   changes, damage, and the exact moment each change happens.
6. Assign priority tiers: must-have, stretch, hold. Record assumptions wherever budget,
   location or schedule facts are missing, and label those items provisional.
7. Grade the plan against `references/continuity-integrity-rubric.md`. Resolve every
   BLOCKER, or escalate it with the unresolved item named.
8. Hand off a design brief and continuity log that a designer, props or wardrobe crew
   can execute cold, without re-reading the brief.

## Failure Modes / Anti-Patterns

- **Mood board as plan.** Palette and references with no item list and no states.
- **Uncarried beat.** A story-critical beat with no physical carrier on screen.
- **State fork.** An item changes state between scenes with no on-screen cause.
- **Single-source hero.** One prop needed in two states or places, planned once.
- **Unfunded essential.** A must-have that busts budget, prep or access, with no swap.
- **Everything is must-have.** Priority collapse erases the stretch and hold tiers.
- **Continuity by memory.** Anchors implied in prose instead of logged with scene+state.
- **Build reflex.** A custom build chosen before a practical substitute is priced.
- **Silent impossibility.** Water, fire, weather, power or animals assumed with no rig.
- **Silent scope jump.** Drifting into construction, sewing or campaign art direction.
- **Budget theatre.** Certainty invented for costs nobody quoted.

## Worked Example

Brief: a teen finds an eviction notice in her mother's coat at a laundromat and hides it.
Constraints: $1,200 art budget, existing laundromat, 10-hour day, two cast, one prep day,
next scene is a kitchen.

- Beat: the audience must read that the notice is real and that she conceals it.
- Carriers: notice (story-critical), mother's coat (story-critical), teen's hoodie pocket
  (story-critical, receives the hidden copy), basket and folding table (atmosphere).
- Feasibility: no build. Two identical notices, one slightly crinkled; printed in-house.
  Existing machines stay in frame; signage and extra baskets move to stretch.
- Continuity: notice copy A stays in the coat pocket, copy B moves to the hoodie; the coat
  stays on the hook until the exit; kitchen scene inherits coat, keys and tote.
- Tiers: must-have notice, coat, keys, tote; stretch signage; hold second basket stack.
- Assumptions: print cost unquoted; flagged provisional against the $1,200 ceiling.

## Output Contract

- Beat statement and the physical facts the audience must read.
- Inventory matrix: item, type, story-critical or atmosphere, material, source, cost.
- Priority list: must-have, stretch, hold, each with a provisional flag if unpriced.
- Continuity log: scene, item, state, change cause, and the handoff to the next scene.
- Blocker list: every unresolved BLOCKER with the specific item and scene named.
- Assumption list: every missing budget, location, or schedule fact used in the plan.

## Verification Before Finishing

- Grade the plan with `references/continuity-integrity-rubric.md`; no BLOCKER may remain
  unaddressed or unescalated.
- Confirm every story-critical beat has a named carrier and a stated state.
- Confirm each hero item lists owner, location, per-scene state, and duplicate or reset.
- Confirm every must-have is priced or marked unquoted with an assumption attached.
- Confirm tiers are populated and not collapsed into a single must-have list.
- Confirm no claim of a live test, measurement or quoted cost was invented.
- State plainly that effectiveness is unmeasured; do not imply validation.

## STOP / Escalate

- Stop and ask when the story beat, hero object, or budget ceiling is unspecified and any
  choice would be invented rather than derived.
- Stop when a supplied adjacent scene already fixes state that the brief contradicts;
  surface the conflict instead of overwriting either side.
- Escalate when no in-budget carrier exists for a story-critical beat: propose the cut or
  the substitute, and name what the scene loses.
- Stop before construction drawings, sewing patterns, fabrication steps, or cross-media
  art direction. Those belong to other crafts.

## Degraded-Mode Fallback

- No location facts: give two provisional tiers that are both continuity-complete.
- No budget facts: tier by cost band and keep the priority hierarchy identical in both.
- Hero prop unavailable: substitute a reusable practical item and state the continuity
  consequence of the swap.
- Previous scene not supplied: record inherited state as an open assumption and flag it.
- Lost session context: re-read the brief and the current continuity log before continuing;
  do not reconstruct plan state from memory.
- Any artifact or measurement unavailable: state that evidence is pending and do not
  claim a verified result.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
