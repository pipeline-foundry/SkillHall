# Embedding Index Rubric

## Table of Contents

- [1. Core Invariants and Rules](#1-core-invariants-and-rules)
- [2. Failure Modes and Severity Grading](#2-failure-modes-and-severity-grading)
- [3. Anti-Patterns](#3-anti-patterns)
- [4. Edge Cases](#4-edge-cases)
- [5. Verifier Mapping](#5-verifier-mapping)

## 1. Core Invariants and Rules

- Model version, dimension, metric, and normalization are pinned together in both the index manifest and the query config; changing the embedder without rebuilding the index breaks every query it serves.
- A 1024-d query against a 1536-d index is not a tuning issue: create a new collection, backfill from source, verify, then cut over by alias with rollback retained.
- Metric equivalence holds only when both sides normalize identically: unit-normalized cosine rankings and raw-vector L2 rankings diverge the moment the query side skips normalization.
- Every chunk carries metadata (document id, version, tenant) and reads enforce filters server-side; a caller-supplied deleted filter that one path omits resurrects deleted documents.
- Deletes physically remove rows or tombstone with a mandatory server-side filter, and updates replace vector and metadata atomically; stale aliases never receive writes.
- Concrete failure mode: 40 deleted documents marked deleted=true while one query path omits the filter, so tenants retrieve content their source of truth no longer contains.

| Rule | Check | Gate |
| :--- | :--- | :--- |
| Model version pinned with index build | missing-model-version | BLOCKER if absent |
| Dimension recorded and matching | missing-dimension, dimension-mismatch-reported | BLOCKER if mismatched |
| Metric and normalization consistent | missing-metric, missing-normalization | BLOCKER if absent |
| Chunk metadata and mandatory filters | missing-chunk-metadata | BLOCKER if absent |
| Delete/update consistency | missing-delete-update-handling | BLOCKER if absent |

## 2. Failure Modes and Severity Grading


| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Dimension/model mismatch served live, missing metric or normalization, no chunk metadata/filter enforcement, deletes returning in results, unresolved placeholder | Fail closed: block cutover/release |
| WARN | Query/index normalization paths diverge, shadow-index parity (counts, filters, top-k) unproven, rollback untested | Quarantine cutover until parity shown |
| INFO | Manifest completeness noted, relevance quality explicitly out of scope, sample neighbor checks recorded | Track re-audit steps |

## 3. Anti-Patterns

- Flipping the live metric from cosine to L2 without reindexing and calling the scores comparable.
- Trusting each client to add the deleted filter; the filter must be mandatory server-side on every read path.
- Cutting over by overwriting the live collection instead of building a shadow index and swapping an alias.
- Rebuilding vectors while leaving chunk metadata at the old document version.
- Claiming retrieval quality improved when only consistency (counts, deletes, filters) was checked.

## 4. Edge Cases

- Model swap mid-rebuild: dual-write to the shadow index and freeze the alias target until parity passes.
- Score thresholds across tenants or versions: recompute under one metric before comparing.
- Partial backfill: reconcile source IDs against indexed IDs including deletes, not just totals.
- Tenant-scoped corpora: filter parity must be proven per tenant, since a global count hides cross-tenant leakage.
- Lost session context: re-read both manifests (build and query) before continuing.

## 5. Verifier Mapping

- scripts/audit_embedding_index.py enforces missing-model-version, missing-dimension, missing-metric, missing-normalization, missing-chunk-metadata, and missing-delete-update-handling as required patterns.
- Conditional blocker: dimension-mismatch-reported fires when query/index dimensions are stated to mismatch.
- Every artifact is also checked for unresolved placeholders (TBD/TODO/FIXME) and a UTF-8 BOM; any blocker exits 1 fail-closed. Relevance quality is out of scope for this verifier.
