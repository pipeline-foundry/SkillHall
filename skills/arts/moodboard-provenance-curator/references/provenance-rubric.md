# Provenance Curation Rubric — Severity Grading and Judgment Criteria

Applies to reference-provenance ledgers, attribute-borrow maps, and concentration risk
findings produced by `moodboard-provenance-curator`. Every claim in a delivered ledger
must be traceable to a supplied locator (filename, URL, or stated note).

## 1. Severity Grading

| Severity | Meaning | Delivery consequence |
| :--- | :--- | :--- |
| **BLOCKER** | Fabricated or unverifiable provenance presented as fact; legal clearance implied; unattributed tile shipped as cited. | Deliverable may not be presented externally until fixed. |
| **WARN** | Real evidence exists but concentration, copy risk, or duplication is under-reported or resolved by assumption. | Deliverable ships with an explicit cleanup action list. |
| **INFO** | Observation worth recording that changes no verdict. | No action required. |

## 2. BLOCKER Failure Modes

1. **Invented attribution** — any creator name, studio, publication, date, or URL not
   present in the supplied material. Fix: assign `[SOURCE-MISSING]` and tier
   `P3_UNATTRIBUTED`. Never guess a plausible-looking URL.
2. **False legal certification** — language asserting a reference is copyright-free,
   license-cleared, or safe to replicate. Provenance ledgers document origin only.
3. **Silent creator merge** — collapsing spelling variants (`K. Tanaka`, `Ken Tanaka`,
   `ken-tanaka-art`) into one confirmed identity without an exact shared URL. Fix: keep
   verbatim strings, mark identity link `[UNRESOLVED]`, report concentration as a bound.
4. **Percentages with no denominator** — "mostly one artist" or "~40%" without stating
   which tiles were counted. Fix: `3 of 5 tiles = 60%`.
5. **Borrow/avoid collapse** — a ledger cell that names only "style" or "vibe" with no
   separation of the borrowed attribute from the non-borrowed whole-work element.

## 3. WARN Failure Modes

1. **Under-threshold concentration ignored** — single-creator share between 20% and 30%
   that materially drives the board's look is worth an INFO note, and at >30% it is a
   mandatory `SINGLE_SOURCE_DEPENDENCE` flag.
2. **Same-page duplicates counted as independent sources** — two tiles from one creator
   page are one independent source for consensus counting.
3. **Consensus threshold slippage** — `CONSENSUS_ATTRIBUTE` requires >=3 independent
   creators. Two creators is `PARTIAL_CONSENSUS`; one creator is idiosyncratic.
4. **Secondary-host origin accepted** — a Pinterest/aggregator repost link recorded as if
   it were the creator's own page. Record it explicitly as a secondary host.
5. **Copy risk softened** — `DIRECT_COPY_RISK` stated in prose but omitted from the
   flagged tile row or the pre-brief action list.

## 4. Anti-Patterns to Reject

- Credit tables that look complete because empty fields were filled with placeholders.
- "Attribution pending" covering both *known-but-uncited* and *entirely unknown* tiles.
- Deleting unattributed tiles from the ledger to make the board look clean.
- Treating a reverse-image-search result page as the creator's primary source.
- Rewriting the creative lead's stated intent instead of flagging it.
- Reporting a single concentration number when name-variant ambiguity yields a range.

## 5. Quality Checklist (run before emitting)

1. Every tile has a stable `REF-nn` and appears exactly once in the ledger.
2. Every field is either verbatim-supplied or tagged `[SOURCE-MISSING]` / `[UNRESOLVED]`.
3. Every tile has a provenance tier P1/P2/P3 consistent with its recorded fields.
4. Every tile has one borrowed attribute and, where present, a named whole-work element
   marked do-not-copy.
5. Concentration is computed as a fraction with tile counts, over *independent* sources.
6. Cross-tile patterns use independent-creator counts, not tile counts.
7. Every flag appears in both the risk section and the pre-brief cleanup list.
8. No sentence asserts legal clearance, fair use, or license sufficiency.
9. Unattributed tiles are present in the ledger, not silently dropped.
10. Presentation status is stated: internal-review-safe vs. not-for-external-release.

## 6. Edge Cases

- **Zero metadata screenshots**: tier all P3, describe only observable attributes, and
  label them observations, not credits.
- **Creator known, URL absent**: P2_PARTIAL, never P1.
- **URL present, creator absent**: P2_PARTIAL; do not infer the artist from the domain.
- **Shared URL across two tiles**: one source for consensus; flag possible duplicate tile.
- **Explicit client demand to mimic one artist**: not a curation decision — escalate.
- **Board where every tile is P3**: the deliverable is a trace-and-replace work order, and
  the board is not client-ready.
