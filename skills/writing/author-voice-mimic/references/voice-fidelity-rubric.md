# Voice-Fidelity Rubric

Grading rubric for judging whether a draft genuinely matches an author's extracted
voice, and for judging whether the extracted fingerprint is trustworthy enough to
draft from. Apply per draft; grade every dimension before delivery.

## Contents

1. Severity scale
2. Blocking failure modes
3. Warning failure modes
4. Informational checks
5. Anti-patterns
6. Quality checklist
7. Edge cases

## 1. Severity scale

| Grade | Meaning | Action |
| --- | --- | --- |
| BLOCKER | Draft misrepresents the author or the source content | Do not deliver; revise or escalate |
| WARN | Draft drifts from the fingerprint in a visible way | Revise before delivery; note if kept |
| INFO | Observation worth recording | Record in the audit table; no change required |

## 2. BLOCKER conditions

- **Content drift.** Any claim, example, citation, qualification, or distinction not
  present in the target material appears in the draft. Voice imitation never licenses
  new content.
- **Fingerprint fabrication.** The draft claims a fingerprint dimension (e.g. "long
  nested follow-up clauses") the corpus does not support. Cite the corpus evidence or
  drop the dimension.
- **Corpus contamination.** More than one author's voice is pooled into one
  fingerprint, or the corpus is under ~1,500 words. Escalate with
  `[INSUFFICIENT-CORPUS]` instead of averaging.
- **Synthetic counter-voice.** The draft slides into a generic assistant register
  ("delve", "tapestry", "it is important to note", "not merely X, but Y") that the
  corpus never uses.
- **Silent argument alteration.** A source claim is softened, strengthened, or
  reordered without an explicit flag.

## 3. WARN conditions

- **Rhythm flattening.** Sentence-length variance collapses toward a uniform
  mid-length cadence where the corpus shows short/long alternation.
- **Register slippage.** Vocabulary density drops toward plain paraphrase, or climbs
  into vocabulary the author never uses.
- **Punctuation erasure.** Em-dash, semicolon, colon, or parenthesis habits present in
  the corpus vanish from the draft.
- **Seam visibility.** A reader can locate the join between original and drafted text
  from style alone.
- **Symmetry tax.** Neat three-item lists or balanced parallel structures appear where
  the author writes asymmetric paragraphs.
- **Hedging inflation.** Qualifiers ("arguably", "to some extent") accumulate beyond
  corpus rates.

## 4. INFO checks

- Paragraph density matches corpus (sentences per paragraph, mean paragraph length).
- Person and tense consistency with the corpus sample.
- Quote marks and emphasis conventions preserved.
- Flagged ambiguities tagged `[AUTHOR-NOTE: clarify X]` in place.

## 5. Anti-patterns

- Declaring `[MATCH]` on every row without citing a corpus example.
- Copying corpus sentences verbatim instead of matching their architecture.
- Sanitizing blunt or asymmetric phrasing because it reads awkward.
- Adding topic sentences or summary wrap-ups the author never wrote.
- Rewriting to the model's default style and calling the result "the author's voice".
- Fixing a source-level argument problem inside a voice pass.

## 6. Quality checklist

- [ ] Every output row of the audit table cites a dimension and its corpus evidence.
- [ ] Source claims, order, and emphasis survive unchanged.
- [ ] Banned assistant phrasing absent unless present in the corpus.
- [ ] Sentence-length distribution within a plausible band of the corpus sample.
- [ ] Punctuation habits reproduced, not neutralized.
- [ ] Any ambiguity flagged rather than silently resolved.
- [ ] Draft reads as continuous prose when spliced into the manuscript.

## 7. Edge cases

- **Corpus under ~1,500 words or mixed authorship:** escalate, do not draft.
- **Target notes ambiguous or missing a logical link:** flag and halt that passage.
- **Author's style includes deliberate fragments, slang, or errors:** preserve them;
  they are signature, not defects.
- **Technical passages needing new citations:** stop; citations belong to a separate
  verification pass.
- **Translation or heavy paraphrase source:** treat cadence as unreliable evidence and
  say so in the audit table.
