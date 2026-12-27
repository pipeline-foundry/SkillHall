# Build Cache and Graph Rubric

## Table of Contents

- [1. Graph Ordering](#1-graph-ordering)
- [2. Cache Key Completeness](#2-cache-key-completeness)
- [3. Affected-Only Correctness](#3-affected-only-correctness)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Graph Ordering

- The workspace declares an explicit task or package dependency graph with `depends-on` edges; directory listing order is not a build order.
- The graph is validated as acyclic before execution. A cycle makes the execution order non-deterministic and must fail the build, not warn.
- Topological execution is stated explicitly, with the concurrency model (how many independent tasks run at once).

## 2. Cache Key Completeness

- The cache key is a content hash over the task inputs: sources, transitive dependency outputs, lockfile, toolchain and runtime version, and runner version.
- Omitting the lockfile or toolchain produces a cache hit against a different dependency tree or compiler, which is the classic stale-artifact bug.
- Transitive inputs must be included. Caching a package on its own sources while ignoring a dependency's changed output silently reuses an outdated build.
- A wildcard or constant cache key (`cache key = *`) is a cache in name only: it hands every build an arbitrary artifact.
- Restore must be verified: recompute the digest after restore and evict on mismatch. Prefix restore keys without an integrity check can return a partially matching artifact.
- Shared write caches need a read/write split: feature branches read a stable namespace and write only to a branch-scoped one.

## 3. Affected-Only Correctness

- Affected-only selection is computed from changed files, then expanded through reverse dependency edges. Selecting only the changed packages skips their consumers and produces green CI on a broken dependency.
- Skipped projects and the reason for skipping are recorded, so a reviewer can see what did not run.
- Changes to shared build tooling, lockfiles, and root configuration must mark the entire workspace affected.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No declared graph; wildcard or constant cache key; cache key without lockfile or toolchain; affected-only selection that omits dependents; no restore verification | Block merge; the build result is not trustworthy |
| WARN | Acyclic check missing; shared write cache without a branch split; runner version absent from the key; skipped reasons unrecorded | Resolve before widening cache scope |
| INFO | Key algorithm unstated; cache eviction policy missing; remote cache vendor unspecified | Track to closure |

## 5. Anti-Patterns

- "Assume the cache is always fresh": freshness is a property to verify, not to assert.
- Restoring the newest matching archive and trusting its completeness.
- Building every workspace folder in directory order and calling it a graph.
- Cache keys keyed on a commit SHA only, so a retried pipeline rebuilds everything and a rebase invalidates everything.
- Running affected tests only for changed packages, then declaring the monorepo green.
- Placeholders (`TBD`, `TODO`, `FIXME`) in a cache or graph spec that CI already consumes.

## 6. Edge Cases

- Generated code: the generator version belongs in the key, not only the generated output hash.
- Environment variables that change compilation (feature flags, `NODE_ENV`) must be key inputs or the cache will leak between environments.
- Test caches with recorded fixtures: fixture files are inputs and belong in the key.
- Cross-OS caches: the platform identifier belongs in the key; a Linux artifact must never be restored on Windows.
- Cache poisoning recovery: eviction and a full rebuild procedure must exist when corruption is detected.
