---
name: embedding-index-auditor
description: Audit embedding model and index versions, vector dimension, distance metric, normalization, chunk metadata and filters, delete and update handling, and rebuild consistency. Use when a vector search or RAG system needs a consistency review before or after a model or index change. Do not use for measuring retrieval relevance or ranking quality alone.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Embedding Index Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_embedding_index.py` deterministic verifier, `references/embedding-index-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Verify that embedding, index, filter, delete/update, and rebuild invariants stay aligned across the build and query sides of a vector system.

## Inputs Expected

- Embedding model and index version manifests, schema, dimension, metric, and normalization settings
- Query service configuration and read paths that apply filters and tenant scope
- Source-of-truth document IDs, update/delete events, and rebuild or cutover plan

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_embedding_index.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the decisions, findings or proposed work with evidence and next actions.

## Execution Protocol

1. Inventory model and index versions, dimension, distance metric, normalization, and schema; compare query embedder configuration against index build configuration.
2. Trace every read path for filters, tenant scope, and delete/tombstone handling; verify filters are enforced consistently, not only in one client.
3. Reconcile source-of-truth documents against indexed IDs and counts, including deletes and updates; sample chunks to confirm vector and metadata version.
4. Check delete/update atomicity: updates replace vector and metadata together, deletes remove or tombstone with mandatory filtering, and stale aliases do not receive writes.
5. Review rebuild and cutover design: shadow index, backfill, count and nearest-neighbor smoke checks, alias swap, and rollback path.
6. Record findings with severity, evidence, and a re-audit check; state that relevance quality is out of scope and not measured.

## Failure Modes / Anti-Patterns

- Model version or dimension mismatch between query embedder and index, served live.
- Missing or divergent distance metric/normalization between index build and query path.
- Chunks without metadata, or metadata filters enforced by only some clients.
- Deletes that tombstone without a mandatory server-side filter, returning deleted content.
- Cutover without shadow-index parity (counts, deleted IDs, filter results) or rollback.
- Unresolved placeholders in a manifest presented as cutover-ready.

## Worked Example

Raw brief: "We changed the embedding model and search now returns deleted documents. Audit the index before cutover."

Manifest excerpt: Embedding model version pinned with the build, 1024-d dimension matching on both sides, cosine metric over unit-normalized vectors with normalization recorded, chunk metadata carrying document id/version/tenant with a mandatory server-side metadata filter, tombstone deletes with a server-side deleted filter and atomic vector-plus-metadata updates, and a shadow-index rebuild validated before alias cutover.

Fixture check: given `fixtures/index-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/index-bad.md` (1024-d queries against the old 1536-d collection with an explicit dimension mismatch, deleted documents still returned, no model version/metric/normalization/chunk metadata/delete handling, FIXME quality check) it emits `RESULT: FAIL` with `missing-model-version`, `missing-metric`, `missing-normalization`, `missing-chunk-metadata`, `missing-delete-update-handling`, `dimension-mismatch-reported`, `placeholder`, exit code 1.

## Output Contract

- Audit findings table with component, check, evidence, severity, and owner
- Explicit blocking versus non-blocking list and required re-audit steps
- Unverified assumptions and requested artifacts

## Verification Before Finishing

- Run `python scripts/audit_embedding_index.py <target.md> --format text --dry-run` on the draft index manifest note and confirm exit code 0 (model version, dimension, metric, normalization, chunk metadata, and delete/update handling all stated, no dimension mismatch).
- Re-run with `--format json` for a machine-readable finding list.
- Run the repository skill linter (lint_skill.py) with strict-quality enabled and confirm PASS with zero blockers and warnings before finishing.
- Confirm every path cited here exists on disk: `scripts/audit_embedding_index.py`, `references/embedding-index-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate on live dimension/metric mismatch, confirmed deleted-data return, or cross-tenant retrieval exposure, quarantining cutover until count, delete, and filter parity are demonstrated; mark missing production evidence provisional rather than assuming consistency.

**Degraded mode:** if index manifests or query config are unavailable, audit the documented architecture and mark checks unverified; if a rebuild is in progress, audit the shadow plan and quarantine cutover. After lost session context, re-read both build and query manifests before continuing.

## Gotchas

- Cosine and L2 rankings agree only when both vectors are normalized; a raw query vector silently breaks the equivalence.
- A deleted=true flag is not deletion: unless every read path filters server-side, deleted chunks still surface.
