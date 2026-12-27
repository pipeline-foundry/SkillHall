# Dataset Snapshot Pin Rubric

## Table of Contents

- [1. Core Invariants and Rules](#1-core-invariants-and-rules)
- [2. Failure Modes and Severity Grading](#2-failure-modes-and-severity-grading)
- [3. Anti-Patterns](#3-anti-patterns)
- [4. Edge Cases](#4-edge-cases)
- [5. Verifier Mapping](#5-verifier-mapping)

## 1. Core Invariants and Rules

- Pinning code in git does not pin the data it read: live tables, floating URLs, and runtime date macros make every run read a different input under the same commit.
- Each input needs a content SHA-256 digest (64 lowercase hex) or an immutable object version ID; a truncated prefix can never be compared as equality.
- Warehouse queries need a pinned as-of timestamp and query hash: CURRENT_DATE-style macros re-evaluate per run and silently slide the window.
- Fixed date partitions are only a logical pin: late arrivals and backfills rewrite partitions, so the result must be materialized once into an immutable snapshot with row count and digest.
- The manifest records source URI/table, snapshot or version ID, digest, row count, schema fingerprint, and materialization timestamp per input; explicit column projections replace select-star so schema additions cannot reorder features.
- Concrete failure mode: a 14-day time-travel retention relied on months later; past retention the snapshot is gone, so archival reproducibility requires a materialized copy, not a clause.

| Rule | Check | Gate |
| :--- | :--- | :--- |
| SHA-256 digest or immutable version recorded | missing-content-digest, missing-snapshot-version | BLOCKER if absent |
| Pinned as-of/materialization timestamp | missing-as-of-timestamp, sliding-window-unpinned | BLOCKER if sliding |
| No floating latest references | floating-latest-reference | BLOCKER if unhashed |
| Row count and source reference recorded | missing-row-count, missing-source-reference | BLOCKER if absent |

## 2. Failure Modes and Severity Grading


| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Live-table or floating latest input with no digest, runtime date macro without pinned as-of, missing snapshot/version identity, truncated digest presented as verified, unresolved placeholder | Fail closed: mark NOT VERIFIED, never certify reproducibility |
| WARN | Date-partition-only pin on a backfillable table, time-travel retention shorter than the reproducibility horizon, select-star projection, untracked local input | Materialize immutable snapshot; record retention horizon |
| INFO | Schema fingerprint noted, query hash recorded separately from content hash, streaming offsets bounded per partition | Track in manifest |

## 3. Anti-Patterns

- Writing a verified claim for digests nobody hashed on current bytes; last year's hash describes last year's file.
- Pointing a loader at a latest path or scratch overwrite location and calling the run reproducible.
- Treating a query-text hash as a result hash: identical SQL over a rewritten partition returns different rows.
- Downloading production data during an audit to check current state; that reads a mutable later state.
- Relying on warehouse time travel past its retention window as the archival pin.

## 4. Edge Cases

- Git-tracked local files are pinned by commit only with a clean tree; record the content hash anyway for a self-contained manifest.
- Streaming sources: pin per-partition start/end offsets and materialize; offsets may expire from retention, so the materialized snapshot is the durable artifact.
- Remote files that cannot be hashed without downloading: emit the exact hashing command for the operator and mark the digest unresolved.
- Template macros resolved outside the repo: mark macro-resolved names unresolved and audit the override config.
- Lost session context: re-anchor on the active manifest and saved deliverable before changing findings.

## 5. Verifier Mapping

- scripts/audit_snapshot_pins.py enforces missing-content-digest, missing-as-of-timestamp, missing-snapshot-version, missing-row-count, and missing-source-reference as required patterns.
- Conditional blockers: floating-latest-reference and sliding-window-unpinned fire on unhashed latest paths and runtime macros without a pinned as-of timestamp.
- Every artifact is also checked for unresolved placeholders (TBD/TODO/FIXME) and a UTF-8 BOM; any blocker exits 1 fail-closed. The verifier audits declared pins and never downloads or mutates inputs.
