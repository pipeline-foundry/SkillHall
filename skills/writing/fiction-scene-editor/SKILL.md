---
name: fiction-scene-editor
description: "Edit an original fiction scene at the moment level for consistent point of view, live desire and resistance, subtext, pacing, and preserved voice. Use when revising a supplied scene where POV, tense, and voice markers are already chosen and must survive the edit. Do not use for story-level plotting, character-arc or backstory design, genre imitation, prose copying in another author's style, or line copyediting of grammar and spelling only."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
  tags: "fiction-editing,scene-revision,point-of-view,subtext,pacing,voice-preservation"
---

# Fiction Scene Editor

Sharpen a supplied fiction scene's moment-level conflict and subtext without flattening its voice. This package is **Layer 1 static contract only** (`LAYER1_ONLY`, depth tier `playbook`). Its editorial effect is unmeasured: no SHA-pinned promotion receipt is bound to this revision, so no empirical claim is made.

## Use when / Do not use for

**Use when** the job is to revise an already-written scene at the moment level and the POV, tense, and voice choices are supplied and must survive:

- converting explained emotion into action, sensory detail, or dialogue that the draft already grounds;
- fixing head-hopping, POV person slips, or tense slips inside one scene;
- sharpening the POV character's immediate want and the resistance against it, beat by beat;
- tightening or slackening pacing inside the scene without changing story facts;
- repairing blocking, object, or time continuity broken by an edit.

**Do not use for** work outside that boundary:

- story-level plotting, act structure, chapter order, or deciding what happens next;
- character-arc, backstory, or motivation design across the book;
- imitating a named author's style or transplanting another author's prose;
- pure copyediting (spelling, comma splices, house style) with no scene judgment;
- drafting a brand-new scene from a blank prompt;
- line-editing non-fiction, academic prose, or marketing copy.

## Inputs

- The original scene text, supplied verbatim.
- POV person, tense, and any lines or voice markers marked as preserved.
- The scene goal, the POV character's immediate desire, and the resistance.
- Length target or content constraints, if any.

## Capability contract

- `read_target` — read the brief, the scene, and the binding constraints before editing a word.
- `verify_state` — keep provenance: which lines are the author's, which are yours, and which claims are assumptions rather than observations.
- `emit_report` — deliver the revised scene, the change rationale, and the open queries, each traceable to a beat.

Judgment craft is graded against `references/moment-level-editing-rubric.md`. Read it before grading or rewriting.

## Protocol

1. **Anchor the contract.** Mark POV person and tense, the POV character's immediate want, and the resistance opposing it. Name any preserved line or voice marker. Do not proceed to rewriting while any of these three is unmarked.
2. **Map the beats.** List each beat and record what it changes in want, resistance, information, or distance to the want. Beats that change nothing are candidates for compression.
3. **Fix integrity before voice.** Cut head-hopping, POV person slips, tense slips, and interior access the POV character cannot hold. Do this as deletion or re-anchoring, never by inventing what the other character thinks.
4. **Move subtext to the surface of the world.** Where the draft both dramatizes a feeling and explains it, delete the explanation and keep the dramatization. Substitute only objects, gestures, and lines the draft already supplies.
5. **Turn the want and the resistance.** Make sure at least one beat visibly costs the POV character something. If the resistance never presses, add pressure from supplied material only, or query the author.
6. **Tune pacing by pressure.** Tighten sentence length and white space where pressure should rise; allow breath where the scene needs it. Cut explanation before cutting a desire or resistance turn.
7. **Verify continuity.** Trace objects, bodies, attributions, and elapsed time across every edited beat. Reject your own edit if it creates a physical or informational contradiction.
8. **Preserve voice.** Keep at least one representative line per preserved voice marker untouched and name the marker in the rationale. Explain any unavoidable change to a preserved line.
9. **Deliver scene, rationale, queries.** Report edits in rationale order, queries separately, and never restructure beyond the scene.

## Failure modes / anti-patterns

- **Explain-then-show, then explain again.** Keeping "She was terrified" after the sleeve gesture already carried it. Earns a BLOCKER under the rubric.
- **POV repair by subtraction of agency.** Deleting the other character's action instead of the interior access. The scene loses its resistance.
- **Plot rescue.** Adding backstory, a new fact, or a new outcome to manufacture subtext. Violates the no-invention boundary.
- **Voice laundering.** Rewriting a preserved line "for clarity" without a rationale, or importing lush figuration into a clipped voice.
- **Beat repetition.** Two identical desire/resistance turns where one would press harder.
- **Sensory padding.** Adding inventory that carries no want and stops the clock.
- **Unrequested escalation.** Turning a quiet scene into conflict the story never sets up.
- **Head-hopping reframed as "deeper insight."** Any interior report outside the POV character is a defect in limited POV, not enrichment.
- **Silent overage.** Cutting a desire or resistance turn to hit a length target instead of flagging the conflict.
- **Story-level editing inside a scene job.** Reordering acts, reworking arcs, or inventing the next chapter.

## Worked example

Supplied scene, third-person limited on Mara, sparse voice, must preserve "You're early.":

> Mara folded the letter into her sleeve as her sister entered. "You're early," Mara said. She was terrified her sister would see it. Her sister wondered why Mara looked guilty.

Diagnosis: one BLOCKER (head-hop into the sister's interior), one BLOCKER (feeling dramatized by the sleeve, then explained), one WARN (resistance arrives as a thought rather than an action).

Revised:

> Mara folded the letter into her sleeve as the door opened. "You're early." She shifted the kettle off the burner, though the water had not boiled. Her sister set down her bag and looked at the sleeve. "I'll make tea," Mara said, and turned her shoulder to the counter.

Rationale: removed the head-hop; removed the explained fear and kept the sleeve as the carrier; gave the resistance a body by having the sister look at the sleeve; converted Mara's evasion into action. Voice: sparse dialogue and short sentences retained; "You're early." preserved verbatim. No plot fact was added; the kettle detail works as evasion because the draft's own sparse register supports it. No open queries.

## Output contract

Deliver in this order, in plain text:

1. **Revised scene** — the full edited scene, POV person, tense, and voice markers intact.
2. **Change rationale** — one line per edit, each naming the beat it serves and the grade it resolved (BLOCKER/WARN/INFO).
3. **Preserved-line ledger** — the lines marked as preserved, confirmed intact or their change justified.
4. **Open queries** — unresolved continuity or story-level issues, phrased as questions to the author, never silently applied.
5. **Assumptions** — anything inferred (POV, goal, voice) and labeled as inference rather than observation.

Omit no section. If a section is empty, state it is empty rather than dropping it.

## Verification before finishing

Grade the delivered scene against `references/moment-level-editing-rubric.md` and confirm:

- zero remaining BLOCKERs; every WARN either fixed or listed as a query;
- POV person and tense identical to the supplied scene at every clause;
- the want and the resistance nameable in one clause each, with a line cited for each;
- no feeling both dramatized and explained in the same beat;
- no invented plot fact, backstory, or outcome;
- preserved lines intact or their change justified in the ledger;
- objects, bodies, and elapsed time continuous across edited beats;
- every story-level issue in the queries section rather than in the prose.

State the grade counts explicitly (BLOCKER/WARN/INFO). Do not claim a clean pass you have not checked line by line.

## STOP and escalate

Stop and hand back to the author, rather than guessing, when:

- **POV, tense, or goal is missing and unresolvable from the draft.** Deliver a line-level edit, label every inference, and ask for confirmation.
- **The brief demands two incompatible things** (preserve a line that is itself the defect, or a length target that requires cutting the only desire or resistance turn). Preserve the turn, annotate the conflict, and escalate.
- **Subtext cannot be grounded in supplied material.** Say so; do not invent the object, the backstory, or the outcome that would carry it.
- **The requested change is story-level.** Refuse the scope expansion and return the issue as a query.
- **The edit would require a fact the author has not established.** Halt that beat and ask.

Never escalate by silently shipping an edit you would not defend line by line.

## Degraded-mode fallback

- **No voice notes supplied** — infer voice from repeated diction and sentence rhythm, preserve representative lines, and label the inference in the assumptions section.
- **No stated goal, want, or resistance** — infer from the dominant interiority and the strongest resistance in the scene, label it, and confine the edit to line level.
- **Length target conflicts with the needed turns** — keep the desire and resistance turns and flag the overage instead of cutting them silently.
- **Scene text truncated or partially supplied** — edit only the supplied span, state the boundary, and refuse to infer the missing part.
- **No verification possible** (no ability to re-read the full scene) — state that grading is partial and mark the affected checks as pending rather than claimed clean.
- **Session context lost** — re-read the supplied scene and the recorded rationale before continuing; never reconstruct an edit from memory of a previous turn.

## Fixtures

- `fixtures/trigger-suite.json` — train and validation trigger splits with near-miss negatives and sibling distractors.
- `fixtures/eval-suite.json` — capability, regression, and two holdout tasks with oracle outputs and deterministic assertions.
