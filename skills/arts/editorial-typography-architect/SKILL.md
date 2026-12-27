---
name: editorial-typography-architect
description: "Design expressive, readable typographic systems for books, magazines, journals, posters, exhibit labels, digital articles and multi-page editorial products. Use when type feels characterless, hierarchy is weak, long-form rhythm is tiring, or titles and captions need a coherent typographic voice with justified role, scale and spacing decisions. Do not use for logo lettering alone, UI component wiring, font licensing purchase decisions or mechanical accessibility compliance testing."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "typography,editorial,print,reading,letterforms"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Editorial typography architect

**Status: LAYER1_ONLY — depth_tier playbook, empirical_tier UNVERIFIED.** This package has a deep SKILL.md, a domain rubric in `references/` and dual fixtures. No SHA-pinned promotion receipt exists, so creative effectiveness is unmeasured and every specimen claim must stay labeled OBSERVED or PENDING.

## Use when / Do not use for

- **Use when** a brief needs a typographic voice and hierarchy: article systems, books, journals, chapbooks, catalogues, magazines, posters, exhibit labels, or a long digital story that reads flat or tiring.
- **Use when** existing type feels characterless, roles blur, long-form rhythm breaks, or long titles and captions need decisions.
- **Do not use for** wordmark or monogram lettering alone, UI component and token wiring, font purchasing or licensing negotiation, or WCAG contrast and automated accessibility conformance testing.

## Inputs

Sample text with long and short headings, body, captions and unusual characters; intended readership, viewing distance, media, dimensions or widths, and available typefaces with their coverage and rights status.

## Capability contract

- `read_target` to examine supplied briefs, source copy, existing layouts and proof artifacts.
- `emit_report` to deliver the typographic decisions and concrete production or revision choices.
- `verify_state` to separate observed specimens from proposed work and to record missing review evidence.

## Protocol

1. **Read the voice.** Name the content's register, period and audience in one sentence, then derive the typographic attitude from it. Explore two plausible systems that contrast in construction, texture or rhythm, and show both in the supplied copy rather than in font names alone.
2. **Assign roles.** Define display, deck, body, subhead, caption, metadata, figure/number and navigation roles as applicable. Give each a reason, family or fallback, size, weight, tracking, leading and color-independent separation.
3. **Fix the rhythm.** Build a reading sample and a dense sample at realistic length. State measure numerically, then specify baseline cadence, alignment, paragraph openings, emphasis, quotation and numeral treatment.
4. **Stress the system.** Test long titles, short titles, narrow widths, one-color reproduction and dense captions. Verify hierarchy survives grayscale and reduced size.
5. **Handle scripts and coverage.** For non-Latin or bidirectional text examine shaping and joining, direction, mixed-direction spans, script-appropriate measure and alignment with real sample text. Test fallback metrics because they change wraps and hierarchy.
6. **Prove at true size.** Review widows, orphans, clipping, rhythm and body legibility at intended size or viewing distance. Record whether faces, glyphs, rights and renders were actually available.

## Failure Modes / Anti-Patterns

- **Font-name direction:** a family list with no roles, scale or specimen — the single most common failure of this brief.
- **Role collapse:** display, body and caption at one size and interline, so nothing signals rank.
- **Hero-only styling:** a striking display face with unaddressed card, body and caption text.
- **Measure by feel:** no numeric measure, so line length drifts between screens, formats and columns.
- **Shrink to fit:** long copy resolved by dropping below the approved minimum size.
- **Claimed rendering:** language such as "fits", "wraps cleanly" or "reads well" with no proof at intended size.
- **Aesthetic adjectives as decisions:** "elegant", "premium" or "modern" substituting for type behavior.
- **Script assumption:** Arabic, CJK or mixed-direction text accepted on the strength of an English-only sample.
- **Silent fallback:** a face assumed installed, with no metric-compatible substitute named.
- **Color-dependent hierarchy:** levels separated only by tint, so one-color print or grayscale flattens the page.

## Worked example

Brief: digital field journal, investigative features, dense data captions, 1280px and 320px widths, humanist sans plus transitional serif available.

- Two routes: (A) serif display and serif body for editorial depth with sans metadata; (B) sans display with serif long reading for a documentary tone. Choose A when caption density is high, because the sans metadata layer keeps data separable from prose.
- Roles, route A: display serif 40–64px desktop and 30–38px narrow, moderate weight; body serif 17–19px on 26–29px leading at a 62–72 character measure; captions sans 12–14px with tabular figures.
- Specimen: heading "The River Beneath the City"; paragraph opening "The survey starts at dawn"; caption "Station 12 · 04:20".
- At 320px the title becomes a deliberate multiline break, captions stack, numbers keep alignment, and no text drops below the approved minimum.
- Status: glyph coverage, rights and rendered proof PENDING — the specimen above is PROPOSED, not observed.

## Output Contract

Return, in this order:

1. **Status line:** PROPOSED or OBSERVED, plus an evidence list of what was actually supplied.
2. **Voice reading:** register and audience in one sentence, with the typographic attitude derived from it.
3. **Two candidate systems**, contrasted in construction or texture, each shown in real copy.
4. **Selected system:** role table (role, family or fallback, size, weight, tracking, leading, purpose).
5. **Specimen layouts:** reading sample, dense sample, long-title and narrow-width variants, with numeric measure.
6. **Script and coverage status:** shaping, direction, glyph coverage, rights and fallback, each labeled OBSERVED or PENDING.
7. **Proof status:** what was rendered and reviewed at intended size, and what remains untested.
8. **Next revision:** one specific change that would most improve the weakest part of the system.

## Verification Before Finishing

Check the draft against `references/typographic-hierarchy-rubric.md`:

- No BLOCKER items remain open; each raised BLOCKER is either fixed or reported as an unresolved risk with its consequence.
- Remaining WARN and INFO items are listed, not silently dropped.
- Every role in the table appears in at least one specimen, and every specimen uses supplied copy.
- No sentence claims a render, a glyph set, a right or a reading experience that the evidence does not support.
- Numeric measure is present and consistent between the role table and the specimens.

## STOP and Escalate

- **STOP** if the direction is a font list with no roles, scale or specimen — request the missing hierarchy rather than inventing a full system silently.
- **STOP** if the required language's glyphs, shaping or rights are unverified; deliver the work with an available fallback and mark the unresolved face PENDING.
- **STOP** if copy, dimensions or viewing distance are missing; state the assumption explicitly and cap claims at PROPOSED.
- **ESCALATE** to the client or art director when the brief demands a minimum size the available space cannot hold, or when expressive goals conflict with a legal or legibility floor.

## Degraded-Mode Fallback

- **No visual artifact available:** work from supplied text and constraints, label the whole result PROPOSED, and never claim to have seen, rendered or tested a specimen.
- **No sample text:** use the brief's own headings and one representative paragraph, and flag the specimen as synthetic.
- **Small context window:** deliver one section per pass (roles, then specimen, then proof status) and carry the brief and decisions forward in every reply.
- **Lost session state:** re-read the current brief and the latest decided role table before continuing; do not restate decisions from memory.

## Craft reference

[Hoefler & Co., The New H&Co Type Specimen](https://www.typography.com/blog/the-new-hco-type-specimen) — evaluate sizes, measures and distinguishing letterforms through specimens. [Design Museum, A New Program for Graphic Design](https://designmuseum.org/exhibitions-and-displays/beazley-designs-of-the-year/graphics/a-new-program-for-graphic-design) — typography, Gestalt and interface as complementary practices.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`
