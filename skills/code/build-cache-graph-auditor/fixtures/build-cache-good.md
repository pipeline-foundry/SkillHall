# Monorepo Build Graph and Cache Spec

## Task graph

The workspace declares an explicit dependency graph in `workspace.json`: each package lists `depends-on` edges, and the runner executes a topological order. The graph is validated as acyclic on every CI run; a cycle fails the build before any task executes.

## Cache key

The cache key is a SHA-256 over: the task name, the source file hashes of the package, the resolved dependency hashes of every transitive input, the lockfile (`pnpm-lock.yaml`), the toolchain version from `.nvmrc`, and the runner version. Computed content hashes are the only key material; no wildcard participates in the key.

## Restore verification

After restoring a cache entry the runner recomputes the manifest digest and compares it with the stored digest. A mismatch is treated as a cache corrupt event: the entry is evicted, the task re-executes, and a metric is emitted.

## Affected-only selection

CI computes affected projects from the changed files and expands the set through reverse dependency edges, so every dependent package is rebuilt and tested even when its own sources did not change. Tasks outside the affected set are skipped with the reason recorded.

## Write policy

Main and release branches write the shared cache; feature branches are read-only against it and write only to a branch-scoped cache namespace, so a feature branch cannot poison main.
