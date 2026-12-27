# Document Architecture Rubric

Grading reference for structural audits of technical documents: section order,
dependency chains, navigation, and entry/exit. Judge placement and reachability
only. Word choice, factual accuracy, and prose polish are out of scope.

## Severity Scale

| Grade | Meaning | Consequence |
| :--- | :--- | :--- |
| `BLOCKER` | Reader cannot complete a routine task without outside knowledge or guessing. | Audit fails; fix before the document ships. |
| `WARN` | Reader can proceed but pays a search, re-read, or back-tracking cost. | Fix in the same pass when the repair is cheap. |
| `INFO` | Placement or navigation nit with no comprehension cost. | Optional; list it, do not pad the report. |

Emit these grades in the delivered report as `[CRITICAL]`, `[LOGIC]`, and
`[INFO]` respectively. Dangling references additionally carry the defect tag
`[BROKEN-REF]` on the same row.

## Structural Failure Modes

| # | Failure mode | Signature | Grade |
| :--- | :--- | :--- | :--- |
| F1 | Use before definition | A term, flag, or type appears in a procedure before the section that defines it. | `BLOCKER` |
| F2 | Missing prerequisite | A section assumes an install, permission, or earlier state that no prior section establishes. | `BLOCKER` |
| F3 | Circular dependency | Section A needs B and B needs A; no section can be read first. | `BLOCKER` |
| F4 | Dangling reference | Cross-reference, table, or appendix cited but never defined or no longer present. | `BLOCKER` |
| F5 | Orphan section | Section has no inbound reference and no parent; the reader can never reach it. | `WARN` |
| F6 | Sink section | Section is reachable but leads nowhere and names no next step. | `INFO` |
| F7 | Conclusion before context | Opens with rules or outcomes before the reader knows the problem. | `WARN` |
| F8 | Absent exit | Ends without a summary, completion check, or pointer to the next task. | `WARN` |
| F9 | Load-bearing section buried | The section everything depends on sits after its dependents. | `BLOCKER` |
| F10 | Navigation drift | Heading level, anchor, or numbering disagrees with the real structure. | `WARN` |

## Anti-Patterns

- Reordering by gut feel without naming the dependency that forces the move.
- Rewriting sentences while claiming to fix structure; that is churn, not order.
- Removing a section before its inbound links are repaired.
- Inventing a new section to paper over a missing prerequisite.
- Grading every nit `BLOCKER` until the audit carries no signal.
- Accepting "the reader should already know" as a resolution.

## Quality Checklist

Apply in order; stop at the first failing item.

1. Every section states its purpose in one sentence.
2. Every term, flag, and type is defined at or before first use.
3. Every prerequisite is established by an earlier section.
4. No dependency cycle spans two or more sections.
5. Every cross-reference, table, and appendix resolves to a real target.
6. Every section is reachable from the table of contents or from a parent.
7. The load-bearing section is identified and placed before its dependents.
8. Context precedes doctrine, and a closing section exists.
9. The proposed order moves only sections whose dependencies require it.

## Edge Cases

- **Flat document, no headings**: reconstruct the implied sections, label them
  as inferred, then grade.
- **Tutorial and reference fused**: judge each interleaved block against its own
  reader task; never renumber one narrative against the other.
- **Generated documentation**: report the ordering defect and name the source
  template as the true fix site; never hand-patch generated text.
- **Deliberate forward reference**: an explicit "we return to this in Section N"
  is a navigation device, not a defect, provided the target exists.
- **Glossary-first readers**: a term may precede its glossary entry when the
  section links that entry at first use.
- **Undecidable ordering**: emit `[UNCERTAIN]` with both candidate orders and
  the evidence that would settle the choice.

## Reporting Threshold

A finding is reportable only when it names a location, the reader task it
breaks, and the single smallest move that repairs it. Findings missing any of
the three are dropped, not softened.
