# Character Design Rubric (judgment craft)

Scoring rubric for character-visual-designer. Apply it to the artifact you were given, not to the artifact you wish you had. Every finding gets a severity and an evidence pointer.

## Contents

1. Severity model
2. Scoring dimensions
3. Concrete failure modes
4. Anti-patterns
5. Quality checklist
6. Edge cases
7. Reporting format

## 1. Severity model

| Severity | Meaning | Effect on deliverable |
| :--- | :--- | :--- |
| BLOCKER | Design cannot ship: unreadable, unoriginal, unsafe, or internally contradictory | Withhold the sheet; state the defect and the required fix |
| WARN | Ships but will cost revisions in production or reading at small size | Deliver with the caveat named in the output contract |
| INFO | Craft note that improves quality without changing the decision | Note once, do not pad |

A single BLOCKER outranks any number of INFO refinements. Never downgrade a BLOCKER to WARN because the deadline is short.

## 2. Scoring dimensions

Score each 1-5 and cite the evidence that produced the score. Do not average a BLOCKER away.

| Dimension | 5 | 3 | 1 |
| :--- | :--- | :--- | :--- |
| Silhouette readability | Identifiable as a filled shape at the smallest intended size | Readable only with interior detail | Reads as a generic humanoid blob |
| Cast distinctness | Differs from castmates in mass, proportion and posture simultaneously | Differs only by costume or hue | Interchangeable with a castmate |
| Narrative legibility | Costume, prop and posture state role and conflict without captions | Role implied but not the conflict | Generic costume, no story |
| Construction repeatability | Proportion ratios, layers and anchor points survive every view | Survives front and side only | Each pose invents new anatomy |
| Value / grayscale integrity | Separates without hue | Separates at mid-size only | Collapses to one value |
| Originality | Independent construction and gesture, no surviving signature elements | Distant resemblance to a known property | Recolor or trace of a protected character |
| Motion plausibility | Joints, prop mass and cloth behave under action | Stiff but not broken | Rig or collision impossible |

## 3. Concrete failure modes

- **Hue-only distinction.** Two castmates differ only by palette. BLOCKER when the medium is black-and-white, silhouette-first, or VFX-lit; WARN otherwise, with a required value/shape change.
- **Detail-dependent identity.** Identity lives in a buckle or logo that vanishes at 32 px or in a crowd shot. BLOCKER if that size is the stated deliverable.
- **Recolor of a protected design.** Same silhouette, emblem logic and pose with new colors. BLOCKER, no exceptions.
- **Stereotype-as-character.** Body type, ethnicity, disability or age carries the whole personality. BLOCKER: rewrite cues to act through posture, tools and behaviour.
- **Sheet drift.** Coat length, pouch side or hair mass changes between views without being declared a variation. BLOCKER for a reference sheet deliverable, WARN for a concept sketch.
- **Single-variant submission.** One silhouette presented as the answer where the brief asked for exploration. WARN, unless uniqueness is unproven (then BLOCKER).
- **Rig denial.** Costume layers, capes or props cross joints the medium animates. BLOCKER for a rigged production, WARN for illustration.
- **Spec inflation.** Declaring a sheet "approved" or "consistent" when no rendered sheet exists. BLOCKER: a claim is not evidence.
- **Constraint amnesia.** Ignoring a stated collision volume, palette limit or poly budget. BLOCKER when the constraint is explicit.

## 4. Anti-patterns

- Adding accessories to fix a weak silhouette instead of changing mass and posture.
- Using shading to rescue a value structure that fails in flat fill.
- Writing "iconic", "memorable" or "appealing" as evidence instead of naming the cue that carries it.
- Copying a known property and calling the changes "inspiration".
- Treating front view as the real design and side/back as decoration.
- Redesigning an established character without recording what the story requires to stay fixed.

## 5. Quality checklist

Run before any sheet is called done:

- [ ] Filled silhouette is separable from every castmate at the smallest intended size.
- [ ] The size test is named numerically (px, panel width, screen height), not "small".
- [ ] Three genuinely different proportion/mass/gesture routes existed before one was chosen.
- [ ] Chosen route is justified against the cast, not just against the brief.
- [ ] Every invariant feature is listed, and every permitted variation is listed separately.
- [ ] Palette roles are named by job (base, accent, signal), not by swatch.
- [ ] Value structure holds in grayscale.
- [ ] Identity cues are construction-level, not detail-level.
- [ ] Medium constraints (rig, collision, tile, poly, engine palette) are addressed or flagged.
- [ ] Originality check compares construction and gesture, not just color.
- [ ] Anything not rendered is labelled proposed, not verified.

## 6. Edge cases

- **Established IP handed to you:** identity is fixed; only record which invariants must not move.
- **Non-human or object character:** silhouette and prop logic carry role; face realism rules do not apply.
- **Mascot at extreme small size:** one dominant shape, at most two cues, no fine interior lines.
- **Silent background cast:** deliberately similar is correct; distinguish by role grouping, not individual identity.
- **Inconsistent brief:** stop and ask which constraint wins; do not average conflicting constraints.
- **No image access:** everything becomes a written specification with status PROPOSED.

## 7. Reporting format

`dimension - score/5 - severity - evidence - required fix`

Close with: chosen silhouette and why, invariants, permitted variation, unresolved constraints, and originality status.
