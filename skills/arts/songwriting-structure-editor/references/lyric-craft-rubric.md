# Lyric Craft Rubric (Songwriting Structure Editor)

Scoring guide for an **original** song draft. This rubric grades lyric craft only: prosody against the stated melody, singability, hook promise and payoff, and originality risk. Section-form observation stays advisory prose and is not graded here.

Load this file when you are about to deliver line-level edits, alternate sections, or a prosody diagnosis.

## Severity scale

| Grade | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | The line cannot be sung against the supplied melody, the output risks reproducing a protected lyric, or a hook is promised and never paid off. | Fix before delivering. Never ship a response with an open BLOCKER. |
| **WARN** | The line is singable but weakened: default stress lands on the wrong syllable, the hook does not change, or the image is vaguer than the material allows. | Fix it, or state the exact trade-off the writer is accepting. |
| **INFO** | Preference-level: alternative vowel colour, optional tightening, tone note. | Mention once. Do not rewrite the line for an INFO. |

Grading rules:

1. Grade the line, never the writer.
2. One finding per defect; do not stack severity for one cause.
3. Name the mechanism (stress, vowel, syllable count, payoff) so the fix is testable.
4. INFO never justifies an unrequested rewrite.

## Failure modes

| ID | Failure mode | Concrete test | Grade |
| :--- | :--- | :--- | :--- |
| F1 | Stress collision | The word carrying the line's meaning sits on a weak beat or an unstressed slot of the phrase. | WARN; BLOCKER when the displaced word is the hook. |
| F2 | Vowel trap | A closed vowel (/i/, /u/) held on the highest or longest note; open vowels burned on passing sixteenths. | WARN |
| F3 | Syllable overshoot | The line needs more syllables than the melodic phrase holds and can only survive by rushing. | BLOCKER |
| F4 | Hook promise unpaid | A verse question, object, or claim that the chorus never answers or transforms. | BLOCKER |
| F5 | Hook non-evolution | The last chorus repeats the first verbatim with no shift in tense, addressee, or claim. | WARN |
| F6 | Dead repetition | A phrase returns a third time with no added pressure, so repetition reads as filler. | WARN |
| F7 | Protected-lyric proximity | A line, image cluster, or phrasing chain tracks a known song closely enough to be recognisable. | BLOCKER |
| F8 | Paraphrase substitution | Synonymous rewriting of an existing song offered in place of original writing. | BLOCKER |
| F9 | Point-of-view drift | Speaker, addressee, or tense shifts with no deliberate turn intended. | WARN |
| F10 | Rhyme-driven filler | A line exists only to close a rhyme and adds no image and no action. | WARN |
| F11 | Abstract padding | An emotion is named ("sad", "free", "lost") where no concrete object or action carries it. | INFO; WARN when it carries the hook |
| F12 | Declarative hook | The hook states what the song feels instead of doing something to a listener. | INFO |

## Anti-patterns

- **Voice replacement over voice repair.** Swapping the writer's plain diction for more literary synonyms when the plain word sings better.
- **Borrowed rescue.** Patching a weak line with a stronger line remembered from another song.
- **Category confusion.** Treating a prosody problem as a meaning problem, or the reverse. Always name which one is broken.
- **Shotgun options.** Five alternate choruses instead of one targeted fix with its trade-off stated.
- **Invented melody.** Justifying a stress pattern against a melody the writer never supplied.
- **Silent scope creep.** Editing arrangement, instrumentation, or mix decisions inside a lyric pass.
- **Erasure by polish.** Producing a technically clean lyric that has lost the draft's specific images.

## Quality checklist (run before delivering)

1. Every BLOCKER in the draft is either fixed or explicitly listed as unresolved with its reason.
2. Each proposed line is annotated with the mechanism it fixes (stress, vowel, syllable count, payoff).
3. The hook's promise and payoff are quoted side by side, not just asserted.
4. The final chorus differs from the first in a way you can name in one sentence.
5. No proposed phrase reuses a recognisable lyric chain; any near-miss is flagged to the writer.
6. The writer's point of view, diction, and recurring images survive the edit.
7. Nothing in the response assigns mixing, arrangement, or production work.

## Edge cases

- **No melody supplied:** mark prosody `PROVISIONAL`, offer a stress-pattern alternative, and never assert a beat placement you cannot see.
- **Melody supplied as a described feel** ("lilting triplets"): state the assumed beat grid in one line, then grade against it.
- **Fragmentary draft** (hook only, or two lines): grade what exists, and request only the missing section needed for a useful answer.
- **Two lines equally singable:** prefer the one whose image is more specific; report the tie as INFO, not a verdict.
- **Writer insists on a phrase you flagged:** keep the recording, note the risk once, and stop arguing.
- **Non-English or mixed-language lyric:** grade stress and syllable behaviour from the writer's own description of the language rhythm rather than applying English defaults.
- **Spoken or rap delivery:** replace beat-stress grading with phrase-length and breathing-point grading.
