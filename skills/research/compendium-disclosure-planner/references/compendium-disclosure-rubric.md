# Compendium Disclosure Rubric

Domain rubric for restructuring an oversized multi-topic research compendium into a decision brief plus one-level evidence appendices. Graded by severity; every finding needs a locator.

## Severity Grading

| Severity | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | Deliverable would lose evidence, fabricate agreement, or be unloadable | Do not ship. Rework or escalate. |
| **WARN** | Deliverable loads but degrades navigation or review cost | Fix before handoff or log the deviation. |
| **INFO** | Style or ergonomics, no evidence impact | Optional polish. |

## BLOCKER Conditions

1. **Silent conflict resolution.** Two sources disagree on a value and the brief reports one without a `[CONTESTED]` flag or both values.
2. **Unlogged omission of unique evidence.** A raw section with a finding disappears with no `Omitted` entry and no reason.
3. **Orphan citation.** A `[S#]` used in the brief or an appendix that has no entry in the source register, or two different entries sharing one ID.
4. **Depth violation.** Any appendix nested deeper than one level inside the appendices folder.
5. **Missing router.** No appendix table mapping sub-question to filename and load trigger.
6. **Synthesis presented as finding.** Interpretation labeled as a source claim, or a quoted number without a locator.
7. **Budget breach without escalation.** Brief exceeds the stated token budget and the overrun is not raised as a decision.
8. **Source mutation.** Original compendium overwritten instead of writing a new output set.

## WARN Conditions

- Brief answers a question with no appendix behind it (unverifiable one-liner).
- Load trigger is vacuous: "load when relevant", "load if needed", "as required".
- Vague filenames: `notes.md`, `misc.md`, `temp.md`, `appendix1.md`.
- Appendix over 100 lines without a table of contents.
- Source register missing tier or date fields, so recency disputes cannot be adjudicated.
- `[UNVERIFIED]` tag dropped during compaction even though the raw note carried it.
- Duplicate near-identical appendices that should be one slice.
- Two appendices claiming ownership of the same finding.

## INFO Conditions

- Router ordering that follows the report rather than reader priority.
- Inconsistent heading depth across appendices.
- Token estimates rounded inconsistently.

## Anti-Patterns

- **Chronology clustering.** Grouping by the order notes were collected instead of by decision question, so one question's evidence is scattered.
- **Everyone-gets-everything.** No load triggers, so the router becomes a full index and progressive disclosure collapses.
- **Register sprawl.** A bibliography per appendix, so IDs drift and resolve to different entries.
- **Confidence laundering.** Hedges stripped while compacting, turning "contested" into "settled".
- **Depth creep.** `appendices/q2/sources/raw.md` — a plausible-looking tree that breaks the one-level contract.
- **Budget theatre.** Reporting a token estimate from a different revision than the file shipped.

## Quality Checklist

- [ ] Every decision question has an answer in the brief and at least one appendix.
- [ ] Every `[S#]` resolves uniquely in the register; no duplicates, no orphans.
- [ ] Every value that was contested upstream is still contested downstream.
- [ ] Every appendix is one level deep with a descriptive kebab-case name.
- [ ] Every appendix has a load trigger stating when to load and when not to.
- [ ] Every omitted section is logged with a reason; only boilerplate duplicates are omittable.
- [ ] Brief and appendix sizes are measured against the stated budgets.
- [ ] Synthesis notes are labeled and carry the sources they interpret.
- [ ] Original compendium untouched; output written to a new declared location.

## Edge Cases

- **Budget below question count.** Twelve decision questions in a 200-token brief is impossible; escalate rather than merging answers.
- **One source, many questions.** Keep one register entry and cite it from several appendices; do not clone the source per cluster.
- **Genuinely superseded source.** Only mark a conflict resolved when a dated, authoritative revision is recorded in the register; otherwise keep `[CONTESTED]`.
- **Transcript bulk.** Pure scheduling chatter is omittable as non-decision material if logged; any embedded finding must survive in an appendix.
- **Appendices folder already populated.** Do not overwrite; extend the manifest and report the collision.
- **Inline-only request.** No output path means deliver file-by-file blocks with explicit path headers, not a single blob.
- **Compendium larger than the context window.** Index headings and citation IDs first, then process one cluster per pass and re-anchor between passes.
