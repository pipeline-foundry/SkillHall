---
name: source-contradiction-checker
description: Cross-check claims across two or more primary or secondary sources to identify direct factual contradictions, incompatible reporting windows, conflicting definitions, and unresolved discrepancies, each cited to an exact locator. Use when synthesizing reports, reconciling conflicting datasets or filings, or auditing multi-source claims for disagreement. Do not use for checking internal consistency of a single manuscript, editing prose style, or acquiring or crawling sources.
license: MIT
compatibility: "agentskills.io/v1; requires read access to at least two distinct source documents"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "contradictions,fact-checking,synthesis,sources,evidence"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Source Contradiction Checker

Adjudicate whether two or more sources actually disagree, and classify the disagreement
before any downstream text treats it as settled. Ground every finding in a source ID, a
locator, and the verbatim value. This skill produces a ledger, not a verdict on truth.

## Use when

- Two or more primary or secondary sources make overlapping claims about one entity.
- A report, deck, or brief quotes figures drawn from different filings, studies, or vendors.
- A metric appears under one label but may rest on different counting rules.
- Secondary summaries need a circularity and corroboration audit before synthesis.
- A published delta, ranking, or growth claim must be tested for window comparability.

## Do not use for

- Internal self-consistency of one manuscript or one specification file.
- Prose editing, tone work, or citation formatting (APA/MLA style normalization).
- Acquiring sources: scraping, crawling, or downloading paywalled records.
- Establishing which source is *true* when no primary methodology exists to adjudicate.
- Statistical meta-analysis or pooling of estimates into a new combined figure.

## Capability verbs

Adapt these abstract verbs to whatever loader the runtime provides:

- `list_workspace` — enumerate in-scope documents, tables, transcripts, prior notes.
- `read_target` — inspect passages, footnotes, methodology notes, timestamps with locators.
- `search_corpus` — locate overlapping entities, dates, figures, and metric labels.
- `check_ref` — compare polarity, units, currencies, windows, denominators, authority tier.
- `propose_diff` — draft minimal caveat annotations for downstream synthesis text.
- `write_artifact` — produce the contradiction ledger when explicitly requested.
- `verify_state` — assert every row carries two distinct sources and verbatim values.
- `emit_report` — deliver the structured report below.

## Protocol

1. **Inventory.** Enumerate sources; require at least two distinct, attributable documents.
   Record source ID, authority tier (primary/secondary), publication date, edition, and
   reporting period for each. If any of these is absent, note it as a coverage gap.
2. **Extract atomic claims.** For each source, normalize each claim to: entity, attribute,
   value, unit, time period, population/denominator, and exact locator. One claim per row;
   do not merge two values into one cell at this stage.
3. **Pair by target.** Group claims that address the same entity and attribute. Claims that
   never target the same attribute are not comparable and must not be paired.
4. **Classify each divergence** into exactly one of four types:
   - `DIRECT_CONTRADICTION` — incompatible values or polarity for identical entity,
     definition, and period.
   - `TIME_PERIOD_MISMATCH` — figures from non-overlapping or differently sized windows.
   - `DEFINITION_MISMATCH` — same label, different counting rule, denominator, or unit.
   - `UNRESOLVED_DISCREPANCY` — secondaries disagree and no primary methodology adjudicates.
5. **Test corroboration.** Separate independent primary corroboration from circular echoes
   (several summaries of one upstream source). Circular echoes count as one source.
6. **Preserve both sides.** Never average, blend, interpolate, or discard. Both statements
   stay side by side with locators, even after a preferred source is named.
7. **Grade severity** using the `BLOCKER` / `WARN` / `INFO` scale in
   `references/source-contradiction-rubric.md`.
8. **Verify then emit.** Run `verify_state` mentally over every row, then emit the report.

## Failure Modes and Anti-Patterns

- **Silent averaging** — reporting a midpoint that appears in no source. Forbidden.
- **Winner picking** — adopting the convenient value without stated authority grounds.
- **Definition laundering** — comparing a metric against itself under a second definition.
- **Window blending** — annualizing one figure while leaving the other as a partial period.
- **Circular corroboration** — counting one primary plus its three summaries as four sources.
- **Polarity drift** — reading "no evidence of X" as "evidence of no X".
- **Locator decay** — citing a page or line that does not contain the quoted value.
- **Over-classification** — calling a definition or window mismatch a direct contradiction.
- **Scope inflation** — extending a subpopulation figure to the full population.

## Worked Example

Input: Source A is a Q3-2025 audited filing, line 14: "Q3 2025 operating margin was 18.4%".
Source B is a press release dated 2025-10-20, line 6: "Q3 2025 operating margin reached 24.1%".
Both state GAAP for the same entity and quarter.

Reasoning: same entity, same attribute, same definition, same period, incompatible values →
`DIRECT_CONTRADICTION`, severity `BLOCKER`. Source A is primary, Source B secondary. The
5.7-point gap is not explained by any stated rule, so the status is `[UNRESOLVED]`, not a
pick. The next action is to check Source B's footnotes for a preliminary or non-GAAP figure.

Emit one row: `C-1 | Q3 2025 GAAP operating margin | 18.4% (A, line 14) | 24.1% (B, line 6)
| DIRECT_CONTRADICTION | [UNRESOLVED] — no averaging; primary preferred pending errata`.

## Output Contract

```markdown
## Source contradiction check

### Sources inspected
- Source ID, title/path, authority tier, publication date, reporting period

### Contradiction matrix
| ID | Claim / Metric | Source A (value + locator) | Source B (value + locator) | Classification | Severity | Status |
|---|---|---|---|---|---|---|

### Circularity and coverage notes
- Upstream echoes, missing methodology, missing dates, `[UNCERTAIN]` boundaries

### Escalations and risks
- `[ESCALATE]`, `STOP`, or `[UNRESOLVED]` items, or `none`

### Next step
- one concrete action
```

The matrix must be emitted even when it is empty of findings; an empty matrix with a stated
coverage note is a valid result. If table rendering is unavailable, emit tagged lines:
`CONFLICT: <id> | TYPE: <class> | SEVERITY: <grade> | A: <src:loc=val> | B: <src:loc=val> | STATUS: <status>`.

## Verification Before Finishing

Run this checklist against the finished report; each item is pass/fail.

1. Every row cites two *distinct* source IDs, each with a locator and a verbatim value.
2. Every numeric claim records its reporting window and denominator, or is tagged
   `[UNRESOLVED]`.
3. Each classification is one of the four permitted types — no invented categories.
4. Each row carries a severity grade from `references/source-contradiction-rubric.md`.
5. Circular echoes are identified and excluded from the independent-source count.
6. No averaged, interpolated, or reconstructed value appears anywhere in the output.
7. Every `BLOCKER` row is either `[UNRESOLVED]` or carries an `[ESCALATE]` payload.
8. The reported source count matches the number of rows in *Sources inspected*.

Fixtures for regression behaviour: `fixtures/trigger-suite.json`,
`fixtures/eval-suite.json`, `fixtures/direct-numeric-conflict.md`,
`fixtures/incompatible-time-periods.md`, `fixtures/conflicting-definitions.md`.

## STOP and Escalation

- `STOP` if fewer than two distinct sources are in scope — route to single-document
  consistency review instead.
- `STOP` if asked to fabricate a reconciliation, silently favour a narrative, or average
  mutually exclusive factual claims.
- `STOP` if passages are truncated such that negation, unit, or date cannot be verified.
- `ESCALATE` if adjudication needs gated primary records, raw audit logs, or a domain expert.
- Payload:
  `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <raw refs> | REQUIRED_DECISION: <text>`

## Degraded-Mode Fallback

- **Missing dates or denominators** — label the pair `[UNRESOLVED]`; do not force
  `DIRECT_CONTRADICTION`.
- **Missing methodologies** — cap severity at `WARN` and state the cap explicitly.
- **Truncated passages** — mark `[UNCERTAIN]` and name the exact missing field.
- **No table rendering** — use the tagged-line format above; do not drop fields.
- **Post-compaction or handoff** — re-anchor on source IDs, dates, definitions, and quoted
  values before changing any classification or status.
- **Source inaccessible mid-run** — keep the previously recorded value, mark its locator
  as unverified, and list it under coverage notes rather than deleting the row.
