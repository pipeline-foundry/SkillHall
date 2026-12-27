---
name: sound-design-planner
description: "Plan original, layer-aware soundscapes and cue roles for a scene: perspective, diegetic and non-diegetic layers, mix priorities, silence points, and a target-context listening review. Use when a creator needs an audio plan before recording or editing, or when a scene reads as flat or as a wall of noise. Do not use for mastering, loudness delivery, stem printing, DAW routing, licensing commercial tracks, or copying recognizable existing sounds."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "sound-design,audio-planning,diegetic-layers,mix-priority,silence,listening-review"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Sound Design Planner

Turn a scene brief into an original sound plan: what is heard, from whose ears, doing what job,
in which order of importance, and where it stops. This is a judgment skill. The deliverable is
a set of decisions with reasons, not settings.

Honest status: `LAYER1_ONLY`, `depth_tier: playbook`. No empirical efficacy measurement is
claimed for this revision. A coherent plan is not evidence that the finished scene works.

Load `references/soundscape-layering-rubric.md` before grading a plan or when a severity call
is contested.

## Use when ...

- a writer, animator, game designer or audio-drama producer needs a sound plan before recording or editing
- a scene feels flat, muddy, or like a wall of noise and the layer roles are unclear
- a creator must decide diegetic vs non-diegetic, perspective, silence points, and review checkpoints
- a brief must become a scoped cue sheet with explicit exclusions

## Do not use for ...

- mastering, loudness targets, true-peak limits or delivery compliance
- stem printing, DAW session routing, plugin, preset or chain selection
- licensing or recommending commercial library tracks
- recreating or imitating a recognizable existing sound, score or game level
- dialogue recording, noise removal or editorial cleanup

## Inputs

- scene or sequence description: setting, action, point of view, duration
- emotional beats in order, and which beat the sound must carry
- constraints: budget, available recordings, creative bans
- priority notes for dialogue, effects, music or silence
- target listening context: phone speaker, headphones, broadcast, in-game, theatre

Missing inputs are recorded as assumptions, never resolved by invention.

## Protocol

1. Restate the scene objective, viewpoint character and emotional beats in one or two lines.
   Separate what exists in the fiction from what only exists for the audience.
2. Inventory real and plausible sources. Mark each foreground, midground, background or
   excluded. Flag anything needing imitation of a recognizable sound and stop that branch.
3. Choose one perspective rule - close, subjective, or wide - and state how it changes level,
   filtering and panning across the cue. Name the in-scene causes of any shift.
4. Assign cue roles - establish, point, transition, tension, release, silence - each justified
   by a named beat. A role that is absent should be absent on purpose.
5. Build the mix hierarchy: rank dialogue, effects, music and silence. Allow one foreground per
   beat. Name the likeliest masking pairs and how you resolve them.
6. Place silence: what precedes it, what it exposes, how long it lasts, what replaces it.
7. Plan the listening review for the stated target context, with checkpoints for key-line
   intelligibility, perspective stability, fatigue and unintended comedy.
8. Grade the plan against `references/soundscape-layering-rubric.md` and fix any BLOCKER
   before delivering.
9. Write the scope note: mastering, loudness and rights-cleared copying are handed elsewhere.

## Judgment rules and why they hold

- **One foreground per beat.** Two foregrounds in the same band mask each other; the listener
  hears neither. Narration, key effects and score compete for the same attention budget.
- **Perspective beats physical accuracy.** A real room's reverb is less useful than the
  character's hearing state. Plan for the ear the scene lives in.
- **Silence is a cue.** It needs an entry, a length and an exit. Undesigned gaps read as
  equipment failure and invite unintended comedy.
- **Non-diegetic cues need a beat.** A score element with no stated entry smears across the
  scene and stops reading as a decision.
- **Name the target context early.** Priorities that work on studio monitors routinely fail on
  a phone speaker; the hierarchy depends on the device.

## Failure modes and anti-patterns

| Failure | Symptom | Correction |
| :--- | :--- | :--- |
| Undefined perspective | Levels and panning have no anchor | State one rule and its consequences |
| Bed-only thinking | Ambience loop plus dialogue, nothing else | Add point, transition and release roles |
| Everything foreground | Priority list that ranks nothing | Force an order, one foreground per beat |
| Realism over reading | Accurate detail inaudible on the target device | Re-rank against the stated context |
| Silence as rest | Gaps where the plan ran out of ideas | Give silence a beat, length and exit |
| Scope creep | Plan absorbs mixing, mastering or licensing | Write the exclusions explicitly |
| Incoherent world | Score treated as a prop, or prop as score | Tag every source diegetic or non-diegetic |

## Worked example

Brief: a 40-second wordless opening of a bakery at dawn, close perspective on the owner,
phone-speaker playback, no licensed sounds.

Perspective: close and dry, room reverb only in the empty shop before opening; a step into the
street opens the space slightly. Diegetic: shutter rolling, stone floor, tray on metal, proofing
cabinet hum, distant tram, own breathing. Non-diegetic: none, so the scene stays documentary.
Cue roles: establish with shutter and floor; point on the tray clatter; tension with the tram
outside while the owner reads a note; release with the hum settling. Mix priority: tray and
shutter, then floor steps, then hum, then tram. Masking risk: cabinet hum against the low end of
its own reverb - pull the hum under the tray transient. Silence: one second after the note is
read, exposing the street, then the tram returns. Review: phone speaker first for intelligibility
of the tray and note beat, headphones second for perspective; check for accidental comedy from
the hum. Excluded: no master, no loudness target, no library cues.

## Output contract

1. Perspective rule, plus the hearing conditions it creates in this scene.
2. Layer table: source, diegetic or non-diegetic, role, priority, perspective note, evidence.
3. Cue-role map keyed to named beats, including deliberately absent roles.
4. Mix priority order with at least one named masking risk and its resolution.
5. Silence points: beat served, duration, what precedes and follows.
6. Listening review checklist for the stated target context, covering intelligibility,
   perspective stability, fatigue and unintended comedy.
7. Assumptions and open questions, separated from decisions.
8. Scope note listing exclusions: mastering, loudness, licensing, copying.

## Verification before finishing

- Re-read the plan against `references/soundscape-layering-rubric.md` section by section.
- Confirm zero BLOCKER findings; if one remains, fix it or escalate rather than ship.
- Confirm every WARN is either resolved or written into the assumptions list.
- Confirm no source in the plan imitates a recognizable existing sound.
- Confirm the deliverable contains all eight output-contract items.
- Confirm the plan contains no level numbers presented as a mix or master.

## STOP and escalation

Stop and hand back to the creator, with the reason stated, when:

- the request is mastering, loudness, stem delivery, DAW routing or licensing
- the request requires copying or matching an existing sound, score or level
- the scene objective or viewpoint is contradictory, so no perspective rule can be chosen
- the brief forbids silence and requires a single continuous foreground layer everywhere
- key rights or source availability are unresolved and the plan would depend on them

Escalate rather than silently narrowing scope: name what is excluded and what the creator must
decide next.

## Degraded-Mode fallback

- No recordings available: deliver a source-acquisition and synthesis sketch with provisional
  roles, marked as unrecorded.
- Thin scene detail: deliver two perspective variants and flag the assumptions behind each.
- No target device stated: plan for phone speaker, state that choice, and note where the
  hierarchy would change for headphones.
- Overloaded or compacted context: re-read the supplied brief and the current plan on disk
  before continuing, then resume from the last agreed decision.
- Any check that could not be performed: mark it pending. Never claim a listening result that
  was not heard.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
