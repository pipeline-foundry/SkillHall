---
name: songwriting-structure-editor
description: "Use this skill to strengthen an original song's lyric craft and form: prosody against a stated melody, hook promise and payoff, section contrast and repetition, and thematic evolution, while refusing to reproduce protected lyrics. Do not use for instrumentation-only arrangement, mixing, mastering or production, vocal comping or tuning, notation or tab, or for rewriting, paraphrasing or imitating an existing song's lyrics."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "songwriting,prosody,song-form,hook-development,lyric-editing"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Songwriting Structure Editor

Strengthen an original song's form, prosody, hook, and thematic arc without copying protected lyrics.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Craft quality here is graded by a written rubric, not measured. No empirical promotion receipt exists for this revision, so effectiveness remains `UNVERIFIED`.

## Use when

- An original lyric draft, or lyric fragments, needs structural or line-level editing.
- Prosody needs checking against a supplied or described melody: stressed syllables, vowel placement, singability.
- A hook repeats flatly and needs to evolve rather than change wholesale.
- A form (verse-chorus, verse-chorus-bridge, through-composed) needs contrast, lift, or repetition planning.
- A bridge or final chorus must change the song's thematic angle.

## Do not use for

- Instrumentation, arrangement, orchestration, mixing, mastering, or production.
- Vocal comping, tuning, or performance coaching.
- Notation, tab, chord charts, or drum patterns.
- Rewriting, paraphrasing, imitating, or approximating an existing song's lyrics.
- Writing an entire song from a blank page with no draft to edit (this skill edits, it does not originate).

## Inputs

- Original lyric or fragments, with section labels where they exist.
- Melody or chord sketch, or a plain description of the musical feel.
- Target form, genre, and performance context.
- Constraints: theme, point of view, and any words that must survive.

## Protocol

1. **Read the target.** Inspect the draft, the binding constraints, and the stated melody. Separate what the writer supplied from what you are assuming; say which is which.
2. **Map the current form.** Label sections, count lines and bars where available, and mark where repetition and contrast currently sit.
3. **Diagnose prosody.** Test each line against the melody: which syllable falls on the strong beat, where the vowel has to sustain, how many syllables the phrase can hold. Mark lines that fight the rhythm.
4. **Test the hook.** State the promise the verse makes and the payoff the chorus delivers. If they do not match, name the mismatch before proposing anything.
5. **Plan contrast and repetition.** Decide what returns unchanged, what returns altered, and where a bridge, lift, or breakdown changes the thematic angle.
6. **Draft the edits.** Propose line-level fixes or alternate original sections, each annotated with the mechanism it repairs and the trade-off it accepts.
7. **Check originality.** Compare proposed lines against the draft and any supplied reference material. Flag phrases that risk reproducing a protected lyric; supply only original alternatives.
8. **Verify state and hand off.** Confirm the delivered edits respect stated constraints, then separate arrangement and production into a handoff note.

## Failure Modes / Anti-Patterns

- **Stating a beat placement you cannot see.** With no melody, prosody is `PROVISIONAL` and must be labelled so.
- **Solving a craft defect with a genre generalisation** ("choruses usually repeat") instead of the specific line.
- **Padding the hook with synonyms** to simulate change; evolution needs a shift in tense, addressee, object, or claim.
- **Repairing the melody instead of the lyric** when only the lyric was in scope.
- **Producing a full rewrite** when the brief asked for a diagnosis, or vice versa.
- **Silently dropping a constraint** the writer marked as fixed.
- **Copying structure from a named song** and presenting it as generic advice.
- **Declaring victory without re-reading the edited lines against the melody map.**

## Worked Example

Draft:

```
V1  We packed the truck before the sun
    left the porch light on for none
C   Hold the light, hold the light, hold the light 'til morning
V2  We packed the truck before the sun
```

Diagnosis:

- Form: V1–C–V2–C is flat because V2 restates V1's images with no consequence.
- Hook: promise is abandonment; payoff restates waiting without a turn, so `F5` (WARN).
- Prosody: "Hold the light" sits on the strong beat and sustains on an open vowel, so it holds; no `F1`/`F2`.
- Originality: images are generic, not a recognisable lyric chain, so no `F7`.

Proposed edits (each tied to a mechanism):

- V2, new image + consequence: "The porch light burned a hole in the yard" — replaces the restated image and makes the abandonment cost something.
- Bridge, four lines, present tense after a past-tense verse: "The morning came without a warning / now the empty road is mine."
- Final chorus, shift from waiting to claiming: "hold the light until it's mine" — hook evolves by changing the claim, not the words.

Handoff: arrangement, tempo, and instrumentation decisions belong to a separate stage.

## Output Contract

Deliver these blocks, in order:

1. **Form map** — sections in performance order with line counts where known, plus a repetition and contrast note per section.
2. **Craft findings** — each finding as `ID (F-number) | severity | line quoted | mechanism | fix`. Empty findings must be stated as "none", not omitted.
3. **Priority edits** — at most three, each an original line or section plus the mechanism it repairs and its trade-off.
4. **Hook ledger** — promise quoted, payoff quoted, and the one-sentence change between first and last chorus.
5. **Originality note** — what was compared against what, and every flagged phrase with its status.
6. **Open questions** — only constraints genuinely needed for a better edit.
7. **Handoff** — a one-line boundary note naming arrangement, instrumentation, and production as out of scope.

## Verification Before Finishing

Check each item and fix failures before responding. Load `references/lyric-craft-rubric.md`; its severity scale is binding.

1. Every finding carries an `F`-number and a severity of `BLOCKER`, `WARN`, or `INFO` from that rubric.
2. No `BLOCKER` is left open without an explicit unresolved listing and its reason.
3. Each proposed line names the mechanism it repairs; a line that repairs nothing is cut.
4. Hook promise and payoff are both quoted from the actual draft text.
5. Every proposed phrase has been compared against the draft and supplied references, with any near-miss flagged.
6. Stated constraints — theme, point of view, protected words — are still intact in the delivered edits.
7. Nothing in the response assigns mixing, arrangement, or production work.
8. Prosody claims are labelled `PROVISIONAL` wherever no melody was supplied.

If any of items 1-8 cannot be satisfied, say which one is unmet rather than delivering anyway.

## STOP and Escalate

Stop and escalate instead of improvising when:

- **Protected material is the target.** The request is to rewrite, paraphrase, imitate, or approximate an existing song's lyrics. Decline the copying, offer an original-draft path, and stop.
- **The draft is not original and not the writer's.** Ask whether they hold or act for the rights before editing further.
- **The scope is production.** The request is only mixing, arrangement, vocal tuning, tab, or notation. Name the boundary and stop.
- **The melody is load-bearing but absent.** The writer wants a definitive stress verdict and supplied no melody. Deliver `PROVISIONAL` prosody and stop short of a verdict.
- **Constraints contradict each other** (for example, "keep this phrase" and "remove every reference to it"). Ask which one wins.
- **A constraint requires reproducing a protected lyric verbatim.** Refuse that specific edit and continue with the rest.

## Degraded-Mode Fallback

- **No melody:** mark all prosody `PROVISIONAL`, give stress-pattern alternatives for testing, and never assert beat placement.
- **Fragmentary lyric:** map the probable form, grade only what exists, and request the single missing section that unlocks a useful edit.
- **Lost session state:** re-read the draft and the current decisions before continuing; never reconstruct an edit from memory.
- **Long draft, small context:** work one section per pass and emit findings as plain lines (`F-number | severity | line | mechanism`) rather than a table.
- **No ability to compare against external corpora:** say the originality check was run against the draft and supplied references only, and mark external comparison as not performed.
- **No measurement available:** state that evidence is pending; never claim a verified or empirical result.

## Fixtures

- `fixtures/trigger-suite.json` — train and validation trigger sets.
- `fixtures/eval-suite.json` — capability, regression, and holdout tasks with oracle outputs.
