---
name: build-cache-graph-auditor
description: "Audit monorepo build graphs, incremental caches, and affected-only CI selection for stale-cache risk, incomplete transitive inputs, dependency cycles, and skipped dependent tests. Use when reviewing a monorepo, task runner, or CI cache configuration and needing evidence that cache keys cover every input and affected-only runs include dependents. Do not use for auditing Dockerfiles or CI security permissions, diagnosing flaky nondeterministic tests, auditing coverage gaps, or designing module boundaries from scratch."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "build-cache,monorepo-graph,affected-tests,cache-keys,ci-correctness"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Build Cache & Graph Auditor

Audit whether a monorepo build graph and its cache can be trusted: correct ordering, complete keys, verified restores, and affected-only selection that includes dependents. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Workspace or task-runner configuration declaring packages, tasks, and dependencies.
- CI cache configuration: key expression, restore keys, write policy per branch, and remote cache settings.
- Affected-only selection logic and the changed-file mapping.
- Recent incidents: stale artifacts, missed tests, cache corruption, or non-reproducible builds.

## Abstract Capability Contract

- `read_target` to inspect the build graph and cache configuration as supplied.
- `run_verifier` to execute `scripts/audit_build_cache.py` and record deterministic findings.
- `verify_state` to separate the declared key inputs from the inputs actually hashed.
- `emit_report` to deliver graded findings with the exact config location for each.

## Protocol

1. Reconstruct the task graph from configuration and confirm it is declared and acyclic, with a stated topological execution order.
2. Enumerate the cache key inputs and check each against the real build inputs: sources, transitive dependency outputs, lockfile, toolchain, runner, platform, and environment-affecting flags.
3. Check restore behaviour: digest recomputation, eviction on mismatch, and whether prefix restore keys can return partial artifacts.
4. Check the write policy: which branches write the shared cache, and whether feature branches are restricted to a scoped namespace.
5. Check affected-only selection: reverse dependency expansion, shared-configuration triggers, and recording of skipped projects.
6. Run the verifier, then grade every unresolved item as BLOCKER, WARN, or INFO with the concrete failure it permits.

## Failure Modes / Anti-Patterns

- Cache hit produced by a key that omits the lockfile or toolchain, so a build reuses a different dependency tree.
- Caching a package on its own sources while a dependency's output changed.
- Wildcard or constant cache key, which is indistinguishable from no cache at all.
- Restoring the newest matching archive and trusting its completeness.
- Affected-only runs that skip the dependents of a changed package, producing a false green.
- Feature branches writing the shared production cache, poisoning every later build.
- Placeholders (`TBD`, `TODO`, `FIXME`) left in a cache spec that CI already consumes.

## Worked Example

Input: "CI caches `node_modules` keyed on the commit SHA; affected builds run only the changed packages' tests."

Findings: `missing-toolchain-input` and `missing-lockfile-input` (the key ignores the dependency tree, so a lockfile bump reuses stale modules), `affected-missing-dependents` (consumers of a changed package never run), and `missing-restore-verification`. Repaired key: SHA-256 over task name, source hashes, transitive dependency outputs, lockfile, toolchain, runner version, and platform; affected set expanded through reverse dependency edges; restore verified by digest recomputation.

Fixture check: `fixtures/build-cache-good.md` passes with exit code 0. `fixtures/build-cache-bad.md` fails with `missing-task-graph`, `cache-key-wildcard`, `missing-lockfile-input`, `missing-transitive-inputs`, `missing-cycle-check`, `affected-missing-dependents`, `missing-restore-verification`, and `placeholder` blockers, exit code 1.

## Output Contract

- Graph verdict: declared or implicit, acyclic or not, execution order and concurrency model.
- Cache key audit table: input, present or missing, consequence if missing.
- Restore and write-policy verdict with corruption handling.
- Affected-only verdict including dependents and skipped-project evidence.
- Graded findings each tied to a concrete false-green or stale-artifact scenario.

## Verification Before Finishing

- Run `python scripts/audit_build_cache.py fixtures/build-cache-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_build_cache.py fixtures/build-cache-bad.md --format json --dry-run` and confirm exit code 1 with the blocker list above.
- Reconcile every blocker into the report with the config location that must change.
- Confirm `references/build-cache-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- The key expression is generated dynamically (a script or plugin) and its inputs cannot be read from configuration; request the generated expression instead of guessing.
- A stale-cache incident is suspected in production and reproducing it requires a cache purge; that is an operational action needing human authorization.
- Ownership of the build graph is split across teams and the graph cannot be reconstructed from one source of truth.

Do not use this skill for container image layers, infrastructure provisioning, or flaky test triage.

## Degraded-Mode Fallback

- If only CI logs are available, infer the key expression from log lines, mark every inferred field `inferred`, and state that configuration was not read.
- If the verifier cannot run, apply `references/build-cache-rubric.md` manually and state that the deterministic gate did not execute.
- If part of the graph is unavailable, audit the reachable subset and list unreachable packages as an explicit evidence gap.
- After lost session context, re-read the graph config and open findings before continuing.
