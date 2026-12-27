# SEO Intent Mapper Rubric

Scope: grades intent labels, cluster integrity, page ownership, cannibalization flags, and topic-gap priority inferred from supplied query evidence. Grades judgment quality; it never grades crawl, index, or link work, which are out of scope.

## Severity model

- **BLOCKER** - The deliverable is unsafe or unusable as decision input: it invents evidence, maps unowned queries to fictional pages, issues technical SEO actions, or touches personal data. Must be fixed before delivery.
- **WARN** - The deliverable is usable but a reviewer must adjust it before acting: forced labels on ambiguous queries, missing confidence, unstated assumptions, competing page ownership.
- **INFO** - Cosmetic or stylistic: row ordering, naming of cluster groups, table density.

A map with one unaddressed BLOCKER is not deliverable regardless of how many rows it contains.

## Dimension 1 - Intent label fidelity

- Labels must come from the fixed vocabulary: informational, commercial investigation, transactional, navigational, or explicit mixed pairs. Invented labels (engage, viral, brand lift) are a BLOCKER because downstream page decisions cannot key off them.
- Every label carries confidence (high / medium / low) plus the exact supplied evidence it rests on (row, note, or question text). A label without a cited evidence string is a BLOCKER.
- Ambiguous queries keep a mixed label with the competing intents named. Forcing "informational" on a purchase-shaped query is a WARN when evidence is thin and a BLOCKER when the oracle evidence plainly contradicts the label.
- Navigational labels require a named destination the user supplied. A brandless query labeled navigational is a WARN.
- Confidence must track evidence strength. High confidence on a cluster with only three customer questions and no volume data is a BLOCKER-worthy overclaim.

## Dimension 2 - Cluster integrity

- Clustering is by meaning, not string overlap. "freelance invoicing" and "freelance invoicing software" differ in intent and must not be merged silently; if merged, the mixed intent must be recorded.
- A cluster that spans two intents must be split or explicitly marked mixed. Silent merging is a WARN.
- Singular/plural, synonym, and modifier variants belong together. Splitting typo variants into separate clusters is a WARN.
- Every supplied query appears exactly once: assigned to a cluster or explicitly listed as excluded with a reason. Silent drops are a BLOCKER.

## Dimension 3 - Page ownership

- Ownership must resolve to a page that exists in the supplied inventory. Naming a page the user never mentioned is a BLOCKER.
- One primary owner per cluster. Secondary supporting pages are listed separately and never compete for primacy. Two primaries is a WARN unless cannibalization is explicitly raised for that cluster.
- A cluster with no suitable page is recorded as a gap, not assigned to the closest approximate page. Nearest-match assignment is a WARN; assignment with no rationale is a BLOCKER.
- Pages supplied with no matching cluster must appear in an unmapped-pages list. Omitting them silently is INFO on a short inventory and WARN on a full one.

## Dimension 4 - Cannibalization diagnosis

- Cannibalization is flagged only where two or more supplied pages plausibly serve the same cluster or intent. Flagging a page against itself is a BLOCKER.
- Each flag states the competing pages, the overlap mechanism (same cluster, overlapping modifier, duplicated scope), and a recommended content action: differentiate, consolidate, or shift internal-link emphasis.
- Technical remedies issued as instructions (redirects, canonical tags, noindex) are a BLOCKER. This skill produces content-ownership guidance only.
- "Consolidate" requires an argument that scope duplicates. Recommending deletion of a page with distinct audience or format is a WARN.

## Dimension 5 - Gap priority and evidence integrity

- Priority uses supplied volume or frequency when present, plus stated business relevance. Ranking with no evidence basis is a WARN.
- Volumes are never invented, estimated, "typical", or rounded from memory. An unqualified number that did not arrive in the input is a BLOCKER.
- Every assumption is labeled as an assumption. Mixing inference into the evidence column is a BLOCKER.
- Missing inputs are declared, not substituted. Where no page inventory arrived, ownership reads "unassigned" rather than a guess.
- Personal or identifying data in the evidence (emails, names, account IDs) must be stripped or the run stops. Mapping on PII is a BLOCKER.

## Anti-patterns

- Intel report: long prose about "search behavior" with no cluster table.
- Tool theater: describing how to obtain volumes via external tooling instead of mapping what was supplied.
- Confidence inflation: uniform high confidence across every row.
- Scope creep: appending a technical audit, link plan, or content draft to the map.
- Mirror inventory: assigning each page exactly one cluster with no gaps and no overlaps, which indicates the inventory was padded rather than analyzed.

## Quality checklist

1. Query accounting closes: supplied count equals assigned plus explicitly excluded.
2. Every row has intent, confidence, and a quoted evidence string.
3. Every primary owner name appears in the supplied inventory.
4. Every cluster has exactly one primary owner or an explicit gap.
5. Cannibalization rows name an overlap mechanism and a content action.
6. No technical SEO instruction appears anywhere in the output.
7. No number appears that was not in the input.
8. Assumptions are in their own section, separate from evidence.
9. Gaps are ordered by a stated basis.
10. Limitations and next validation step are present.

## Edge cases

- Only customer questions, no volumes: one broad cluster is acceptable; confidence must be low and validated next steps required.
- Two supplied pages that are mechanically identical: recommend consolidation with one surviving URL and a content rationale, no redirect instruction.
- Conflicting evidence sources (search console says informational, SERP notes say transactional): record both, label mixed, and escalate the conflict rather than picking a winner silently.
- Query list is a single query: map it, state that clustering is not meaningful at n=1.
- Evidence includes competitor URLs supplied by the user: treat as SERP notes only; never fetch them.
