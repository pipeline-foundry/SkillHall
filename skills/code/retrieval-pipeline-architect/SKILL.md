---
name: retrieval-pipeline-architect
description: "Specify retrieval stages, chunk identity and metadata, query rewrite and rerank flow, source visibility scope, citation contracts, and invalidation or grounding checks for a retrieval-augmented system. Use when you need an implementable architecture or contract for how sources are retrieved, filtered, cited, invalidated, and grounded. Do not use for LLM training, reranker fine-tuning, embedding-index consistency audits, or prompt persona writing."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Retrieval Pipeline Architect

Honest status: Layer-1 static contract with verifier-backed depth — deterministic checker `scripts/audit_retrieval_architecture.py`, domain rubric `references/retrieval-architecture-rubric.md`, and fixtures. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Specify retrieval stages and source-to-citation contracts that stay valid under re-chunking, filtering, and source updates.

## Use when

- Designing or auditing the stage order of a retrieval-augmented pipeline: rewrite, filtered retrieval, rerank, assembly, citation.
- Defining chunk identity, provenance, anchors, and scope metadata that survive re-chunking.
- Fixing answers that cite deleted, superseded, or cross-tenant sources.
- Writing the citation, grounding, abstention, or invalidation contract for an existing system.

## Do not use for

- Training or fine-tuning models, or selecting a reranker checkpoint.
- Standalone embedding-index consistency or dimension audits.
- Writing chatbot personas, prompt style guides, or marketing copy.
- Benchmarking retrieval relevance, which requires measurement this skill does not run.

## Inputs expected

- Query classes, source collections, freshness requirements, and answer or citation requirements.
- Access-control, tenant, and visibility rules for source content.
- Available chunking, embedding, rerank, and storage capabilities.

## Abstract capability contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_retrieval_architecture.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the architecture spec, contracts, and test matrix with evidence and next action.

## Protocol

1. Fix query classes, source collections, visibility rules, freshness needs, and the answer contract before choosing stages.
2. Define chunk identity: stable `chunk_id`, immutable `source_id`, `version`, effective date, paragraph or heading anchor, plus tenant and ACL metadata written at ingestion.
3. State stage order explicitly: query rewrite or expansion, filtered retrieval with a mandatory predicate inside the query, optional rerank, deduplication and context assembly, citation mapping.
4. Require metadata to survive rerank and assembly; reranking changes order, never citation identity or scope.
5. Define the citation contract: every claim binds to `chunk_id` plus `source_id` and `version`; unsupported claims are removed or the answer abstains.
6. Define invalidation and grounding: a source version change invalidates chunks, cached retrievals, and cached answers; publishing queues a reindex; grounding blocks unbound claims.
7. Specify the test matrix: no-evidence, stale-source, and cross-tenant queries at minimum, plus the empty-retrieval-after-filtering case.
8. Run the verifier on the draft spec and resolve every blocker before calling the contract implementable.

## Failure modes / anti-patterns

- Chunks identified only by vector position or a mutable path, so saved citations break on re-chunk or rename.
- Tenant, ACL, or visibility filtering applied as a display filter after retrieval instead of a mandatory predicate inside the query.
- Rerank or context assembly rebuilding candidate objects and silently dropping provenance or scope fields.
- Citations pointing at chunk boundaries rather than source paragraphs, making old answers unresolvable after a re-chunk.
- Answers rendered with no citation binding, or an "I am not sure" hedge standing in for an explicit abstention path.
- Invalidation implemented as "reindex and hope", with no version comparison and no stale marker on prior answers.
- Leaving `TBD`/`TODO`/`FIXME` inside a contract presented as implementable.

## Worked example

Brief: "Internal HR policy assistant. Every claim must cite a page and paragraph, stale pages must not be cited, and the assistant must abstain when evidence is missing."

Spec excerpt: chunks carry `chunk_id`, immutable `source_id`, `version` (content hash), `effective_date` in UTC, `anchor` (paragraph index plus heading path), `tenant_id`, and `acl_group`. Order: rewrite and expansion, filtered retrieval with `tenant_id` inside the query, rerank preserving all metadata, dedup keeping one survivor and recording drops, assembly under a token budget with a span-to-`chunk_id` map, citation mapping. Claims without a supporting chunk are deleted; weak support triggers `abstain`. A new `version` invalidates chunks and caches, marks prior answers `stale`, and queues a reindex; withdrawn sources are tombstoned. Missing `tenant_id` fails closed, and scope is re-checked at assembly and citation render.

Fixture check: on `fixtures/retrieval-spec-good.md` the verifier prints `RESULT: PASS` and exits 0. On `fixtures/retrieval-spec-bad.md` (no chunk or source identity, display-only tenant filter, hedging instead of abstention, a `TODO` block) it prints `RESULT: FAIL` with `placeholder-token`, `missing-chunk-identity`, `missing-source-identity`, `missing-anchor`, `missing-citation-binding`, `missing-abstention`, and `missing-grounding` blockers, and exits 1.

## Output contract

- Architecture spec naming each stage with its inputs, outputs, and the metadata carried through it.
- Chunk contract listing identity, provenance, anchor, and scope fields, with the re-chunk behaviour stated.
- Citation and grounding contract, including the abstention path and what the grounding check logs.
- Visibility and invalidation rules, with the reindex trigger and stale-answer handling.
- Test matrix covering no-evidence, stale-source, cross-tenant, and empty-after-filter queries, plus open items with owners.

## Verification before finishing

- Run `python scripts/audit_retrieval_architecture.py <spec.md> --format text --dry-run` on the draft spec and confirm exit code 0: chunk identity, source identity, anchor, citation binding, abstention, grounding, and invalidation all present, with no unresolved placeholders.
- Re-run with `--format json` for a machine-readable finding list, and confirm `status` is `PASS` and `blockers` is `0`.
- Confirm every path cited here exists on disk: `scripts/audit_retrieval_architecture.py`, `references/retrieval-architecture-rubric.md`, `fixtures/retrieval-spec-good.md`, `fixtures/retrieval-spec-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Report warnings as coverage gaps, not as passes; a warning-class finding left open belongs in the open-items list with an owner.

## Stop / escalate / degraded mode

STOP and escalate instead of inventing a contract when tenant scope, source ownership, or the citation authority is unstated, or when any answer can be produced without a citation binding; state the blocking question and the affected decision. Decline work on relevance tuning, model selection, or index audits and hand those back as out of scope.

**Degraded mode:**

- If no reranker or evaluation data exists, ship filtered retrieval with identity, metadata, and citation contract first, and mark rerank as a deferred stage with an owner.
- If source versioning is unavailable, use content hashes plus conservative invalidation and flag citations as provisional.
- If scope metadata is incomplete at ingestion, mark affected sources out of scope until the metadata is backfilled.
- If an artifact, test, or measurement is unavailable, state that evidence is pending; never claim a live or empirical result.
- After lost session context or compaction, re-read the supplied spec and current decisions before continuing.

## Gotchas

- A per-request display filter is not a scope control; the predicate must be inside the retrieval query and fail closed.
- Deduplication that keeps only text loses the mapping needed to render citations for the dropped copies.
- Freshness stated in local time without a normalisation rule produces date-boundary errors on citation validity.
