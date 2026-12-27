# Likeness Boundary Rubric

Per-rule grading standard for turning supplied permission terms into drawable guardrails.
Use with `SKILL.md`; every rule in the boundary sheet is graded here before delivery.

## 1. Severity Grading

- **BLOCKER** — the sheet cannot ship: an invented allowance, a missing source locator on a permission claim, a forbidden depiction stated only vaguely, a real person's likeness given an invented quote, or a concept approved that the terms exclude.
- **WARN** — ships only with an explicit owner note: a rule that is drawable but ambiguous at the edges (no size, crop, or clear-space number), a channel implied but not named, or an approved context with no concrete visual example.
- **INFO** — polish: ordering, table symmetry, or a suggestion to add a neighbouring edge case.

A sheet carrying any BLOCKER is delivered as a draft tagged `[UNRESOLVED]`, never as an approved brief.

## 2. Evidence Per Rule

Every Do and Avoid line carries: rule text, source locator (clause, page, or manual section), and scope (channel, territory, format, dates). A line missing its locator is `[UNVERIFIED]`; a line missing scope is a WARN. One locator may cover a family of rules only if the clause names them together.

## 3. Concrete Failure Modes

| ID | Failure | Grade | Fix |
| :-- | :-- | :-- | :-- |
| F1 | Invented allowance ("probably fine for TV") | BLOCKER | Delete the claim; route to the rights owner |
| F2 | Ratio/palette/clear-space stated as taste rather than a supplied number | BLOCKER | Quote the supplied value or tag `[UNVERIFIED]` |
| F3 | Forbidden list says "inappropriate contexts" with no instances | BLOCKER | Enumerate concrete scenes an artist could draw |
| F4 | Negative space left open — rival brands, alcohol, politics unnamed | WARN | Add the test explicitly, even if the term is silent |
| F5 | Approved context with no visual example artists can execute | WARN | One sentence of scene, prop, gesture, framing |
| F6 | Two documents disagree on dates/territory and only one survives | BLOCKER | Keep both visible, block sign-off |
| F7 | Placeholder text ("KEEP", "INSERT LOGO") reaching the artist | BLOCKER | Name the token or mark `[ASSUMED]` |
| F8 | Likeness used to imply endorsement or a quote nobody gave | BLOCKER | Remove; no fabricated testimonial is acceptable |

## 4. Anti-Patterns

- Restating the legal clause verbatim instead of translating it into a drawable instruction.
- A boundary sheet with only prohibitions and no approved contexts — artists then over-restrict and the concept dies.
- Inheriting "all media, worldwide, in perpetuity" from an unrelated template.
- Treating a verbal okay, email fragment, or stakeholder memory as written permission.
- Answering "is this legal?" instead of describing what the terms do and do not cover.
- Editing the likeness (proportions, age, skin tone, body build) to make a scene work.

## 5. Quality Checklist

- [ ] Every permission statement has a locator and a tag.
- [ ] Canonical look block states must-keep proportions, palette tokens, and lockups with numbers where supplied.
- [ ] Approved Contexts table gives setting, prop, gesture, framing per row.
- [ ] Forbidden Depictions covers the supplied exclusions plus the four default tests: rival/competitor adjacency, alcohol/tobacco/weapons, political or crisis framing, altered or synthetic face/voice.
- [ ] Each conflicting or missing term is visible, not silently resolved.
- [ ] Gray-zone section lists satire, body edits, news context, and synthetic media.
- [ ] Sign-off line names a role and a review stage.
- [ ] No sentence asserts legal clearance.

## 6. Edge Cases

- **Parody and satire** — describe the boundary the terms draw; the legal defence question is counsel's.
- **Image-only manuals** — record which tokens could not be measured, use descriptive placeholders tagged `[ASSUMED]`.
- **Minor or deceased talent** — stricter default; escalate for guardian or estate sign-off.
- **Brand-owned mascot vs real person** — mascots tolerate stylisation the face does not; state the difference.
- **Co-branding** — clear space and logo lockup rules apply to both marks, not just one.
- **Regional variants** — a permitted gesture in one market can be a prohibited symbol in another; keep them separate.
- **Derivative assets** — stickers, emoji, and 3D renders inherit the parent rules unless the terms say otherwise.

## 7. Gate Rule

Ship only when zero BLOCKERs remain, every BLOCKER was either resolved from a supplied artifact or escalated to a named owner, and the sheet states plainly that it is not a legal opinion.
