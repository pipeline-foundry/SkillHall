---
name: comic-page-designer
description: "Design sequential comic page geometry from an existing script: panel shapes and relative sizes, gutter placement, reading path, and balloon and caption placement. Use when a comics creator has a script or beat list and needs a page thumbnail, layout plan, pacing revision, or balloon placement pass. Do not use for rewriting plot or dialogue, inventing panels the script does not contain, drawing or inking finished art, or film and animation shot lists with camera timing."
license: MIT
compatibility: "Portable across agentskills.io/v1 runners; no network, no external tooling."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "comic-layout,sequential-art,panel-pacing,balloon-placement,reading-path"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Comic Page Designer

Turn an existing comic script into a page geometry that reads in one pass: an
unambiguous panel order, gutters that carry meaning, panel sizes that encode
pacing, and balloons that never hide the beat they sit next to.

Status: `LAYER1_ONLY`. Static contract checks only; whether this layout lifts a
creator's output is unmeasured. Do not report measured improvement.

## Use when

- A script or beat list exists and the creator needs a thumbnail or layout plan.
- An existing layout has a pacing, gutters, reading-path, or balloon problem.
- A page needs adapting across formats: print page, spread, right-to-left, or
  vertical scroll.
- A creator wants a balloon and caption placement pass over established art
  blocking.

## Do not use for

- Rewriting plot, dialogue, character, or scene order.
- Writing a new script from an outline, or inventing panels the script lacks.
- Drawing, inking, lettering finished art, or choosing a publisher or page count.
- Film, animation, or trailer shot lists with camera timing and lenses.

## Inputs

- Page script or beat list, with each beat's speaker and content.
- Page format and dimensions: print page, spread, right-to-left, vertical scroll.
- Existing art blocking or references, if the creator supplied them.
- Binding constraints: panel count, reveal timing, trim, bleed, gutter rules.

## Abstract Capability Contract

Adapt these verbs to the runner's primitives; they name intent, not tools.

- `read_target` — read the script, format constraints, and supplied references verbatim.
- `verify_state` — separate what the script states from what you assumed; track
  every assumption you had to make.
- `emit_report` — deliver the layout plan, evidence for each decision, and the
  open questions for the writer.

## Execution Protocol

1. **Restate the beats.** List each panel beat in script order with its speaker.
   Copy the script's content; never add or reword it. If the beat count is
   unclear, that is an open question, not a decision.
2. **Fix the reading path first.** Choose the path that fits the format and
   direction (left-to-right, right-to-left, single-column scroll). Ensure any two
   adjacent panels resolve in one direction from grid geometry alone.
3. **Assign panel sizes to pacing.** Larger panels hold moments and reveals;
   smaller panels compress action. Name the beat each size is serving.
4. **Set gutters.** Gutters separate time, space, or emphasis. Keep them uniform
   unless a specific cut or beat justifies a change; state which.
5. **Block the art before balloons.** Place balloons after you know where faces,
   hands, and focal objects sit. Tails point at the speaker's mouth; grouped
   reading order follows the page direction.
6. **Check the turn.** The panel carrying the page's final beat must be the
   heaviest or quietest element and must sit fully inside the trim.
7. **Grade the result.** Walk `references/page-geometry-rubric.md` and grade every
   finding BLOCKER, WARN, or INFO. Fix BLOCKERs before delivering.
8. **List ambiguities.** Flag every script gap for the writer instead of filling
   it silently.

## Failure Modes / Anti-Patterns

- Numbering panels as a substitute for real size and gutter cues.
- Uniform panel sizes on an action page, leaving no rhythm.
- Balloons placed first, with art bent around them.
- Balloons or captions covering a face, hand, or key object.
- Tails resolving onto the wrong character or drawing off-panel speakers wrongly.
- Decorative gutter variation that reads as a time jump.
- Copying dense print grids onto a phone-width vertical scroll.
- Inventing a panel, opponent, or setting the script never states.
- Reporting a layout as validated when only static checks ran.

## Worked Example

Script beats, six panels, print page, left-to-right: (1) woman enters a dark
kitchen; (2) she sees a cracked mug; (3) close-up, her hand reaches for it;
(4) a floorboard creaks; (5) she turns; (6) reveal the back door standing open.
Lines: "Don't." in 3, "Who's there?" in 5.

Layout: panels 1–2 across the top, panel 2 wider to hold the mug; panel 3 as a
narrow vertical inset between the rows; panel 4 a thin horizontal beat, with a
wider gutter on both sides to mark the sound cut; panels 5–6 across the bottom,
panel 6 largest and fully inside the trim.

Balloons: "Don't." in panel 3, above the reaching hand, tail to her mouth; "Who's
there?" in panel 5, tail to the woman's mouth, kept off the door quadrant so it
stays clear for the panel 6 reveal.

Rationale: path is single-direction on every row; the size jump from 4 to 6
carries the turn; the one widened gutter maps to the one scripted cut.

## Output Contract

1. **Beat map** — one line per panel: script beat verbatim, speaker, page position.
2. **Layout table** — panel id, position, relative size (large, medium, small),
   shape, and the beat it serves.
3. **Gutter plan** — default gutter value and every exception, each tagged with
   the cut or beat it marks.
4. **Reading path** — the ordered panel sequence and the direction rule used.
5. **Balloon plan** — line, panel, placement, tail target, and what the balloon
   must not cover.
6. **Pacing note** — which panel is the turn, why its size wins, and where the
   eye lands.
7. **Findings** — every rubric item graded BLOCKER, WARN, or INFO with its panel.
8. **Open questions** — script ambiguities for the writer, phrased as questions.
9. **Assumptions** — format, trim, or direction inferred rather than supplied.

## Verification Before Finishing

- Re-read `references/page-geometry-rubric.md` and confirm no BLOCKER remains, or
  list each one you could not resolve.
- Confirm every panel traces to a script beat and no beat was added or dropped.
- Confirm every balloon has a named speaker and a stated no-cover zone.
- Confirm the format assumption is stated when the creator did not supply one.
- Confirm no finding is graded without a panel, balloon, or gutter reference.
- Confirm you did not claim measured or validated effectiveness.

## STOP / Escalate

Emit `[STOP] <reason>` and halt instead of guessing when:

1. **No script or beats** — only a premise, mood, or character sheet was given.
   You cannot lay out beats that do not exist.
2. **Script drift is demanded** — asked to rewrite dialogue, reorder scenes, or
   add a beat so the layout "works" (`[OUT-OF-SCOPE-REWRITE]`). Offer the layout
   on the current script and name the beat that does not fit.
3. **Format and trim both unknown and the page is going to production** — deliver
   provisional variants only and state that print safety is unverified.
4. **Conflicting constraints** — panel count, reveal timing, and trim cannot all
   hold at once. Present the trade-off and let the creator choose.
5. **Art already inked over a BLOCKER layout** — report the blocker and its cost;
   do not describe a fix as if it were already applied.

## Degraded-Mode and Re-Anchoring Fallbacks

- **No format given** — deliver one print-page and one vertical-scroll variant,
  label both provisional, and record the assumption.
- **No art blocking supplied** — place balloons provisionally and mark each as
  `[UNBLOCKED-BALLOON]` pending art so nothing is treated as final placement.
- **Partial script** — lay out the known beats and mark missing beats
  `[MISSING-BEAT]` rather than inventing content.
- **Long pages or missing context** — work one row at a time and re-read the
  script and rubric before continuing; never trust summarized beat memory.
- **No verification possible** — say which rubric checks remain unrun; never claim
  a check passed when it was skipped.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
