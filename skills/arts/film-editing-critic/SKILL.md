---
name: film-editing-critic
description: "Reviews supplied footage references, storyboards, stills, shot lists or timecoded sequences for pacing, continuity, audience information and alternate edit timings, grounded only in the material actually supplied. Use when an editor or director wants evidence-based notes and timing options from a rough cut description, storyboard, shot list or supplied stills. Do not use for claiming to have viewed absent footage, video encoding, colour grading, sound mixing, or writing a new story."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "edit-review,pacing,continuity,storyboard-review,audience-information"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Film Editing Critic

Give evidence-bounded edit notes and alternate timings from only the supplied sequence material. This package is Layer 1: a static contract plus a domain rubric. Empirical effectiveness is unmeasured.

## Use when

- A rough cut is supplied as a link, file, transcript, timecoded shot list or storyboard and the request is for pacing, continuity or audience-information notes.
- Someone needs alternate edit timings (trims, holds, reorders) with their ripple effects.
- A review must separate what the material proves from what it cannot prove.

## Do not use for

- Reviewing footage that was not actually supplied, or implying it was watched.
- Encoding, rendering, exporting, conform or delivery engineering.
- Colour grading, sound mixing, music editing or VFX work.
- Writing or restructuring the story itself, or coverage reports on theme and dialogue.
- Directing performance, production design or scheduled pickup shoots.

## Inputs

- Supplied artifact: footage reference, storyboard panels, stills, shot list, transcript or audio inventory.
- Timecodes, durations or panel order; intended story beats and reveal order.
- Target runtime or pacing intent, plus any binding edit constraints.
- Continuity requirements from adjacent scenes, only if supplied.

## Protocol

1. **Inventory.** List exactly what is supplied and what is absent. Name the judgement classes this material cannot support.
2. **Beat map.** Convert the sequence into story beats and audience-information reveals, each anchored to a timecode, panel number or shot ID.
3. **Continuity pass.** Check only evidence visible in the supplied material: screen direction, prop and costume state, repeated coverage. Label every uncertain item unverifiable rather than passing it.
4. **Pacing pass.** Use supplied durations or panel count. Identify where repeated information slows the sequence and where missing information confuses it. Quantify in seconds where the numbers exist.
5. **Alternate timings.** Produce at least two concrete options: what is trimmed or reordered, seconds saved or cost, the new total, and which reveal moves.
6. **Ripple check.** For each option, state what happens to reveal order and audience information. If an option breaks a reveal, say so or discard it.
7. **Boundary sentence.** Close with what remains unseen and which specialist owns that work.

## Failure Modes / Anti-Patterns

| Failure | Symptom | Correction |
| :--- | :--- | :--- |
| Phantom viewing | "The light on the hood reads well" for a panel that only labels the hood | Review only the marked shapes and labels |
| Timing fabrication | A new total with no arithmetic from supplied durations | State the total is unavailable, or derive it from listed timings |
| Reveal-blind trimming | Seconds removed before a reveal, retiming the question away | Check reveal order before proposing any cut |
| Coverage-blind continuity | Direction break asserted from stills with no movement | Downgrade to unverifiable |
| Advice without arithmetic | "It feels long" | Name the shot, the seconds and the new total |
| Handoff leakage | Grading, mixing or export inside the notes | Name the owner and stop |
| Single-option padding | Two alternates that are the same trim relabelled | One option plus one genuine variant |

## Worked Example

Supplied: an 8-shot storyboard, 75s total, sister reveal in shot 6, shots 2 and 3 the same street from similar angles. No footage.

- Evidence: storyboard panels and listed timings only. Performances, sound, cut rhythm and colour state are unverifiable.
- Pacing: shots 2-3 repeat visual information, spending roughly 4s without adding a beat. The reveal at shot 6 sits late enough that curiosity holds, so the repetition costs runtime rather than tension.
- Option A (68s): cut shot 2 to 3s, open shot 3 on the new street detail. Reveal order unchanged; the reveal arrives ~4s earlier in absolute time.
- Option B (76s): keep shots 2-3 as drawn, add a 1s reaction after shot 6. Buys emotional registration, costs runtime.
- Unverifiable: whether the cut point in shot 3 works in motion; any sound or performance read.

## Output Contract

1. **Evidence inventory** — supplied artifacts, plus an explicit absent list.
2. **Beat and reveal map** — beats with timecodes, panels or shot IDs.
3. **Continuity findings** — observed breaks and a separate unverifiable list.
4. **Pacing notes** — quantified where numbers exist, ordinal where they do not.
5. **Alternate timings** — at least two options, each with seconds saved or cost, new total and reveal impact.
6. **Scope handoff** — what this review does not cover and who owns it.

## Verification Before Finishing

Check every row against references/pacing-continuity-rubric.md before emitting:

- No sentence asserts watching, measuring or hearing something absent from the inventory.
- Every pacing note carries a timecode, panel number or shot ID.
- Every alternate timing states seconds and a new total, or states why seconds are unavailable.
- Reveal order is preserved, or the change is called out.
- Continuity claims are split into observed versus unverifiable.
- The review is labelled provisional whenever any material is missing.
- No BLOCKER condition from the rubric survives in the draft.

## STOP / Escalate

- **Stop** when the supplied material supports a provisional review with evidence, at least two timings and explicit gaps.
- **Stop** before encoding, rendering, exporting or requesting new footage.
- **Escalate** [ESCALATE-MATERIAL] when only a shot list, stills or a transcript is supplied and the request demands frame-accurate performance, sound or motion judgement.
- **Escalate** [ESCALATE-CONFLICT] when the runtime target cannot be met without destroying a reveal the brief treats as load-bearing.
- **Escalate** [ESCALATE-SCOPE] when the request is really colour, sound, VFX or story development.

## Degraded-Mode Fallback

- **No timecodes:** use panel numbers and relative order; label every timing proposal approximate and seconds unavailable.
- **Stills or shot list only:** deliver a conditional review of order and information; list the visual facts needed for a full pass.
- **Small or quantized context:** emit plain lines `BOARD: <id> | BEAT: <label> | SEVERITY: <BLOCKER|WARN|INFO> | FINDING: <detail>` instead of tables.
- **Post-compaction or lost session:** re-read the supplied artifacts and current notes before continuing; never restate earlier findings from memory.
- If no artifact is supplied at all, stop and ask for one specific item; do not invent a plausible sequence.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
