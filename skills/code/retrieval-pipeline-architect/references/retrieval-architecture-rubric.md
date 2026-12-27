# Retrieval Architecture Rubric

## Contents

- [1. Severity Classes](#1-severity-classes)
- [2. Chunk and Identity Contract](#2-chunk-and-identity-contract)
- [3. Stage Order and Metadata Propagation](#3-stage-order-and-metadata-propagation)
- [4. Citation, Grounding, and Abstention](#4-citation-grounding-and-abstention)
- [5. Visibility, Invalidation, and Evaluation](#5-visibility-invalidation-and-evaluation)
- [6. Anti-Patterns](#6-anti-patterns)
- [7. Edge Cases](#7-edge-cases)

## 1. Severity Classes

- **BLOCKER**: the spec cannot be implemented without a guessed contract; ship-stopping.
- **WARN**: the spec is implementable but leaves a known failure path uncovered.
- **INFO**: observation with no required action.

## 2. Chunk and Identity Contract

- Every chunk carries a stable `chunk_id` and an immutable `source_id`; neither is derived from a mutable field.
- Every chunk carries `version` and an effective date so a retrieved paragraph can be tied to the text that produced it.
- Anchors (paragraph index, heading path, or character offset) are stable across re-chunking; a re-chunk must not silently repoint saved citations.
- Scope metadata (tenant id, ACL group, visibility class) is attached at ingestion, not inferred at query time.
- BLOCKER when any of the four fields is absent: identity, provenance, anchor, scope.
- WARN when the anchor scheme is undocumented and cannot be reproduced from stored metadata.

## 3. Stage Order and Metadata Propagation

- The spec states the order explicitly: query rewrite or expansion, filtered retrieval, optional rerank, deduplication and context assembly, citation mapping.
- Filtering happens inside the retrieval call (a mandatory predicate), never after retrieval as a display filter.
- Reranking may reorder candidates but must preserve `chunk_id`, `source_id`, `version`, anchor, and scope on every candidate.
- Deduplication keeps a deterministic survivor and records the dropped duplicates so citations stay resolvable.
- Context assembly enforces a budget and preserves the mapping from each assembled span back to its `chunk_id`.
- BLOCKER when stage order is unstated or reranking is described as a step that rewrites identifiers.

## 4. Citation, Grounding, and Abstention

- Each answer claim maps to a `chunk_id` plus `source_id` and `version`; citations are rendered from that binding.
- Claims with no supporting chunk are removed before the answer is returned.
- Insufficient evidence yields an explicit abstention path, not a low-confidence guess.
- A grounding check runs after generation and blocks unbound claims; it is deterministic enough to log pass/fail per answer.
- BLOCKER when the spec allows an answer without a citation binding.
- WARN when grounding is described as a model self-assessment only, with no logged outcome.

## 5. Visibility, Invalidation, and Evaluation

- Tenant and ACL scope is applied server-side from the authenticated session and fails closed when scope is missing.
- Scope is re-checked at context assembly and at citation rendering; caches and logs are partition-keyed by scope.
- A source version change invalidates chunks, cached answers, and cached retrievals; publishing queues a reindex.
- The spec names a test matrix covering no-evidence, stale-source, and cross-tenant queries at minimum.
- BLOCKER when invalidation or tenant scope is absent; a pipeline without either is unsafe by construction.
- WARN when freshness thresholds or relevance evaluation are deferred with no owner.

## 6. Anti-Patterns

- `TBD`/`TODO`/placeholder text inside a contract presented as implementable.
- Tenant scope derived from model output, query text, or a client-supplied header.
- Citations pointing at chunk boundaries instead of source paragraphs, so re-chunking breaks every saved answer.
- Rerank or context assembly rebuilding objects and dropping provenance fields.
- Invalidation implemented as "reindex and hope"; no version comparison and no stale marker on old answers.
- Abstention replaced by "answer with lower confidence" or by citing an unrelated chunk.

## 7. Edge Cases

- Chunk spans a section boundary: anchor must resolve to the dominant paragraph and say so.
- Duplicate documents under two `source_id` values: dedup must preserve citation identity, not merge IDs.
- Source withdrawn entirely: citation becomes tombstoned and the answer re-grounds or abstains.
- Empty retrieval after filtering: abstention, never a fallback to unfiltered retrieval.
- Timezone-dependent effective dates: normalise to UTC and state the rule.
