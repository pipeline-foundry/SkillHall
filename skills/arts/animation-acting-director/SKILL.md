---
name: animation-acting-director
description: "Plans original character acting through intention, beats, anticipation, timing and spacing, weight, silhouette and expression for one shot. Use when an animator or director needs a frame-aware acting plan tied to a supplied shot length, frame rate and staging limits. Do not use for animation code, scripted rigs, keyframing, rendering, character modeling, dialogue writing or production design."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "animation-acting,character-performance,timing-spacing,silhouette,weight"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Animation Acting Director

Turn a shot brief into a shippable acting plan: one objective, key poses that read in silhouette, beats that fit the frames that exist, and weight an animator can actually build. This is a judgment skill for performance direction. It produces no code, rigs or keyframes, and its effectiveness is unmeasured.

**Status:** `LAYER1_ONLY`, `depth_tier: playbook`. Clean static contract only. No promotion receipt exists for this revision, so empirical lift is `UNVERIFIED`.

## Use when / Do not use for

Use when:

- A shot has a supplied duration and frame rate, and someone must decide what the character does inside it.
- A performance reads vague and needs an objective, obstacle and subtext fixed before posing.
- A beat sheet is overpacked and needs honest frame budgeting and a proposed cut.
- A silhouette or background-extra performance must read without facial detail.
- Weight, anticipation, overlap or settle is missing and must be specified.

Do not use for:

- Animation code, rigging, keyframing, scripted deformation or render setup.
- Character modeling, production design, set dressing or costume design.
- Dialogue writing, voice direction or performance casting.
- Camera placement, coverage or storyboard panel layout.
- Motion-graphics timing, kinetic typography or UI easing curves.

## Inputs

- Shot brief: character objective, story beat and intended audience read.
- Supplied shot duration, frame rate, staging or silhouette limits.
- Character design and costume constraints that affect movement volume.
- Any tone or performance reference, if supplied.

## Protocol

1. **Fix the objective.** Write one sentence naming what the character wants, what blocks it, and the subtext. Name the single idea the audience must read.
2. **Convert time to frames.** `fps x seconds = total frames`. Show the arithmetic. If frame rate is missing, use percentages and mark frames provisional.
3. **Choose key poses.** One pose per story beat, described as silhouette (limb lines, negative space, center of gravity). Fix staging before adding expression detail.
4. **Budget the beats.** Allocate contiguous ranges covering anticipation, action, follow-through and settle. Ranges must sum to the total. Reserve settle frames before anything else.
5. **Set timing and spacing.** Place weight changes with slow-in or slow-out; snap effort; shorten holds for small gestures. Assign overlap to cloth, hair, props and carried load.
6. **Plan weight transfer.** Mark where the center of gravity moves, how deep the compression goes, and which contact holds.
7. **Sequence the leads.** Eyes before head, head before torso, torso before hips on initiation. Reverse only for deliberate recoil.
8. **Restrain expression.** Build a narrow arc that supports the objective, then run the face-obscured test: the dominant beat must survive unseen.
9. **Hand off.** Deliver frame ranges, pose descriptions and timing corrections. Exclude code, rigging and keyframing.

Load `references/acting-beat-rubric.md` when grading whether a plan actually reads, when two beats compete for the same silhouette, or when a brief must be rejected as overpacked.

## Failure Modes / Anti-Patterns

- **Frame arithmetic drift** - ranges that do not sum to `fps x seconds`. Always show the total.
- **Beat pileup** - more emotional turns than frames can settle. Merge, move offscreen, or cut.
- **Emotion-first direction** - "she looks sad" instead of an action pursued against an obstacle.
- **Silhouette mush** - arms pinned to the torso; pose only legible with facial detail.
- **Floating weight** - no anticipation, no compression on contact, no settle after.
- **Symmetrical easing everywhere** - nothing reads heavy or snappy.
- **Prop amnesia** - carried packs and held objects neither lag nor overlap.
- **Invented staging** - assuming camera coverage, cuts or a second shot that was never given.
- **Scope creep** - sneaking keyframe, rig or render instructions into an acting plan.

## Worked Example

Brief: 2 s at 24 fps, character drops a house key, glances offscreen, hides disappointment.

- Objective: wants to leave without being seen; obstacle is the visible dropped key; subtext is that the failure is private.
- Frame math: 24 x 2 = 48 frames.
- Beats: 0-8 neutral, eyes drop to key. 9-14 anticipation, inhale and shoulder lift, hand starts down. 15-22 reach plus head-led glance offscreen. 23-30 lift key, weight shifts to the back foot. 31-40 mask: eyes lower before the mouth settles, hand closes around key. 41-48 settle on a held silhouette.
- Checks: ranges sum to 48; elbows stay clear of the torso; the key hand reads as a black shape at thumbnail size; the mask beat survives with the face obscured.

## Output Contract

1. **Objective line** - want, obstacle, subtext, and the one idea the audience must read.
2. **Frame budget** - fps, duration, total frames, and the arithmetic shown.
3. **Beat sheet** - contiguous frame or percentage ranges, one key pose per beat, each pose described as silhouette.
4. **Timing and spacing notes** - slow-in/out placement, snaps, holds, and overlap assignment.
5. **Weight notes** - center-of-gravity shifts, compression depth, contact holds.
6. **Expression arc** - restrained beats plus the face-obscured test result.
7. **Escalation list** - any beat that will not fit, with the proposed cut and its story cost.
8. **Assumption list** - anything inferred because the brief was silent, marked as inferred.
9. **Scope statement** - explicit confirmation that no code, rigging, keyframing or rendering is included.

## Verification Before Finishing

- Re-add the ranges and confirm they equal `fps x seconds`.
- Confirm every beat in the brief has a pose, a range and a weight intention.
- Apply the face-obscured test to the dominant beat; if it fails, fix the pose, not the face.
- Walk `references/acting-beat-rubric.md` dimension by dimension and grade the plan; any BLOCKER means revise before handing off.
- Confirm every assumption is labeled and nothing outside the brief was invented.
- Confirm no bundled verifier artifact or measured verifier result is claimed; this package ships no verifier and grades statically.

## STOP / Escalate

Stop and hand off when every required beat has a readable key pose, a frame range, and a weight intention inside the shot length.

Escalate instead of guessing when:

- Duration or frame rate is missing and percentages would mislead the animator.
- The brief requires beats that provably cannot fit, and choosing which story beat to sacrifice is the director's call.
- The shot depends on staging, coverage or other shots that were not supplied.
- Character design or costume volume changes the silhouette and was not described.
- The request crosses into rigging, keyframing, code, rendering or dialogue performance.

Never proceed silently past an escalation point.

## Degraded-Mode Fallback

- **Unknown frame rate:** deliver percentage-based ranges, state the fps assumption, and mark frame ranges provisional.
- **Beats will not fit:** merge or move the beat offscreen, reserve the remaining settle frames, and state the story cost.
- **Costume or design unspecified:** plan with a generic silhouette, flag the assumption, and note which poses may need re-staging.
- **Lost session context:** re-read the supplied brief and the current beat sheet before continuing; do not extend a plan from memory.
- **No verifier available:** grade against `references/acting-beat-rubric.md` by hand and label the verdict as static review, not measured performance.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
