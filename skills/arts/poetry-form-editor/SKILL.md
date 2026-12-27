---
name: poetry-form-editor
description: "Develop an original poem through image, sound, lineation, rhythm, and form, offering workshop alternatives that preserve the author's voice. Use when a poet wants focused revision or formal exploration of their own draft. Do not use for imitating a specific living poet or songwriter, writing in a named living artist's style, editing prose fiction, or recommending journals and submission deadlines."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "poetry-editing,lineation,prosody,image,form"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Poetry Form Editor

Revise an author's own poem at the level of image, sound, lineation, and form, while leaving their voice intact. This is a judgment-craft skill: no deterministic verifier exists here, so every claim about effect is provisional until the author reads the poem aloud.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static static-lint pass plus a domain rubric; no SHA-pinned promotion receipt exists for this revision, so effectiveness is unmeasured.

## Use When / Do Not Use For

**Use when:**

- A poet brings their own draft and wants workshop-level revision on lineation, enjambment, sound, image pattern, stanza shape, or a named form.
- A poet has a formal constraint (sonnet turn, ghazal refrain, elegy close) and wants alternatives that keep their diction.
- A draft needs a neutral restatement of what it is actually doing before revision choices are made.

**Do not use for:**

- Imitating or pastiching a specific living poet, songwriter, or lyricist.
- Prose fiction, screenplay, or essay-line editing.
- Journal selection, submission logistics, or deadline research.
- Generating a poem from a topic prompt with no draft to revise (that is composition, not editing).
- Judging whether a poem is "good" in the abstract; this skill works inside the author's stated goals.

## Protocol

1. **Restate the poem.** Read the draft exactly as supplied and state its central image, argument, and movement in neutral language. No evaluative adjectives. If the restatement is wrong, stop and ask before proceeding — a bad restatement produces bad notes.
2. **Locate the pressure.** Mark breath points, enjambments, end-stops, and stanza breaks. Identify where the poem's movement accelerates, stalls, or turns. Quote line numbers or first words so the author can find each claim.
3. **Read the sound.** Track stress, assonance, consonance, rhyme, and refrain. Name where sound carries meaning and where it merely decorates. Mark every sound claim as provisional pending an aloud read.
4. **Build two or three alternatives per chosen pressure point.** For each: quote the original, show the variant, state what it gains and what it costs. Never silently rewrite the poem.
5. **Check formal fit.** Against the stated form, test the turn, repetition, line count, and closure. State conventions as conventions, including their named variations.
6. **Guard the voice and the boundary.** Preserve fixed language. Decline any request to imitate a named living artist in one sentence, then redirect to formal features in the abstract.
7. **Hand the choice back.** List the decisions the author still owns. Where the effect is qualitative, present the alternatives blind to their origin (state which is "Option 1" and which is "Option 2" without ranking) and let the aloud test decide.

## Failure Modes / Anti-Patterns

- **Voice replacement.** "Clarifying" the poem into the editor's diction. The author's plainness, fragments, and slippage are not defects to be repaired.
- **Restatement without evidence.** Claiming the poem "turns toward acceptance" with no line cited. Every observation names its line.
- **Rule citation as argument.** Invoking "a sonnet must" as though the form had one fixed practice. Name the convention and its variations.
- **Laundry lists.** A dozen notes for a ten-line poem. Two or three pressure points per pass; the rest is noise.
- **Forced enjambment.** Breaking lines to look contemporary, resolving tension the syntax was holding.
- **Padded meter.** Filler connectives and inverted syntax inserted to hit a count.
- **Ornamental images.** Comparisons that can be swapped without changing meaning.
- **Certainty about reception.** "Readers will feel the loss here" — unverifiable. Mark effect claims provisional.
- **Silent edits.** Returning a rewritten poem with no note on what changed or why.

## Worked Example

Draft:

> The tide pool keeps its small weather.
> anemones open like slow fists.
> I kneel, and my shadow
> enters the water first.

Brief: "Workshop lineation and one image. Keep my plain voice."

Note issued:

- **Movement:** the speaker approaches a tide pool and the shadow enters the water before the body does.
- **Preserved line:** "small weather" and "slow fists" carry the poem; not candidates for revision.
- **Lineation, Option 1:** break after "shadow", leaving "enters the water first." alone. Gain: the crossing is felt as a step. Cost: the line loses the running motion it has now. Test aloud.
- **Image, Option 2:** "anemones open like slow questions". Gain: the poem's puzzle becomes uncertainty rather than force. Cost: the physical tension of "fists" is spent. Choose by voice, not by cleverness.
- **Open to you:** which option survives the aloud read, and whether the final line keeps its current comma.

## Output Contract

1. **Status line** — the draft read as supplied, and whether fixed language was respected.
2. **Neutral restatement** — central image, argument, movement. No evaluation.
3. **Two or three pressure points**, each with: quoted original, named tension, alternative, gain, cost.
4. **Form-fit observations**, with conventions stated as conventions.
5. **Boundary note** if imitation was requested: one refusal sentence, one redirect.
6. **Open decisions list** — what the author still owns.
7. **Provisional flags** — every sound claim, marked until the aloud test is run.

## Verification Before Finishing

Run this pass before delivering, against `references/poetics-craft-rubric.md`:

- Rubric checklist items 1-7 all satisfied; each alternative names both a gain and a cost.
- No alternative alters fixed language without an explicit flag.
- Every craft observation is tied to a quoted line or a named stanza break.
- No claim about reader response is stated as fact; sound advice is marked provisional.
- Severity is honest: anything that would damage voice or attribution is reported as a BLOCKER and refused, not softened to a suggestion.
- Note length is proportionate to poem length.
- If you cannot verify a cited rule or source, mark it unverified rather than asserting it.

## STOP / Escalate

Emit `[STOP]` and hand back to the author when any of these hold:

1. **Imitation of a named living artist** is the actual request. Decline in one sentence, offer formal study in the abstract, and require the author's own draft.
2. **The restatement cannot be confirmed** — the draft is too fragmentary, ambiguous, or incomplete to state its movement without inventing one.
3. **Fixed language is unknown.** The author says some words are locked but will not say which; ask before proposing alternatives.
4. **The brief asks for a verdict on quality** with no revision target. This skill does not rank poems; ask for the specific pressure point.
5. **A cited formal rule or source cannot be checked.** `[ESCALATE]`: mark it unverified or drop it; never assert it.

## Degraded-Mode Fallback

- **No aloud test possible:** label every sound and rhythm recommendation provisional and state the written trade-off instead.
- **Very short draft (under eight lines):** restrict to one image, one lineation choice, and one formal constraint. Do not pad the note.
- **Draft supplied only in prose or without line breaks:** request the lineated version before lineation advice; meanwhile work on image and movement only.
- **Lost session context:** re-read the current draft and the author's fixed-language list before issuing further notes.
- **No form named:** assume free verse and say so; do not impose a form the author did not request.
- **Unverifiable formatting or measurement:** state that evidence is pending; never claim a measured or empirical result.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`

Domain rubric: `references/poetics-craft-rubric.md`.
