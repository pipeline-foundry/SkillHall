# Comic Script Panel Rubric

Severity grading, failure modes, and edge cases for judging a panel script before it reaches an artist or letterer.

**Severity scale**
- **BLOCKER** - the page cannot be drawn or lettered as written, or the script contradicts its own brief. Must be fixed before the script is delivered.
- **WARN** - readable and drawable, but the page will cost the artist a redraw, or the reader a beat of comprehension. Fix unless a stated reason justifies it.
- **INFO** - craft note that improves the page without being wrong today. Report, do not block.

## BLOCKER findings

| ID | Finding | Evidence to cite |
| :--- | :--- | :--- |
| B1 | Panel action states interior state that no drawing can show ("she remembers", "he decides", "the room feels watched"). | Exact panel id plus the sentence. |
| B2 | Balloon exceeds 35 words, or total words in a panel cannot physically fit the panel size at readable type. | Panel id, balloon text, counted words. |
| B3 | More than 3 balloons in one panel, or more than 2 in a small panel. | Panel id and balloon count. |
| B4 | Reveal panel is not the bottom panel of the verso page that precedes its payoff. | Page and panel id, plus the payoff panel id. |
| B5 | Header totals disagree with body totals (pages, panels per page, beat count). | Header figure vs. counted figure. |
| B6 | A mandatory beat is missing with no overflow note and no escalation line. | Beat id from the source and the panels that replaced it. |
| B7 | Speaker is unattributed (no uppercase name, no clear holder) where 2+ characters share the panel. | Panel id and the ambiguous line. |
| B8 | Silent page contains improvised narration or the letterer is not told "zero balloons". | Page id. |

## WARN findings

| ID | Finding | Evidence to cite |
| :--- | :--- | :--- |
| W1 | Balloon between 26 and 35 words without a stated split attempt. | Panel id, word count. |
| W2 | Two adjacent panels repeat shot size and screen direction with no reason given. | Both panel ids. |
| W3 | Caption explains what the art already shows (redundant narration). | Caption text and the panel it duplicates. |
| W4 | Splash or 2-3 panel page used for ordinary action. | Page id and the beat it covers. |
| W5 | Multiple locations compressed into one panel, breaking causal geography. | Panel id and the collapsed locations. |
| W6 | Screen text, phone UI, or signage used without an `INSERT` or `CLOSE-UP` framing note. | Panel id. |
| W7 | Parenthetical delivery notes longer than a short adverb, or stacked. | Panel id and the note. |
| W8 | Beat appears on page but the header beat map omits it (traceability gap). | Beat id. |

## INFO findings

| ID | Finding |
| :--- | :--- |
| I1 | Flow role tags are absent; the page still reads, but audit is harder. |
| I2 | Establishing panel arrives later than the reader needs it. |
| I3 | Consistent SFX vocabulary suggested where none exists yet. |
| I4 | Panel density drifts from the page target by one panel repeatedly. |

## Anti-patterns worth naming in a review

1. **Camera blindness** - prose psychology smuggled into action lines.
2. **Balloon wall** - one character delivers a paragraph; art disappears.
3. **Reveal waste** - the strongest image lands where the page turn does not amplify it.
4. **Twin framing** - two identical medium shots in a row; the sequence stops moving.
5. **Orphan caption** - narration that duplicates the drawing.
6. **Splash inflation** - spectacle spent on beats that needed clarity, not size.
7. **Compressed geography** - three districts in one panel; the chase loses its distance.
8. **Unattributed crowd** - four villains share a panel and no one knows who spoke.

## Quality checklist (run in order, report each)

1. Every panel passes the "can a camera photograph this sentence" test.
2. All interiority is converted to `CAPTION`, flashback, or visible behaviour.
3. Every balloon is counted; 0 over 35 words; over-25 cases are split or justified.
4. Balloon-per-panel limits hold on every page, small and large panels alike.
5. Reveal is the bottom panel of the verso page, and the next page pays it off.
6. No adjacent framing repeats without a stated reason.
7. Header totals equal body totals; beat map covers every source beat.
8. `[ASSUMED]` and `[UNRESOLVED]` tags appear in both the body and the report.

## Edge cases

- **Silent pages:** zero balloons is a legitimate, explicit choice; never pad with narration. SFX <= 3 words allowed.
- **Non-English or mixed-language dialogue:** budget words per balloon, not characters; flag letterer fit risk for CJK or dense scripts.
- **Verse or song text:** treat as `CAPTION` or ballon lettering and budget it as dialogue, not as free text.
- **Digital-first infinite canvas:** treat the scroll break as the page turn and place the reveal there.
- **Manga-style right-to-left reading:** mirror panel order expectations and say so in the header format note.
- **Fixed advertising page:** the reveal may be forced earlier; escalate rather than silently rewriting the brief.
- **Cited or quoted real material:** keep it verbatim inside the budget or escalate the condensation to the author.
- **Beats that will not fit:** report the honest minimum panel count instead of faking density.