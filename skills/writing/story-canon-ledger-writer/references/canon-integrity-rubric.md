# Canon Integrity Rubric

Severity-graded review standard for story canon ledgers produced by story-canon-ledger-writer.
Grading: any BLOCKER means the ledger must not be handed back as final.

## Severity Grading

- **BLOCKER** — State loss, false canon, or unrecoverable provenance. The ledger actively misleads the drafter: a deleted character row, a rumor promoted to fact, a retcon applied retroactively without author scope, an unreadable prior version overwritten from memory.
- **WARN** — Recoverable but damaging. Missing chapter locator on a live row, ambiguous retcon scope flagged but not escalated, budget overrun, dormant thread silently dropped from the watch list.
- **INFO** — Cosmetic or advisory. Inconsistent label casing, archive pointer phrasing, re-anchor brief longer than ten lines, redundant prose in the watch entries.

## Failure Modes

| Mode | Symptom | Required response |
| :--- | :--- | :--- |
| Memory overwrite after compaction | Row count drops sharply, prior rows unaccounted | BLOCKER. Restore from backup, re-read disk, reconcile counts. |
| Rumor elevated to canon | `CHARACTER_CLAIM` appears as confirmed truth | BLOCKER. Demote, keep observed fact beside the claim. |
| Retcon scope creep | Old rule judged against later chapters or vice versa | BLOCKER. Mark scope unresolved and escalate. |
| Dual-axis collapse | Flashback treated as time travel | BLOCKER. Separate chronology date from reading position. |
| Silent duplicate row | Same character in active packet and archive with conflicting state | BLOCKER. Single owner per row; move on return. |
| Locator gap | Row without chapter provenance | WARN. Fill from source or tag unresolved. |
| Dormant thread erasure | Thread drops out of the watch lines | WARN. Keep a one-line watch entry. |
| Budget drift | Active packet silently exceeds declared ceiling | WARN. Move inactive rows to archive. |
| Unplanned payoff invented | Ledger asserts a resolution the author never wrote | BLOCKER. Revert to unplanned-open. |

## Anti-Patterns

- Rewriting the whole ledger for one new scene instead of a surgical row update.
- Storing prose from the manuscript in the ledger instead of the extracted constraint.
- Merging two characters' conflicting beliefs into one "disputed" cell, destroying dramatic irony.
- Treating a character's future-knowledge slip as a canon fact rather than a knowledge-cutoff violation.
- Using the ledger as a synopsis; it holds constraints, not narrative.
- Resolving a retcon by choosing the reading that "feels canonical" without author confirmation.
- Auto-resolving an open thread to keep the table tidy.

## Quality Checklist

- [ ] Prior version read from disk before any write; version label incremented once.
- [ ] Every character row carries a truth tag and a chapter locator.
- [ ] Truth tags never escalate without narrated evidence or an author note.
- [ ] Chronology date and reading position are separate columns.
- [ ] Physical impossibility flagged only for same-timeline travel.
- [ ] Numeric world rules carry unit, source chapter, and effective range.
- [ ] Retcon rows state old value, new value, effective range, author confirmation.
- [ ] Contradictions without an override sit in an unresolved block, not silently applied.
- [ ] Active plus archived row counts equal the prior total, or an explicit merge log explains the delta.
- [ ] Re-anchor brief is at most ten lines and names the immediate open crisis.
- [ ] Open threads remain open; dormancy produces a watch line, not a closure.

## Edge Cases

- **Unreliable narrator with a true claim** — record the narrator observation and the character's stated claim as separate cells; the divergence is the plot.
- **Non-retroactive retcon that makes a past scene illegal** — report the violation against the old rule, then list the author's options; never pick one.
- **Character returning from archive** — move the row in the same atomic update; never copy and leave the original.
- **Two POV beliefs about the same fact** — one row per perspective owner, tagged by holder.
- **Flashback before an injury** — derive the injury onset window and flag only if the source text contradicts it.
- **Per-hop versus total travel limits** — state the interpretation used; totals are not per-hop values.
- **Summaries only, no full text** — tag provenance as summary-derived and recheck exact figures before treating the row as fixed.
- **Ledger exceeds budget with all rows active** — compress prose and locators, never drop a row or a locator.
