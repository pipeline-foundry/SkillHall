# Retrieval Architecture Spec: Internal Policy Assistant

Status: implementable contract, no open placeholders.

## 1. Chunk contract

Each chunk stores:

- `chunk_id`: stable identifier minted at ingestion, never reused.
- `source_id`: immutable document identifier.
- `version`: content hash of the source revision the chunk came from.
- `effective_date`: UTC timestamp of that revision.
- `anchor`: paragraph index plus heading path within the source.
- `tenant_id` and `acl_group`: scope metadata written at ingestion.

Re-chunking mints new `chunk_id` values but keeps the `anchor` resolvable against the stored `version`, so saved citations do not silently repoint.

## 2. Stage order

1. Query rewrite and expansion produce normalised sub-queries.
2. Filtered retrieval runs a mandatory `tenant_id` predicate inside the query, not after it.
3. Rerank reorders candidates and carries every metadata field unchanged.
4. Deduplication keeps the highest-scoring survivor and records dropped duplicates.
5. Context assembly packs spans under a token budget and keeps a span-to-`chunk_id` map.
6. Citation mapping renders each claim against that map.

Order is fixed; rerank may be deferred, never reordered ahead of filtered retrieval.

## 3. Citation and grounding

- Every answer claim binds to a `chunk_id` plus its `source_id` and `version`.
- Claims without a supporting chunk are deleted before return.
- Weak support triggers abstain: the assistant states that evidence is insufficient.
- A grounding check runs after generation and logs pass or fail per claim.

## 4. Visibility

Scope comes from the authenticated session, never from model output or a client header. A missing `tenant_id` fails closed. Scope is re-checked at context assembly and again at citation rendering; caches and logs are partitioned by `tenant_id`.

## 5. Invalidation

A new source `version` invalidates affected chunks, cached retrievals, and cached answers. Publishing queues a reindex and reconciles document counts. Old answers are marked stale rather than remapped, and a withdrawn source is tombstoned.

## 6. Test matrix

- No-evidence query returns an abstain response, never unfiltered fallback retrieval.
- Stale-source query: a superseded page is rejected before generation.
- Cross-tenant query with a forged tenant header returns zero chunks and zero citations.
