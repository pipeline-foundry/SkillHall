---
name: cache-consistency-auditor
description: Audit an existing cache design for source-of-truth alignment, tenant key isolation, invalidation and TTL policy, stale and negative caching, and concurrent update races. Use when a cache can return data that disagrees with the authoritative store or leaks across tenants. Do not use for HTTP or CDN latency tuning, capacity sizing, or benchmark-driven cache performance optimization.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Cache Consistency Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_cache_consistency.py` deterministic verifier, `references/cache-consistency-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Review cache consistency and isolation invariants against the authoritative store and failure paths, so a cached value can neither disagree with the source of truth nor leak across tenants.

## Inputs Expected

- Authoritative store and all write/delete paths that affect cached values
- Cache key schema, tenant/partition scoping, and value representation/versioning
- Invalidation, TTL, stale/negative caching, and refresh policy
- Concurrency model and cache-failure behavior

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_cache_consistency.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the decisions, findings or proposed work with evidence and next actions.

## Execution Protocol

1. Map the authoritative store and every create/update/delete path to cache reads, writes, and invalidations; flag write paths with no invalidation or version bump.
2. Inspect key composition for tenant/partition isolation, entity identity, representation/schema version, and collision risk; note where authorization happens relative to cache access.
3. Evaluate invalidation ordering and semantics: delete vs write-through vs versioned writes, commit timing, outbox/retry, and concurrent read-repopulate races.
4. Check stale and negative policy: maximum staleness per use case, TTL/refresh behavior, empty/not-found caching, and whether newly created entities can be hidden.
5. Trace failure and concurrency cases: cache unavailable, partial invalidation, retry, duplicate delivery, and lagging read replicas; determine fail-open/fail-closed and data exposure.
6. Separate consistency findings from performance tuning, label unmeasured performance claims as unverified, and produce prioritized findings with evidence and minimal remediation.

## Failure Modes / Anti-Patterns

- No authoritative source of truth, so write paths update the database while cached copies drift.
- Unscoped keys (bare orderId) colliding across tenants, with authorization checked only after the cache read.
- No TTL or invalidation on a write path, so one failed delete serves stale values for hours.
- Negative caching of not-found results with no bound, hiding newly created entities past the freshness target.
- Read-repopulate and replay races that resurrect old values after invalidation, with no version guard.
- Unresolved placeholders in a design presented for approval.

## Worked Example

Raw brief: "Orders show stale prices for hours after edits, and the key is just the order identifier. Review the cache design before the next release."

Design excerpt: Authoritative store named with every write path routed to invalidation, tenant-scoped key schema carrying schema version, 10-minute TTL bounding the stale-read policy, commit-then-delete with versioned writes and outbox retry, no negative caching, and fail-closed behavior on invalidation failure.

Fixture check: given `fixtures/cache-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/cache-bad.md` (unscoped shared key, writes left in cache, unbounded not-found caching, no TTL/invalidation/versioning, TODO owner) it emits `RESULT: FAIL` with `missing-source-of-truth`, `missing-key-isolation`, `missing-ttl`, `missing-invalidation`, `missing-stale-policy`, `missing-versioning`, `negative-caching-unbounded`, `placeholder`, exit code 1.

## Output Contract

- Prioritized findings with severity, evidence, violated invariant, and minimal remediation
- Key/isolation and invalidation-path matrix, including commit ordering and race window
- Stale/negative policy decisions with unresolved assumptions
- Explicit out-of-scope notes for performance tuning and unmeasured claims

## Verification Before Finishing

- Run `python scripts/audit_cache_consistency.py <target.md> --format text --dry-run` on the draft cache design note and confirm exit code 0 (source of truth, tenant-scoped keys, TTL, invalidation, stale policy, and versioning all stated, negative caching bounded).
- Re-run with `--format json` for a machine-readable finding list.
- Run the repository skill linter (lint_skill.py) with strict-quality enabled and confirm PASS with zero blockers and warnings before finishing.
- Confirm every path cited here exists on disk: `scripts/audit_cache_consistency.py`, `references/cache-consistency-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if the authoritative write paths or key schema cannot be established from supplied material, if a cross-tenant leak is confirmed in the design, or if the request is only performance tuning; produce a provisional audit listing the missing evidence instead of assuming consistency.

**Degraded mode:** if code is unavailable, audit the stated design and failure cases marking each finding design-level; if only a snippet exists, restrict findings to observable key, TTL, and invalidation behavior and request the missing write paths. After lost session context, re-read the supplied design and current decisions before continuing.

## Gotchas

- TTL bounds staleness; it never guarantees freshness, and a 24-hour TTL makes a single failed delete a full day of wrong reads.
- A key built from a per-tenant-repeating identifier is a collision waiting for its second tenant, however unique it looks in tests.
