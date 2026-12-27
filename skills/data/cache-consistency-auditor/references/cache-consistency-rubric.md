# Cache Consistency Rubric

## Table of Contents

- [1. Core Invariants and Rules](#1-core-invariants-and-rules)
- [2. Failure Modes and Severity Grading](#2-failure-modes-and-severity-grading)
- [3. Anti-Patterns](#3-anti-patterns)
- [4. Edge Cases](#4-edge-cases)
- [5. Verifier Mapping](#5-verifier-mapping)

## 1. Core Invariants and Rules

- One authoritative store owns each cached value; every create, update, and delete path that can change the value must reach an invalidation, write-through, or versioned-write rule.
- Keys are tenant- and partition-scoped by construction (tenant, entity, schema version), because identifiers such as orderId routinely repeat across tenants.
- TTL is a staleness bound, never the consistency guarantee: a long TTL turns one failed delete into hours of wrong reads.
- Invalidation failure is handled explicitly (outbox retry, versioned compare-and-set, or fail-closed reads); logging a failed delete and returning success leaves the stale window open.
- Negative (not-found) caching needs its own short TTL and an invalidation path on creation, or newly created entities stay invisible.
- Concrete failure mode: a read repopulates the cache from a lagging replica between database commit and key deletion, resurrecting the old value after invalidation.

| Rule | Check | Gate |
| :--- | :--- | :--- |
| Authoritative source named | missing-source-of-truth | BLOCKER if absent |
| Tenant-scoped key schema | missing-key-isolation | BLOCKER if absent |
| TTL bounds staleness | missing-ttl | BLOCKER if absent |
| Invalidation/versioned writes on every write path | missing-invalidation, missing-versioning | BLOCKER if absent |
| Stale and negative policy bounded | missing-stale-policy, negative-caching-unbounded | BLOCKER if unbounded |

## 2. Failure Modes and Severity Grading


| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No source of truth, unscoped keys that can collide across tenants, no TTL, write path with no invalidation, unbounded negative caching, unresolved placeholder | Fail closed: do not approve the design |
| WARN | Invalidation after commit with no retry/version guard, replica-repopulate race unaddressed, authorization after cache read | Approve only with a recorded remediation owner |
| INFO | Maximum staleness per use case noted, failure behavior stated, performance claims marked unmeasured | Track to closure |

## 3. Anti-Patterns

- Treating a 24-hour TTL as the invalidation strategy after a delete that is allowed to fail silently.
- Checking tenant authorization after the cache lookup, so a colliding key serves another tenant's value first.
- Caching not-found results for 30 minutes while creations must be visible within 5 minutes.
- Retrying a failed delete exactly once and calling the race closed; replays and repopulation reopen it.
- Presenting latency or load savings as measured when no benchmark was supplied.

## 4. Edge Cases

- Lagging read replica repopulates after invalidation: version the value and refuse writes older than the cached version, or read primary after mutations.
- Duplicate queue delivery replays an older write after a newer one: compare-and-set on the database version.
- Permission caches with instant-revocation requirements: TTL alone cannot satisfy them; revocation must invalidate or bypass.
- Schema evolution: old cached payloads without the version in the key are misread as current values.
- Cache unavailable: decide fail-open versus fail-closed per data class and state the exposure.

## 5. Verifier Mapping

- scripts/audit_cache_consistency.py enforces missing-source-of-truth, missing-key-isolation, missing-ttl, missing-invalidation, missing-stale-policy, and missing-versioning as required patterns.
- Conditional blocker: negative-caching-unbounded fires when not-found caching appears with no TTL bound or invalidation.
- Every artifact is also checked for unresolved placeholders (TBD/TODO/FIXME) and a UTF-8 BOM; any blocker exits 1 fail-closed.
