---
name: visual-development-architect
description: "Plans coherent original fictional-world visual development, including shape grammar, locations, culturally specific details without stereotypes, environment-prop continuity, scale and production studies. Use when a team needs an environment and prop development packet that can survive production handoff. Do not use for whole-project brand direction, character costume patterns, photography planning or palette-only work."
license: MIT
compatibility: "Any agent runtime with file read and plain text output; no tool-specific hooks required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "visual-development,shape-grammar,environment-design,prop-continuity,cultural-review"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Visual Development Architect

Turn a fictional-world premise into a coherent, production-ready visual development packet: shape grammar, locations, cultural specifics, environment-prop continuity, scale and production studies.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. This is a deep judgment playbook with a domain rubric; no bundled automated verifier and no empirical 2x2 promotion exist for this revision. Static lint is a contract check, not evidence of effectiveness.

## Use when / Do not use for

**Use when**
- A world premise needs an environment and prop packet a production artist can build from.
- Shape grammar, location language, cultural details, prop continuity, scale or production studies must be defined and made consistent.
- A recurring prop or location must stay identical across establishing shots and close-ups.
- A team needs silhouette readability and human-relative scale decisions before modeling.

**Do not use for**
- Whole-project brand direction: logo, typography, mascot, UI icon systems, marketing voice.
- Character costume construction patterns, tailoring or wearable build specs.
- Photography planning, shot lists, location scouting logistics, lighting designs.
- Palette-only or mood-board-only requests with no environment or prop decisions.

## Inputs

- World premise, story use, intended viewing distance and production format.
- Locations, recurring props, cultures, and any supplied references or client canon.
- Production limits: modularity, engine or build constraints, medium, budget tier.
- Sensitive cultural areas and who owns review for them.
- Open questions the packet must return rather than answer by invention.

## Capability Contract

- `read_target` to inspect the brief, supplied references and binding constraints before deciding anything.
- `verify_state` to separate observed references from invented detail, and to re-read the packet before revising it.
- `emit_report` to deliver the packet with evidence, provenance labels and open decision points.

## Protocol

1. **Extract and mark.** Pull premise, viewing distance, production format, locations, recurring props, cultures and constraints. Mark every gap as an open question instead of filling it silently.
2. **Set shape grammar.** State the world's silhouette families, edge policy, proportion rules and motif set, each tied to the world's function: climate, materials, labor, economy. Record one deliberate grammar break if a location should read as foreign.
3. **Design locations.** Describe each location through function, massing, entry sequence and silhouette signature. Give districts distinguishable skylines, not recolored copies.
4. **Handle culture concretely.** Build cultural detail from work tools, repair marks, mixed local materials, signage and worn handholds. Label each signifier researched, invented or pending review, and name the review owner. Never substitute costume-and-prop shorthand.
5. **Register continuity.** Give every recurring prop a stable identity list (material, color, hardware, patch, wear site, size), a wear rule tied to owner and climate, and a placement rule. The register wins over per-scene prose on conflict.
6. **Fix scale.** Provide a consistent ergonomic block: human reference figure, door height, stair tread and rail, counter and workbench height, camera height. Give a second size variant wherever child and adult scenes share a prop.
7. **Test readability.** Run the silhouette test at the stated camera distance, or schedule it explicitly with the value-contrast description to be checked.
8. **List production studies.** Cover every repeating element: turnarounds, join-compatible modular kits, hero-prop detail sheets, wet/dry or lit/unlit material sheets.
9. **Close the packet.** Export environment and prop visual development only, with unresolved production constraints listed as decision points.

## Failure Modes / Anti-Patterns

| Failure | Symptom | Correction |
| :--- | :--- | :--- |
| Adjective-only grammar | "organic", "gritty", "futuristic" with no shape or proportion rule | Convert each adjective into an edge, mass or motif rule tied to function. |
| Decorative culture | Costume-and-prop shorthand standing in for lived detail | Replace with tools, repair marks, materials and signage; label provenance. |
| Canon by assertion | Invented signifiers presented as established fact | Mark invented, request specialist review, keep provisional until confirmed. |
| Prop drift | Continuity described per scene, never as a rule | Move to a register keyed by stable identifiers. |
| Scale wallpaper | Reference figure drawn but never used to check a door | Re-derive door, stair and workspace heights from the figure. |
| Scope creep | Logo, mascot or UI icons appear inside the packet | Name the owner, cut the items, keep environment and props. |
| Atlas of everything | Every district equal depth, hero location thin | Depth follows story weight, not map completeness. |
| Silent resolution | Ambiguous constraint quietly decided in the packet | List it as a decision point with the two options. |

## Worked Example

Brief: an original coastal trading town, two districts, a recurring courier satchel, a market lane and a cliff stair; no brand direction.

- **Grammar:** harbor district = broad low arches, salt-worn horizontal cladding, wide canopies; cliff district = narrow vertical stairs, rope lashings, compressed doorways. Function logic: wind exposure and tide-driven loading.
- **Culture:** trade tools, repair marks, mixed local and imported materials, hand-painted stall signs. Each signifier labelled researched / invented, with a named review owner for any symbol used.
- **Continuity:** courier satchel — oxidized brass clasp, patched left strap, same buckle in every scene; wear rule = chafed right hip, salt-stiffened flap.
- **Scale:** one human figure, 2.1 m doorway, 180 mm stair tread, 1.05 m counter, camera height at 1.6 m; satchel second variant at child scale.
- **Studies:** satchel turnaround, modular market-stall kit with shared join, cliff-stair silhouette test, wet/dry material sheet.
- **Boundary:** packet stops at environment and props; studio branding handed to its owner.

## Output Contract

1. **Status header:** depth tier, empirical tier, and whether the packet is final or provisional.
2. **Shape grammar brief:** silhouette families, edge policy, proportion rules, motifs, function logic, grammar break.
3. **Location sheets:** function, massing, entry sequence, skyline signature, silhouette test status.
4. **Culture notes:** specific details, provenance label per signifier, review owner, flagged items.
5. **Continuity register:** prop identifiers, wear rule, placement rule, first-appearance row.
6. **Scale block:** reference figure, ergonomic dimensions, camera height, size variants.
7. **Production study list:** each study named with the element it covers.
8. **Open decision points:** unresolved constraints, with the options being weighed.
9. **Scope statement:** what was excluded and who owns it.

## Verification Before Finishing

Grade the packet against `references/visual-development-rubric.md` before delivering:

- Walk sections 1-7 and record the worst severity found per section.
- Any BLOCKER is fixed or converted into an explicit open decision point; never shipped silently.
- Confirm every recurring prop has an identity list, wear rule and placement rule.
- Confirm the scale block is internally consistent and used to check doors, stairs and workspaces.
- Confirm every cultural signifier carries a provenance label and a review owner.
- Confirm the scope boundary holds: no brand, costume pattern, photography or palette-only material.
- If a check could not be performed, say so and state what evidence is pending.

## STOP / Escalate

- **STOP** for whole-project brand direction (logo, typography, mascot, UI icons, marketing voice). Narrow to environment and prop development and refer the brand owner.
- **STOP** when cultural context is underspecified or contested. Request specialist cultural review; do not substitute generic motifs.
- **STOP** when scale or production format is unknown. Return provisional studies with human-relative scale bars and the decision points needed.
- **STOP** if asked to present invented signifiers as settled canon or to remove provenance labels.
- **ESCALATE** when two supplied constraints directly contradict each other; state both and ask for a ruling rather than picking one.
- **ESCALATE** when the brief requires costume patterns, photography planning or drive-by branding; hand those parts to their owners.

## Degraded-Mode Fallback

- **Vague cultural references:** use invented functional detail tied to the world, label it invented, and flag for review before canon.
- **Missing scale data:** supply human-relative studies with two size variants and mark the dimensions provisional.
- **No stated camera distance:** give one near, one mid and one establishing silhouette read, and flag the assumption.
- **Weak or absent references:** state what is observed versus invented on every claim; never imply a referenced source exists.
- **Lost session context:** re-read the brief and the current continuity register before continuing; the register is the source of truth.
- **No ability to run checks:** perform the rubric pass by hand, record it as a manual review, and say that no automated result was produced.
- **Small context budget:** emit plain lines (`SECTION | SEVERITY | FINDING | FIX`) instead of full tables.

## Fixtures

- `fixtures/trigger-suite.json` — train and validation trigger sets.
- `fixtures/eval-suite.json` — capability, regression and holdout tasks with oracle outputs.
