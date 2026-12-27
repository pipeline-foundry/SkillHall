# Manuscript Structure and Typography Rubric

Domain rubric for `structure-style-linter`. It grades **form only**: heading
hierarchy, blockquote markers, cross-reference anchors, internal footnote
syntax, and glossary entry shape. Never argument, prose quality, or citations.

## Severity Model

| Severity | Meaning | Effect on verdict |
| :--- | :--- | :--- |
| `BLOCKER` | Manuscript cannot be published or navigated as-is: broken anchor, skipped heading level, footnote rendering as literal text, glossary entry with no term/definition separation. | Verdict `FAIL`. Fix, or record the author's explicit deferral. |
| `WARN` | Uniform and renderable, but drifts from the declared or dominant house style. | Verdict `PASS-WITH-WARNINGS`. Report every instance with location. |
| `INFO` | A defensible, consistent style choice, recorded so it is not "fixed" later. | No action; keep it in the report. |

One finding per distinct defect. Cite location (`line N` or `§Heading`) and the
literal offending text. Never escalate `INFO` to `BLOCKER` for emphasis.

## 1. Heading Hierarchy

- `BLOCKER`: skipped level (H1 -> H3); no H1 in a single-file manuscript; two
  competing H1 document titles.
- `WARN`: capitalization or terminator drift (`## Method` beside `## Method.`);
  partial numbering (`2.` with no `1.`).
- Numbered chapter files restart at H1 per file — do not flag the restart, only
  skipped levels inside one file.

## 2. Blockquote Typography (`WARN`)

- Canonical default: one space after the marker, `> Quote`.
- Flag `>Quote`, `>>Quote` without nesting cause, and trailing space after text.
- Admonition or pull-quote usage is fine; *mixed* usage across chapters is the
  defect. Attribution lines (`> — Author`) must match the quote's marker form.

## 3. Cross-Reference Anchors

- `BLOCKER`: `[text](#anchor)` whose target heading does not exist; navigation
  fails silently when rendered.
- Anchor rules are GitHub's: lowercase, spaces to hyphens, punctuation dropped,
  numerals kept.
- `BLOCKER`: relative link that escapes the manuscript root.
- `WARN`: hand-written anchors that will not survive retitling.

## 4. Footnote Format (internal notes only)

- Shape: `[^1]` in text, `[^1]: text` at the bottom.
- `BLOCKER`: definition missing the colon-space separator; reference with no
  definition; definition never referenced; non-monotonic order in reading order.
- `WARN`: per-chapter numbering restart — allowed, but one convention per
  manuscript.
- Bibliographic footnotes are out of scope; defer to the citation auditor.

## 5. Glossary Entries

- Canonical default: `**Term**: definition.` — bold term, colon, single space,
  definition, terminal period.
- `BLOCKER`: no term/definition separator (`Entropy - a measure`); same term
  defined twice with different definitions; canonical term spelled differently
  than in body text.
- `WARN`: delimiter drift (`-` vs `:` vs `—`); one chapter alphabetical and
  another ordered by appearance; ad-hoc glossary spelling drift.

## 6. Typographic Uniformity (`WARN`)

- Consistent emphasis delimiters (`*` vs `_`); code always in backticks.
- No smart-quote/straight-quote mix inside one manuscript.
- Single trailing blank line at EOF; no tab indentation.

## Anti-Patterns

- Renormalizing prose, argument, or wording "while linting".
- A defect with no location or no literal offending text.
- Rewriting the file silently instead of delivering findings plus a diff.
- A clean report on a small sample; all five categories appear regardless.
- Inventing a house style — tag `[DEFAULT-STYLE]` and name the defaults used.

## Quality Checklist

- [ ] All five categories reported, `OK` included.
- [ ] Every finding has severity, location, offending text, and fix.
- [ ] Summary counts equal the number of listed findings.
- [ ] No claim about argument, prose quality, or external citations.
- [ ] Style mode declared (`[DEFAULT-STYLE]` or the guide's name).

## Edge Cases

- **Irreconcilable markup** (two competing heading schemes in one file): stop and
  escalate; never pick a winner.
- **Generated or synced chapters**: lint, but tag `[GENERATED-SOURCE]` so fixes
  go upstream.
- **Anchor-only documents** (a TOC file): anchors are the entire value — grade
  them `BLOCKER` without exception.
- **Non-Markdown input** (HTML, DOCX, plain text): stop and ask for Markdown.
