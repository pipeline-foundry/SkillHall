# Visual Canon Packet — Fidelity Rubric

Judgment rubric for grading a compressed visual canon packet. Used at verification time, not as a
substitute for the source art bible. Every finding names the packet line and the source locator.

## Severity scale

| Grade | Meaning | Consequence |
|---|---|---|
| BLOCKER | A binding value was altered, rounded, blended, invented, or dropped | Do not ship the packet; fix or escalate |
| WARN | A binding value survived but its provenance or scope is ambiguous | Ship only with a written caveat |
| INFO | Presentation, ordering, or redundancy issue with no canon risk | Optional polish |

## BLOCKER failure modes

1. **Silent rounding.** `1:2.75` becomes `about 1:3`; `3px` becomes `3-ish`; `17.5 deg` becomes `18 deg`.
2. **Color approximation.** A hex such as `#B91C1C` is restated as "dark red" or re-derived as a new hex.
3. **Amendment blending.** An amendment value and the superseded bible value both appear, or the newer
   value is merged into the older hex/ratio instead of replacing it.
4. **Taboo loss.** A hard taboo (forbidden color, anachronism, silhouette break, non-canon symbol) is
   dropped because it was short, awkward, or redundant-looking.
5. **Invented canon.** A gap in a thin bible is filled with a plausible-but-unsourced hex, ratio, or motif.
6. **Unmarked inference.** Vendor email or chat chatter is promoted to canon without a signed amendment.
7. **Scope bleed.** Off-scope sections (spin-off eras, unused factions, alternate costumes) inflate the
   packet and push binding values past the budget.
8. **Silent truncation.** The packet is cut mid-invariant so a value appears without its unit or role.

## WARN failure modes

- A retained value has no source locator (section id, page, or amendment id).
- Two bible sections disagree and the packet picks one without flagging `[UNRESOLVED]`.
- An amendment is applied but the superseded value is not recorded, so reviewers cannot audit the change.
- The budget figure is reported without its method (character estimate vs. measured word count).
- Optional-tier material is dropped without a pointer back to the source section.

## INFO failure modes

- Invariants ordered by bible sequence rather than by production relevance.
- Redundant rationale sentences that repeat the invariant instead of justifying it.
- Palette entries not grouped by named role.

## Anti-patterns

- **Summary-first compression.** Rewriting the bible in flowing prose, then hunting for lost hexes.
  Correct order is the inverse: extract verbatim canon first, then cut everything else.
- **Budget-as-permission.** Treating the token cap as a license to soften precision.
- **Politeness rounding.** "Approximately" applied to any measurable value to make the packet sound natural.
- **Locator theater.** Citing a section id that does not actually contain the value cited.
- **Taboo restatement.** Converting "no pure white #FFFFFF highlights" into "avoid overly bright highlights",
  which no downstream artist can test against.
- **Amendment laundering.** Adding a teammate's "maybe brighter" suggestion as if approved.

## Quality checklist

- [ ] Every hex, ratio, unit, and motif appears verbatim, character for character.
- [ ] Every retained invariant carries a source locator.
- [ ] Every hard taboo is stated as a testable prohibition with exact forbidden value or form.
- [ ] Amendment precedence is explicit: newer value stated, superseded value recorded as superseded.
- [ ] Contract-level values keep their unit (`3px exterior / 1px interior`) and their named role.
- [ ] Packet size measured, method named, and compared to the stated budget.
- [ ] Deferred material has a pointer back to its source section, not a silent deletion.
- [ ] Unresolved conflicts are tagged `[UNRESOLVED]` and assigned a named decision owner.

## Edge cases

- **Bible is image-only.** Record observable notes as `[ASSUMED]`; never promote them to binding values.
  Request hex and measurement exports before any packet is treated as canonical.
- **Budget below the invariant floor.** Emit the invariant-only packet, tag `OVER_BUDGET_CORE`, and escalate
  the budget rather than the canon.
- **Amendment after the bible version.** Amendment wins inside its stated scope only; outside that scope the
  bible value stands.
- **Two taboos collide in one shot scope.** Do not silently pick a winner; escalate with both locators.
- **Same hex, different role.** `#2B2622` as `bark` and as `gunmetal` are distinct bindings; never merge them.
- **Approximate source language.** "Roughly a seventh of height" must be flagged as non-canonical prose until
  someone supplies a measured ratio; do not quietly convert it to `1:7`.

## Grading discipline

A packet with any BLOCKER finding is not deliverable regardless of how many WARN or INFO items it avoids.
Score only what the packet text proves. Unproven claims are reported as absent, never inferred from intent.
