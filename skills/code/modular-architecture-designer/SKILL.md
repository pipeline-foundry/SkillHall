---
name: modular-architecture-designer
description: Design and review modular software architecture, boundaries, interfaces, and dependency direction. Use when splitting systems into modules, defining public APIs, or auditing coupling and cohesion. Do not use to implement features, edit prose, or judge runtime performance.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Modular Architecture Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_module_boundaries.py` deterministic verifier, `references/module-boundary-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Design module boundaries and interfaces so each module has one clear responsibility, a stable public API, and dependencies that point inward. Audit coupling, cohesion, ownership, and evolution risk. This skill does not implement features, edit prose, or judge runtime performance.

## Inputs Expected

- The system description, repository layout, or module under review.
- Existing interfaces, dependency manifests, and test boundaries.
- Target deployment, team ownership, and compatibility constraints.
- Any known hot paths or stability requirements.

## Abstract Capability Contract

- `read_target` to read the smallest relevant module, manifest, or design span.
- `run_verifier` to execute `scripts/audit_module_boundaries.py` and record deterministic structure and import findings.
- `verify_state` to assert dependency direction, API stability, and test coverage, and to separate observed from assumed edges.
- `emit_report` to deliver the architecture diagnosis in the declared format.

## Execution Protocol

1. Identify the system's primary responsibilities and user-facing outcomes before naming any module.
2. Propose module boundaries aligned with ownership and change frequency, not with file layout.
3. Define each module's public API, inputs, outputs, invariants, and what stays internal.
4. Map dependencies and confirm they point toward stable core modules; name every forbidden edge.
5. Flag high coupling, low cohesion, circular dependencies, and leaky abstractions.
6. Check testability: each module must be testable in isolation without the whole application.
7. Check evolution: versioning, deprecation, and migration paths for public interfaces.
8. Propose a migration plan with incremental, reversible steps.
9. Identify modules that should be merged, split, or extracted.

## Failure Modes / Anti-Patterns

- Circular imports between modules, leaving neither testable alone.
- Public API exposing internal row objects, query strings, or storage schemas.
- Fat shared "utils" module that every module depends on and that depends on nothing.
- Boundaries drawn by file layout rather than responsibility and change frequency.
- Core module depending on a volatile UI or framework module.
- Module testable only by booting the full application.
- Migration described as a big-bang rewrite with no rollback.

## Worked Example

Raw brief: "Audit our order service. `orders` imports `billing`, `billing` imports `orders`, neither can be tested without the other. `billing.public` returns raw DB row objects."

Diagnosis excerpt: Authority is a layered core with `orders` and `billing` as peers. Circular dependency `orders <-> billing` is CRITICAL: extract the shared `Order` entity into a `domain` module that both depend on, so both remain independently testable. Leaky abstraction in `billing.public` is CRITICAL: replace row objects with a stable `Invoice` interface and keep SQL behind the module. Dependency direction: `domain <- orders`, `domain <- billing`, and `orders -> billing` forbidden. Migration: step 1 extract `domain`, step 2 dual-publish both APIs, step 3 remove the cross-import; each step reversible.

Fixture check: given `fixtures/module-boundary-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/module-boundary-bad.md` (circular import, leaky public API, no declaration of direction) it emits `RESULT: FAIL` with `circular-dependency`, `leaky-abstraction`, and `missing-public-api`, exit code 1.

## Output Contract

- Module map: module, responsibility, public API, depends on.
- Defects ranked with severity BLOCKER, WARN, INFO, each with location, why it breaks, and the fix.
- Dependency direction listing every allowed and forbidden edge.
- Migration plan with step, change, risk, and rollback.
- Unresolved items needing the author's ruling.
- The verifier exit code and the exact command used.

## Verification Before Finishing

- Run `python scripts/audit_module_boundaries.py <design.md> --format text --dry-run` and confirm exit code 0.
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every cited path exists: `scripts/audit_module_boundaries.py`, `references/module-boundary-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/module-boundary-good.md`, `fixtures/module-boundary-bad.md`.

## Stop / Escalate and Degraded Mode

STOP if the system description or dependency graph is missing, so no boundary claim is defensible. STOP if a proposed boundary would break a required compatibility constraint. ESCALATE if ownership or deployment constraints conflict.

Escalation payload: `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <refs> | REQUIRED_DECISION: <text>`.

**Degraded mode:** if tables fail, emit plain tagged lines `DEFECT: <severity> | MODULE: <name> | DETAIL: <text>`; if the system is too large, audit one module per pass and merge the map; if dependency data is unavailable, mark edges `[UNVERIFIED-DEP]` and never infer direction. After lost session context, re-read the supplied design and current decisions before continuing.

## Gotchas

- A shared "utils" module usually hides two unrelated responsibilities; split before claiming low coupling.
- An interface that returns storage rows is not an abstraction, whatever its name.