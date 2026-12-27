---
name: dataset-snapshot-pin-auditor
description: Audit data pipelines, training builds, and notebooks for mutable input references such as live tables, floating latest URLs, sliding date windows, and unhashed files, and verify inputs are pinned to immutable snapshots. Use when a pipeline, training data build, or analysis notebook must be reproducible byte-for-byte or query-exactly later. Do not use for software environment or seed reproducibility, ETL DAG scheduling, or cryptographic code signatures.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Dataset Snapshot Pin Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_snapshot_pins.py` deterministic verifier, `references/dataset-snapshot-pin-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Pinning code does not pin the data it read. Audit each input for immutable snapshot identity, digest, and as-of timestamp so results reproduce from the same bytes or query-exact window.

## Inputs Expected

- Data build or ingestion code/SQL and config manifests with source locations and query strings
- Any manifest or lockfile of resolved data snapshots (versions, digests, row counts)
- Schedule parameters and runtime date macros evaluated at job run time
- Sample input manifests or catalog snapshot IDs supplied

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_snapshot_pins.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the decisions, findings or proposed work with evidence and next actions.

## Execution Protocol

1. Inventory every external input per step: source type, reference string, and how version identity is specified.
2. Classify pin strength per input (immutable digest, snapshot ID, date-partition-only, or unpinned mutable) and flag backfillable partitions as mutable risk.
3. Audit date/time macros: flag runtime-evaluated windows with no pinned as-of timestamp carried from the run manifest.
4. Check local files: git-tracked inputs pin by commit only with a clean tree; untracked or ignored files need a recorded content hash.
5. Require complete manifest fields per input: source reference, snapshot/version ID, content digest or query hash plus as-of timestamp, row count, and schema fingerprint.
6. Propose minimal remediation (pinned as-of parameter, immutable versioned key/URL, explicit column projection, snapshot lockfile) without downloading data; verify supplied local bytes against recorded digests when files are provided.

## Failure Modes / Anti-Patterns

- Floating latest URL or live table with no digest, so each run reads different rows under the same code.
- Runtime date macro (sliding window) with no pinned as-of timestamp in the run manifest.
- Missing SHA-256 digest, snapshot/version ID, row count, or materialization timestamp per input.
- Date-partition SQL treated as immutable while late arrivals and backfills rewrite the partitions.
- Truncated or stale digests presented as verified without hashing current bytes.
- Unresolved placeholders in a manifest presented as a lockfile.

## Worked Example

Raw brief: "Last month's report cannot be reproduced even though the code did not change. Audit the pipeline inputs and pin them before the next run."

Manifest excerpt: Source URI with immutable snapshot version ID ver-882 recorded, full SHA-256 content digest per input, as-of/materialization timestamp pinned, row count verified at materialization, explicit column projection replacing select-star, and the pipeline pointed only at the pinned snapshot path.

Fixture check: given `fixtures/snapshot-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/snapshot-bad.md` (select-star live table filtered by CURRENT_DATE, latest URL downloaded each run, overwritten local inputs, no digest/as-of/version/row-count, FIXME pinning decision) it emits `RESULT: FAIL` with `missing-content-digest`, `missing-as-of-timestamp`, `missing-snapshot-version`, `missing-row-count`, `floating-latest-reference`, `sliding-window-unpinned`, `placeholder`, exit code 1.

## Output Contract

- Input source pin inventory with pin level per input
- Mutable-input findings with severity
- Proposed snapshot lockfile template with resolved fields
- Required column projections and handoff note for environment/seed reproducibility

## Verification Before Finishing

- Run `python scripts/audit_snapshot_pins.py <target.md> --format text --dry-run` on the draft snapshot manifest note and confirm exit code 0 (digest, pinned as-of timestamp, snapshot/version ID, row count, and source reference all recorded, no floating or sliding references).
- Re-run with `--format json` for a machine-readable finding list.
- Run the repository skill linter (lint_skill.py) with strict-quality enabled and confirm PASS with zero blockers and warnings before finishing.
- Confirm every path cited here exists on disk: `scripts/audit_snapshot_pins.py`, `references/dataset-snapshot-pin-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before downloading large external datasets or querying production warehouses to check current state, and never mark an input digest-pinned when the digest is missing or mismatched; escalate integrity mismatches on supplied local files as corruption risk, and hand environment/seed reproducibility to its owner skill.

**Degraded mode:** if remote sources cannot be hashed without downloading, emit the exact hashing command for the operator and mark the digest unresolved; when macro-resolved names cannot be rendered locally, mark them unresolved and audit the override config. After context compaction, re-anchor on the active manifest and saved deliverable before changing findings.

## Gotchas

- Fixed literal dates pin the logical query, not the physical rows: backfills rewrite partitions under identical SQL and an identical query hash.
- Warehouse time travel expires with its retention window; archival reproducibility needs a materialized immutable copy.
