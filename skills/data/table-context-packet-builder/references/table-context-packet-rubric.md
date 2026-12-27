# Table Context Packet Rubric

## Table of Contents

- [1. Required Packet Metadata](#1-required-packet-metadata)
- [2. Aggregate and Sample Separation](#2-aggregate-and-sample-separation)
- [3. Sampling Method, Budget, and Privacy](#3-sampling-method-budget-and-privacy)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Required Packet Metadata

- Schema: complete column list with inferred types, plus columns excluded from display.
- Row count: exact `N_total` from a local full-file row counter, never an estimate from sampled rows.
- Null rates: per-column or table-level null rate for filter and group columns so downstream consumers know coverage.
- Source provenance: source file name, SHA-256 content hash, byte size, and extraction timestamp in UTC (`extracted_at` / `freshness`).
- Budget report: estimated tokens (`chars/4`) against the declared hard budget, with rows included versus omitted.

## 2. Aggregate and Sample Separation

- Full-population aggregates must be computed by a deterministic local script over all rows and labeled as such; a sample section never supplies totals, averages, percentages, or rankings.
- Every sample block must open with the exact marker `[SAMPLED ROWS - NOT FOR TOTALS OR RANKINGS]` and state `sample_method`, `n_sample`, `sample_fraction`, and seed where applicable.
- When groups partition the population, the sum of group counts must equal `N_total`, with a null-key group reported explicitly; `n_sample` may never exceed `N_total`.
- The Answer Contract in the packet footer must instruct the reader to answer full-table questions from precomputed aggregates (or re-run local aggregation) and to tag qualitative citations with `[SAMPLED]` and `n_sample`.

## 3. Sampling Method, Budget, and Privacy

- Default to seeded reservoir or stratified sampling; label `head(N)` or first-N selection explicitly as `HEAD_SAMPLE (order-dependent)`, never as random or representative.
- Targeted edge-case or rare-stratum rows must carry `[TARGETED-STRATUM SAMPLE]` so their weights are never misread as population proportions.
- Apply privacy/redaction before display: mask direct identifiers (email, phone, full name) per policy, declare `redacted_columns`, and never leak raw PII or secrets into sample rows.
- Trim sample row count to fit the token budget; never silently truncate columns mid-cell or drop aggregate caveats.

## 4. Anti-Patterns

- Summing or averaging sample rows and presenting the result as a full-table metric.
- Calling `head(N)` a "representative random sample".
- Shipping a packet without schema, exact row count, null rates, source hash, or freshness timestamp.
- Including unmasked email addresses, phone numbers, or other direct identifiers in sample rows.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in a packet handed to an agent.
- Shipping UTF-8 BOM-prefixed CSV/Markdown packets that break row parsers.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM; unresolved placeholder; missing schema; missing row count; missing null rate; missing source provenance or SHA-256; missing freshness/extraction timestamp; missing sample warning header or sample method/counts; unlabeled head sample; missing full-population aggregates or Answer Contract; `n_sample` > `N_total`; group count sum mismatch; unmasked PII in sample rows | Fail closed: `audit_table_context_packet.py` exits 1; withhold the packet |
| WARN | Missing budget report; undeclared targeted stratum weights; free-text preview truncated without explicit marker | Report and repair before handoff |
| INFO | Optional column type refinements, alternative stratification notes | Track without blocking |

## 6. Edge Cases

- Exact full-table aggregation impossible (remote or unreadable file): stamp Section 2 `NOT COMPUTED - full-table totals [UNRESOLVED]` and forbid total claims from samples; the blocker remains until resolved.
- Streaming or infinite source: cap reads at a declared max scan rows and label coverage `PARTIAL FILE SCAN (first M rows)`, never full-population `N_total`.
- Null group keys: report a dedicated null-key group in full-population group counts so partition sums still equal `N_total`.
- Requested breakdown not precomputed: return `GROUP NOT PRECOMPUTED - run local aggregation script` rather than estimating from sample rows.
- Compaction or resume: re-read the source packet and saved budget/answer contract before changing any aggregate claim.
