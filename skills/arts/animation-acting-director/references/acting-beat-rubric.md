# Acting Beat Rubric

Severity-graded rubric for judging an animated acting plan: does the shot's performance actually read, and does it fit the frames that exist?

## Contents

1. Grading levels
2. Dimensions and checks
3. Concrete failure modes
4. Anti-patterns
5. Quality checklist
6. Edge cases

## 1. Grading levels

- **BLOCKER** - the plan cannot be shot as written: frame math wrong, beat exceeds duration, no readable key pose, or performance contradicts the stated objective. Reject and revise before handoff.
- **WARN** - the plan is shootable but will likely read poorly or force an animator to invent missing decisions.
- **INFO** - defensible craft choice worth recording so a later pass does not silently reverse it.

## 2. Dimensions and checks

### D1 Frame budget (BLOCKER if arithmetic is wrong)

Recount every range: start + end - 1 must equal the claimed frame count, and the ranges must sum to the stated total (fps x seconds). Sub-8-frame beats for a large body move, or 24+ held frames with no settle, are WARN unless the shot is intentionally a hold.

### D2 Objective and obstacle (BLOCKER if absent)

One sentence must name what the character wants, what blocks it, and the subtext. A beat sheet with no objective produces pantomime: gestures that illustrate an emotion label instead of pursuing something.

### D3 Key pose silhouette (BLOCKER if unreadable)

Every story beat needs one pose that reads as a black shape. Positive space (limbs clear of the torso) and negative space (gaps that describe the pose) both matter. If two beats share an identical silhouette, the audience cannot tell the character changed.

### D4 Timing and spacing (WARN, BLOCKER if static)

Timing decides when a move happens; spacing decides how far it travels per frame. Slow-in/slow-out marks weight change; evenly spaced frames read as mechanical. Look for: anticipation before effort, snap on the action, deceleration into contact, overlap on cloth, hair, packs or props.

### D5 Weight and center of gravity (BLOCKER if floating)

Name where the center of gravity sits and when it transfers: heel to ball, knee bend depth, hip travel, counterweight from a carried load. A sit-down, jump or heavy lift with no compression and no settle reads as floating regardless of eases.

### D6 Line of action and leads (WARN)

Eyes lead head, head leads torso, torso leads hips on initiation. Reversing the chain (hips moving before a look) reads as dead or robotic unless it is deliberate recoil.

### D7 Expression restraint (WARN)

Expression supports the objective; it does not announce it. Verify the key beat survives with the face obscured. Eye work before mouth work reads older and more interior.

### D8 Offscreen/narrative legibility (WARN)

For background extras and wide shots, the performance must read at thumbnail size in under a second: one dominant beat, no detail-dependent emotion.

### D9 Staging and costume constraints (WARN)

Limbs, sleeves, props and props carried on the back change the silhouette. Check the pose still reads with the costume volume the brief specifies.

## 3. Concrete failure modes

- **Frame arithmetic drift** - 2 s at 24 fps written as "60 frames"; ranges summing to 44 of 48 frames.
- **Beat pileup** - three emotional turns inside 24 frames with no settling time between them.
- **Silhouette mush** - elbows pinned to the torso, so arm posture is invisible at thumbnail size.
- **Expression-forward acting** - the plan leans on brow and mouth while the body stays neutral.
- **Floating weight** - no anticipation, no compression on contact, no post-contact settle.
- **Universally eased motion** - every move symmetric ease-in/ease-out, so nothing feels heavy or snappy.
- **Prop amnesia** - a carried pack or held object does not lag, overlap or settle.
- **Backwards lead** - hips initiate a turn the eyes already finished.
- **Offscreen invention** - the plan assumes staging, coverage or camera move it was never given.

## 4. Anti-patterns

- Directing by emotion adjective ("she looks sad") instead of by action and obstacle.
- Adding facial detail to fix an unreadable pose.
- Inventing new shots, cuts or camera moves to solve a frame-budget problem.
- Padding holds to fill remaining frames instead of reserving settle time.
- Mixing percentage and frame notation in one beat sheet without conversion.
- Handing off a plan that quietly includes keyframe, rigging or render instructions.

## 5. Quality checklist

- [ ] Fps and duration converted to a total frame count, shown in the plan.
- [ ] Every beat range is contiguous and the ranges sum to that total.
- [ ] Objective, obstacle and subtext stated in one sentence.
- [ ] Each beat has one readable key pose described by silhouette, not emotion.
- [ ] Anticipation, action, follow-through and settle reserved for each move.
- [ ] Center-of-gravity shift named for every weight transfer.
- [ ] Overlap assigned to cloth, hair, props or carried load.
- [ ] Face-obscured test passed for the dominant beat.
- [ ] Expression arc restrained and subordinate to the objective.
- [ ] Constraints from the brief restated; nothing invented outside them.

## 6. Edge cases

- **Sub-second shots**: one beat only. Choose the moment of change; everything else is posture.
- **Face hidden or silhouette-only**: posture, weight and spacing carry all meaning; expression notes are INFO.
- **Unknown fps**: give percentage ranges, state the conversion assumption, and mark frame ranges as provisional.
- **Overpacked brief**: flag it, propose the cut, and state the story cost. Do not silently drop a beat.
- **Dialogue-driven shot**: hold the body still at the line, act on the breath before and after it.
- **Cycles and loops**: the first and last pose must match, and the weight shift must not read as a reset.
- **Continuity from a prior shot**: match the incoming pose and weight state before planning new beats.
