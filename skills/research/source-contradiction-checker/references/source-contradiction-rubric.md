# Source Contradiction Rubric

Judgment rubric for deciding whether two or more sources genuinely contradict, how severe the
conflict is, and whether it may be adjudicated or must stay unresolved. Apply during the
Verification step and re-apply after any handoff.

## Severity scale

| Grade | Meaning | Required action |
|---|---|---|
| `BLOCKER` | The conflict invalidates a downstream claim, headline number, or decision. | Halt synthesis. Preserve both values verbatim. Emit `[UNRESOLVED]` or `[ESCALATE]`. Never blend. |
| `WARN` | Real divergence that changes interpretation but not every downstream use. | Report with dual citations and an explicit scope caveat. Flag affected sentences. |
| `INFO` | Surface difference that is fully explained by a stated scope, edition, or rounding rule. | Record once, mark explained, and stop tracking it. |

## BLOCKER conditions

1. Same entity, same attribute, same definition, same period, incompatible values or polarity.
2. A secondary source restates a primary figure that the primary does not contain.
3. A published percentage, growth rate, or ranking is computed across non-overlapping windows.
4. A negation conflict: one source asserts occurrence, the other asserts non-occurrence.
5. Any conflict that a downstream recommendation already treats as settled.

## WARN conditions

1. Identical label backed by different counting rules, denominators, or units.
2. Reporting windows that differ by less than a full period but are not equal.
3. Sources disagree on a date only in granularity (day vs month).
4. Multiple secondaries echo one upstream source, creating false corroboration.
5. Authority tiers differ and the weaker tier is the one being quoted.

## INFO conditions

1. Values reconcile after unit normalization (thousands vs millions, percent vs basis points).
2. Values differ only by rounding within the source's declared precision.
3. A later edition supersedes an earlier one and both are dated.
4. Figures cover disjoint subpopulations that sum to the same total.

## Failure modes

1. **Silent averaging** — reporting a midpoint that appears in no source.
2. **Winner picking** — adopting the more convenient value without stating authority grounds.
3. **Definition laundering** — comparing a metric to itself under a different definition.
4. **Window blending** — annualizing one figure and not the other.
5. **Circular corroboration** — counting three summaries of one primary as three sources.
6. **Polarity drift** — treating "no evidence of X" as "evidence of no X".
7. **Locator decay** — citing a page that no longer contains the quoted value.
8. **Scope inflation** — extending a subpopulation figure to the full population.

## Anti-patterns

- Presenting a single reconciled number without both raw values and their locators.
- Labelling a definition mismatch a contradiction, or a contradiction a definition mismatch.
- Declaring `RESOLVED` because the gap is small rather than because evidence closed it.
- Merging two citations into one row when the sources are genuinely independent.
- Dropping the losing value from the ledger after choosing a preferred source.

## Quality checklist

- [ ] Every conflict row cites two distinct source IDs with locators and verbatim values.
- [ ] Classification is one of the four allowed types; no invented category.
- [ ] Authority tier recorded for each source, primary distinguished from secondary.
- [ ] Reporting window and denominator recorded for every numeric claim.
- [ ] Unresolvable pairs carry `[UNRESOLVED]` rather than a forced verdict.
- [ ] No averaged, interpolated, or reconstructed value appears in the output.
- [ ] Circular echoes identified and excluded from the independent-source count.
- [ ] Each finding carries a severity grade from the scale above.

## Edge cases

- **Single source** — out of scope; route to single-document consistency review.
- **Truncated passage** — if the negation, unit, or date is cut off, mark `[UNCERTAIN]`, not a contradiction.
- **Undated source** — a conflict without a dated window cannot exceed `WARN`.
- **Corrections and errata** — a published erratum outranks the original article; cite both.
- **Derived versus reported** — a computed figure compared to a reported figure is a definition issue first.
- **Non-English sources** — quote the original, then translate; never cite only the translation.
- **Conflicting translations of one source** — one source, two renderings: not a multi-source contradiction.
