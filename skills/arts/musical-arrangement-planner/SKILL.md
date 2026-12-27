---
name: musical-arrangement-planner
description: "Develop an original musical arrangement or compositional sketch from a supplied motif, melody, chord progression or creative brief, specifying form, meter, phrase development, harmony, rhythm, instrumentation, register, texture, transitions and loop seams. Use when music feels repetitive, an existing original melody needs a new arrangement, or a score must serve an emotional arc. Do not use for copying a protected song, audio mastering or mixing, licensing advice, notation engraving, recording session logistics, or for claiming a listening review without audio."
license: MIT
compatibility: "Portable agentskills.io/v1. No network, no audio playback and no notation renderer required; all evidence is text-based unless the caller supplies a rendition."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "music,composition,arrangement,orchestration,musical-form"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Musical arrangement planner

Layer 1 static contract only: structure, arithmetic and honesty checks are enforced; artistic quality is judged by a listener and is unverified until then. The stored example is one valid solution; other creative choices can meet the same brief.

## Scope

Use when the caller supplies an original or authorized motif, melody, progression, or an open creative brief and needs a workable arrangement plan: routes, form, section map, motif development, instrumentation, register, texture, transitions, loop seams and duration arithmetic.

Do not use for: copying or closely paraphrasing a protected work; mastering, loudness or mix processing; licensing fees or legal clearance advice; engraving or typesetting a score; booking players or studio time; evaluating a rendered audio file that was never supplied.

## Inputs

Collect, and mark unknown rather than inventing:

- Source material and its rights status: original, authorized, public domain, or unresolved.
- Immutable elements: motif, fixed melody, lyric lines, hook.
- Hard constraints: duration, tempo, meter, bar count, instrumentation, performer level.
- Creative freedom: key or organizing principle, form, density, dynamic arc.
- Intended use: game loop, film cue, stage number, single release, background bed.

## Protocol

1. Fix the frame. State musical function, emotional trajectory, key or named non-tonal organizing principle, meter, phrase unit and total duration. Write the arithmetic explicitly: bars x beats per bar x 60/tempo = seconds. If the stated numbers cannot all hold, stop and escalate instead of retiming silently.
2. Sketch two routes. They must differ structurally - form, phrase treatment, rhythm, harmony, density or texture - not merely in instrumentation or dynamics. State the expressive trade-off of each and do not label dissonance, unusual meter or non-functional harmony as errors.
3. Choose one route and justify it against the brief. Map sections with bar or time windows, the job of each section, and the entry and exit of every part.
4. Develop the motif. Name the technique: fragmentation, sequence, inversion, augmentation, diminution, rhythmic displacement, reharmonization, re-voicing or register transfer. Give concrete material - pitch names, chord symbols, rhythmic grouping - where rights allow.
5. Check playability. Compare each part to a stated practical range, name breath, bow, hand-span, pedal and mute demands, and check register masking between lead and accompaniment. Mark unknown performer constraints.
6. Protect the vulnerable surface. For vocals: thin the accompaniment under sung phrases, place counterlines in phrase gaps, state tessitura, flag vowel collisions. For loops: name the final-to-first chord or gesture, account for pickup and tail, keep the tail out of the loop point, and confirm bar count against the media length.
7. Deliver a reproducible sketch with notation or structured instructions, and separate arithmetic verification from musical judgment.

## Failure Modes / Anti-Patterns

- **Invented arithmetic.** Bar and duration numbers never multiplied out; the plan silently contradicts the brief. Fix: state the product before choosing a form.
- **Two routes, one design.** Route B is Route A with different instruments. Fix: change the structural unit, not the colour.
- **Undefined development.** The motif repeats unchanged while the prose claims variation. Fix: name the transformation per section change.
- **Unverified range claims.** "Comfortable register" with no octave or clef. Fix: give the range or mark it pending.
- **Phantom listening.** "Sounds smooth" with no rendition supplied. Fix: mark listening pending.
- **Dissonance as defect.** Consonance assumed without the brief asking for it. Fix: judge against the stated aesthetic.
- **Seam blind spot.** Loop plans ignore the final-to-first transition or overlap the tail. Fix: state the chord, the tail and the bar count.
- **Courtesy copy.** A protected melody reproduced with a nod to "homage". Fix: refuse and offer an original substitute with the same function.
- **Abandoned map.** Sections specified for the first half, then left to the reader.
- **Mood for decision.** Adjectives replace pitch, rhythm and texture choices.

## Worked Example

Brief: original motif D-F-E-D, 120 BPM, 4/4, 16 bars, quiet game loop, piano and cello.

- Arithmetic: 16 bars x 4 beats = 64 beats; 64 x 0.5 s = 32 seconds. Consistent with the 32-second loop.
- Route A: piano quarter-note ostinato carries the pulse, cello sustains a long legato answer. Route B: sparse cello pizzicato ostinato with isolated high piano replies, wider spacing, slower density build.
- Choose A: continuous quiet motion suits an ambient game bed; B risks a stuttering foreground.
- Map: bars 1-4 Dm, piano motif over D pedal; 5-8 Gm, cello sequence of the motif augmented twice; 9-12 Bb then C, texture thins to root and fifth; 13-16 Dm, motif returns inverted by register, cello rests the final beat to reset.
- Development: bars 5-8 augmentation, bars 13-16 register transfer.
- Checks: cello material stays in the middle register, no crowded low piano chords, piano avoids the cello's octave at cadences. Loop: final Dm to opening Dm, tail cleared on beat 4, seam audition pending.
- Status: proposed arrangement; no rendition supplied, so listening is unverified.

## Output Contract

Return, in order:

1. Premise - function, mood arc, duration arithmetic.
2. Source and rights status.
3. Two routes with structural difference and trade-offs.
4. Chosen route with justification.
5. Section map: bars or time windows, harmony, texture, part roles.
6. Motif development, rhythm and harmonic detail with concrete musical material.
7. Instrumentation, register, playability and masking checks.
8. Loop seam or vocal intelligibility handling where relevant.
9. Verification status: what was computed, what was heard, what remains pending.
10. Next revision.

## Verification Before Finishing

Judge the draft against references/arrangement-judgment-rubric.md before replying.

- Arithmetic recomputed independently and shown; any contradiction escalated, not patched.
- Routes differ structurally; the chosen route is justified, not merely declared.
- Every section has a job and at least one named transformation.
- Range, density and physical demands checked or explicitly pending.
- Verification labels honest: no claimed listening, no claimed rights clearance.
- Any BLOCKER-grade finding from the rubric is fixed before the reply is sent.

## STOP and Escalation

STOP and refuse to proceed copy-based work when the brief requires reproducing a protected melody, arrangement or lyric without permission; offer an original substitute serving the same function and state the rights status as unresolved.

ESCALATE, do not guess, when fixed duration, tempo, meter and bar count cannot coexist; when an instrument or performer range is unknown and the part depends on it; when the intended medium is ambiguous between loop and linear; or when the caller's aesthetic target contradicts the stated constraints.

## Degraded mode

Without audio, a score renderer or the source file, work from supplied evidence only and label every musical claim PROPOSED. Never claim to have heard, played or tested a rendition. If the motif is only described in words, restate it as an explicit pitch or rhythm sequence and mark it as a transcription assumption. With a small context window, deliver one artefact at a time - frame and arithmetic first, then routes, then the section map - and carry the brief forward verbatim. If rights status is unavailable, plan the structure but withhold the material until status is known.

## Fixtures

- fixtures/trigger-suite.json
- fixtures/eval-suite.json
