# Object Label Rubric — Museum Wall Text, Tombstones, and Captions

Severity grading used by the Verification section of `SKILL.md`.
**BLOCKER** = do not send to typesetter. **WARN** = fix before publication. **INFO** = editorial option.

## 1. Severity Table

| ID | Finding | Severity |
| :--- | :--- | :--- |
| B1 | Attribution qualifier dropped or upgraded (`circle of` -> `by`) | BLOCKER |
| B2 | Invented date, dimension, medium, accession ID, donor, or provenance episode | BLOCKER |
| B3 | Speculation presented as documented fact (artist intent, symbolism, biography) | BLOCKER |
| B4 | Label exceeds the stated hard word budget | BLOCKER |
| B5 | Record/note conflict silently resolved instead of escalated | BLOCKER |
| W1 | Body opens on historical context before anything a visitor can see | WARN |
| W2 | Approximated dimension restated from memory instead of the record | WARN |
| W3 | Unhedged motive verb (`wanted to prove`, `was protesting`) | WARN |
| W4 | Specialist jargon with no audience brief authorizing it | WARN |
| W5 | Superlative praise with no supplied evidence (`most celebrated`) | WARN |
| W6 | Tombstone field order shuffled away from house style | WARN |
| I1 | Secondary anecdote still within budget | INFO |
| I2 | Object-name capitalization differs from record | INFO |

## 2. Concrete Failure Modes

1. **Qualifier laundering.** Record reads `Workshop of X`; draft reads `X painted this`. The qualifier carries scholarly weight and must survive verbatim.
2. **Date sharpening.** `late 19th century` becomes `c. 1885`, or `c. 1780` becomes `1780`. A circa is a claim boundary, not a rounding pad.
3. **Dimension laundering.** `H. 34.2 cm` becomes `35 cm tall`; an unrecorded width is supplied "for completeness".
4. **Blank-field inflation.** Empty provenance becomes a "charming owner story"; missing dimensions become `approx.` numbers. Both are fabrications.
5. **Symbolism absolutism.** Visual association stated as historical meaning: `the dog represents marital fidelity`. Only a supplied, cited reading may be attributed, and then hedged.
6. **Credential padding.** Opening on `one of the most influential practitioners of her generation` uses budget on unverifiable praise while the object stays undescribed.
7. **Budget creep.** Body plus tombstone plus credit line runs over the hard cap because the editor counted narrative words only.
8. **Silent conflict resolution.** Draft says acquired 2023, credit line says 2024; the editor picks one without flagging the registrar question.

## 3. Anti-Patterns

- **The catalog dump.** Tombstone fields plus catalogue raisonne prose; no entry point for a 40-second reader.
- **The poem.** Evocative atmosphere with no material, date, or attribution anchor.
- **The lecture.** Two sentences of art-historical framing before the visitor learns what the object is.
- **The apology.** `Unfortunately little is known about...` consuming budget on absence instead of on the visible object.
- **The placeholder leak.** `[TBD]`, `XX cm`, `Artist Name` surviving into public copy.
- **The list of adjectives.** `striking, vibrant, masterful` stacked where one observable detail belongs.

## 4. Quality Checklist (verify in order)

1. Every tombstone field traces to a named record field; blanks omitted, never filled.
2. Attribution, date, and medium strings match the record character-for-character, including `attributed to`, `possibly`, `?`.
3. Body sentence one describes something visible: material behavior, scale, surface, or spatial relationship.
4. Each interpretation is framed as a reading (`invites`, `can be read as`, `frames`) not as recorded motive.
5. No numeric value absent from the record; omissions tagged `[SOURCE-MISSING]` in editor notes only.
6. Word count computed on tombstone + body and compared against the budget as stated.
7. Audience register matches the brief; jargon either cut or defined in-line.
8. Editor note lists preserved qualifiers, word count, omissions, and any escalated conflict.

## 5. Edge Cases

- **Budget under 35 words.** Tombstone plus one observable sentence; note the trade-off in editor notes.
- **Copied/after-work.** Keep `after`, `copy of`, `reproduction` qualifiers; never present as an original.
- **Unattributed/anonymous.** `Unknown maker` or `Unidentified artist` stays exactly as the record words it.
- **Living artist.** No biographical or market claims beyond supplied notes; omit unverified exhibition history.
- **Loan labels.** Lender credit is part of the tombstone, not optional body text.
- **Multilingual.** Object title and attribution untranslated; translated medium terms flagged for native-speaker review.
- **Contested provenance.** Present the record's wording only; ownership disputes are registrar decisions, not label copy.
- **Object with no accepted date.** `Date unknown` plus the record's widest bracket; never a century invented to read better.
