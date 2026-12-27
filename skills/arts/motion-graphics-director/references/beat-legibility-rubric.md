# Beat and Legibility Rubric

Grading rubric for a kinetic-type and graphic-transition beat sheet. Grade the delivered spec, not the stated intent. A finding is valid only when you can point at a timing, a hold, a position or a contrast value in the spec itself.

## 1. Severity scale

| Severity | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | Information cannot be read, or the spec cannot be executed as written. | Revise before delivery. Never ship. |
| **WARN** | Readable but fragile: works only under ideal viewing or by luck. | Revise, or justify in writing. |
| **INFO** | Taste-level note with no legibility consequence. | Note only; the author decides. |

## 2. Threshold checks

Grade every visible text element independently. A single element fails on its own merits; one clean element never offsets a failing one.

| Check | BLOCKER | WARN | Acceptable |
| :--- | :--- | :--- | :--- |
| Hold after settle | < 0.5 s, or any exit begins before the read time elapses | 0.5-0.8 s for multi-word copy | >= 0.8 s per element after settle |
| Reading speed | > 20 characters/second sustained | 12-20 characters/second | <= 12 characters/second for body copy |
| Entry/dwell/exit budget | No hold band defined at all | Hold band shorter than entry duration | Hold band >= entry duration |
| Entry animation length | > 1.0 s for one short line | 0.6-1.0 s | 0.2-0.6 s for one short line |
| Contrast backing on footage | No scrim, band or plate stated | Backing narrower than the text band | Solid or gradient backing behind every text band |
| Text width | Body copy wider than 80% of frame | Wider than 65% of frame | <= 62% of frame at title size |
| Safe area | Any glyph outside the stated safe area | Within 2% of the margin | Inside the safe area with clearance |
| Reduced-motion parity | Variant drops information, or travel/scale/parallax survives | All information kept, order changed | All information kept, travel replaced by fade or cut |
| Audio cue alignment | Entry lands off the stated cue with no offset noted | Within 1 frame, unstated | Entry named against the cue with an offset in frames |

A value the spec omits is `[UNVERIFIED]`, which fails the row it belongs to.

## 3. Concrete failure modes

- **Mid-read exit**: an exit starts before the element's estimated read time elapses. BLOCKER.
- **Phantom hold**: a hold is claimed in prose but absent from the timing column. BLOCKER.
- **Beat stacking**: two text bands animate into overlapping regions inside one beat with no handoff. BLOCKER.
- **Crowd-copy overflow**: more elements scheduled than the runtime can hold at the stated reading speed. BLOCKER.
- **Scrim dodge**: "slightly darker" or "maybe a gradient" instead of a stated scrim, band or blur radius. WARN.
- **Hold hog**: one element takes over 60% of runtime while another carries required information. WARN.
- **Tiny legal line**: compliance or credit text set below the legibility floor for the deliverable size. WARN.
- **Easing drift**: named curves change between sections with no reason recorded. WARN.
- **Decorative travel**: spin, bounce or parallax carries no hierarchy signal. INFO, unless it delays a hold, then WARN.

## 4. Anti-patterns

- Timing given only as "fast", "snappy" or "punchy" with no numbers.
- A single animatic beat reused for every element so the piece reads as one pulse.
- Every element entering with the same curve and duration, flattening the hierarchy.
- Reduced-motion described as "same but less" instead of an enumerated replacement.
- Copy rewritten to fit the motion instead of the motion resized to fit the copy.
- Frame-rate changes left unaddressed when easing defaults to whole frames.

## 5. Quality checklist

1. One action the viewer must take is named, and one element carries it.
2. Every element has an explicit in, hold and out, in seconds or frames.
3. Total scheduled read time is reconciled against runtime with the arithmetic shown.
4. Transitions are justified as cut, crossfade or match-move, not merely chosen.
5. Contrast backing is stated per text band, including the worst frame of the plate.
6. Safe areas, aspect ratio and muted-viewing conditions are checked, not assumed.
7. Reduced-motion variant keeps every element and every timestamp it must hold.
8. Handoff values are complete enough that an animator needs no design decision.
9. No element is left animating at the final frame.
10. All assumptions are named as assumptions, not silently folded into the plan.

## 6. Edge cases

- **Zero supplied footage**: state the backing as a designed value, not a derived one.
- **Audio-driven cut**: if the cue is unverified, give the cue time in code and mark it provisional.
- **Very short runtime**: prefer one element with a real hold over three with none.
- **Many required credits**: sequence rather than shrink; shrinking breaks legibility before sequencing does.
- **Looping deliverable**: require a matched first and last frame or a declared hard cut.
- **Right-to-left copy**: reading order and entry direction must be mirrored, not reused.
- **Legacy reduced-motion tooling**: treat fade-in-place as the minimum fallback, not an excuse to drop elements.
