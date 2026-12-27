# Typographic hierarchy and reading-rhythm rubric

Scope: judging a proposed or existing editorial type system — book, magazine, journal, poster, exhibit label or long digital article. Use alongside the SKILL.md protocol and Output Contract. Grades apply to the artifact, not to personal taste.

## Severity model

| Grade | Meaning | Consequence |
| :--- | :--- | :--- |
| BLOCKER | The system cannot be read or produced as briefed: hierarchy collapses, text is unverified at real size, or a rights/coverage claim is unproven. | Withhold approval; name the failed role and the smallest fix. |
| WARN | Readable but materially degrades voice, rhythm or production robustness. | Ship-blocking for a client deliverable until resolved or explicitly accepted. |
| INFO | Refinement opportunity with no reader harm. | Note, do not block. |

## BLOCKER failure modes

1. **Font-name direction.** The proposal is a family list with no role assignment, scale, tracking, leading or specimen in real copy.
2. **Role collapse.** Display, body and caption share one size/weight/interline, so a reader cannot separate headline from furniture at a glance.
3. **Measure out of range.** Body lines exceed roughly 90 characters or fall under roughly 35 at the stated width, causing neck-turn or rag churn.
4. **Render claim without a render.** Output says the layout "reads well", "fits" or "wraps cleanly" when no proof exists at intended size.
5. **Minimum-size breach.** Long copy is resolved by shrinking type below the approved minimum instead of expanding area, cutting copy or continuing.
6. **Script blindness.** Non-Latin or bidirectional text is specified without shaping, direction, line-break and mixed-direction handling.
7. **Measurement-only proof.** A ratio, grid or modular scale is offered as evidence of quality with no reading sample.
8. **Unlabeled status.** Observed proof, proposed layout and unverified licensing are mixed in one voice, so the client cannot tell what was seen.

## WARN failure modes

1. **Single-voice register.** Every text role uses one family and one texture, so editorial voice is indistinguishable from a settings default.
2. **Hierarchy by color or rule only.** Levels are separated by tints or boxes that vanish in one-color print, low vision or grayscale.
3. **Even spacing.** Leading is uniform for all roles, producing either tight display or airy captions with no rhythm change.
4. **Pairing without contrast.** Two families share skeleton and texture, so the pairing reads as one family set badly.
5. **Caption/figure drift.** Captions, credits, notes and figure numbers sit at body scale and are mistaken for text.
6. **Baseline neglect.** Multi-column or facing-page text has no shared baseline, so lines drift across a spread.
7. **Fallback silence.** A desired face is assumed available; no metric-compatible fallback, glyph check or alternative is named.
8. **Orphan and widow blindness.** No wrap test on long headings or short paragraphs at the target width.

## Concrete anti-patterns

- Presenting "elegant", "modern" or "premium" as a design decision with no type behavior attached.
- Quoting a modular scale as the whole system without showing where lines break and paragraphs open.
- Justifying a pairing with historical period alone while their optical sizes and x-heights fight at body size.
- Setting long titles in one line at every breakpoint, then claiming narrow layouts are handled.
- Specifying letterspaced all-caps captions for long explanatory copy.
- Treating tabular figures as decorative rather than a data-alignment requirement.

## Quality checklist

- [ ] Two materially contrasting approaches, each shown in supplied copy, with a stated reason for the chosen one.
- [ ] Every role has family or fallback, size, weight, tracking, leading, color-independent separation and a purpose.
- [ ] Reading sample plus dense sample at true line length; measure stated numerically.
- [ ] Hierarchy survives grayscale, small size and narrow width without relying on hue.
- [ ] Long title, short title and dense caption variants tested for clipping, orphans and widows.
- [ ] Glyph coverage, licensing status and fallback metrics labeled OBSERVED or PENDING.
- [ ] Non-Latin and mixed-direction text, when present, handled with script-appropriate measure and alignment.

## Edge cases

- **Poetry and verse:** lineation is meaning; never reflow lines to fit a measure. Hanging indents and stanza rhythm outrank even spacing.
- **Bilingual and RTL:** measure, leading and alignment are per script; mirrored layout is not a substitute for shaping review.
- **Wayfinding and exhibit labels:** viewing distance sets minimum size; long descriptions expand the panel rather than shrink text.
- **Data-dense captions:** figure alignment, tabular figures and decimal alignment matter more than expressive display choices.
- **Display-only briefs (poster, cover):** hierarchy may be compressed, but a stated reading order and one-level fallback are still mandatory.
- **Small or degraded proof conditions:** when only a description exists, cap quality claims at PROPOSED and mark specimen review PENDING.
