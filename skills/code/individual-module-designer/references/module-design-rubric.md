# Individual Module Design Rubric

## Table of Contents

- [1. Responsibility Rules](#1-responsibility-rules)
- [2. Public API Surface](#2-public-api-surface)
- [3. Public/Internal Boundary](#3-publicinternal-boundary)
- [4. State Ownership and Mutation](#4-state-ownership-and-mutation)
- [5. Error Contract](#5-error-contract)
- [6. Dependencies and Injection](#6-dependencies-and-injection)
- [7. Test Plan for the Public API](#7-test-plan-for-the-public-api)
- [8. Severity Classes](#8-severity-classes)
- [9. Edge Cases](#9-edge-cases)

## 1. Responsibility Rules

- The module states one responsibility in a single sentence: a noun phrase naming the decision or transformation it performs, not a list of activities.
- Responsibility is testable: the sentence names inputs it consumes and the outcome it decides or produces.
- Concrete failure modes: responsibility expressed as "utilities" or "helpers"; two unrelated verbs joined by "and"; responsibility stated only as an inheritance relationship.
- Anti-pattern: a module whose stated responsibility differs from what its exported functions actually do.

## 2. Public API Surface

- Every exported function or type is listed with inputs, outputs, raised errors, and invariants.
- Inputs are typed and constrained, outputs are described at the contract level rather than by internal representation.
- Invariants are stated as checkable conditions, one per line, and must hold before and after every public call.
- Concrete failure modes: exported symbol undocumented; return type described as "object" or "whatever the caller needs"; invariants that cannot be falsified by a test.

## 3. Public/Internal Boundary

- The specification separates what callers may depend on from what may change freely; internal structures are named as private.
- The public API must not return or accept a mutable internal structure, a live connection, a cache handle, or a raw database object; it exposes values or narrow interfaces instead.
- Anti-pattern: a module that exposes its internal cache dictionary, its SQL connection, or its mutable bucket map directly to callers, so every caller becomes coupled to the storage layout.
- Concrete failure mode: a change to an internal field silently breaks callers who reached through the leak.

## 4. State Ownership and Mutation

- The spec names which object owns each piece of mutable state and which calls are allowed to mutate it.
- Mutation boundaries are explicit: construction may not perform side effects such as reading global state or writing to the filesystem.
- Anti-pattern: a module that reads global state or mutates shared state without documenting ownership, making behaviour depend on execution order.
- Concrete failure mode: two instances interfere through shared mutable state, so the module is not independently testable.

## 5. Error Contract

- Every failure path the module can produce is enumerated: raised errors, returned error values, or logged-and-continued behaviour, with one choice stated.
- Errors carry enough context to identify the failing key, input, or dependency without leaking secrets.
- No silent swallowing: a bare catch that discards the cause is a defect.
- Concrete failure mode: an error path reachable from the public API that is absent from the contract.

## 6. Dependencies and Injection

- Each external dependency is named, classified as required or optional, and injected rather than constructed internally.
- The module remains constructible with test doubles for every injected dependency.
- Anti-pattern: constructing a database client, clock, or filesystem path inside the module; reading configuration implicitly at import time.
- Concrete failure mode: a dependency only satisfiable in production, so the module cannot be exercised in isolation.

## 7. Test Plan for the Public API

- One test per invariant, per documented error path, and per documented edge case, expressed against the public API only.
- Contract tests assert observable behaviour, never private attributes or internal call order.
- Each planned test names the input, the expected observable outcome, and the assertion that proves it.
- Concrete failure mode: a test plan that asserts internal fields, so refactoring breaks tests that should not care.

## 8. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing responsibility, public API, internal boundary, state ownership, error contract, dependency injection, or test plan; leaked internal structure; unresolved placeholder; UTF-8 BOM | Reject the spec; do not implement against it |
| WARN | Missing invariants, missing documented edge cases, refactor plan absent, mutation boundaries implied rather than stated | Fix before implementation starts |
| INFO | Naming preferences, ordering of sections, optional diagram requests | Track, non-blocking |

## 9. Edge Cases

- One-sentence module description supplied with no code → audit covers responsibility only; report absent sections as blockers rather than inventing them.
- Module with zero exported symbols → the public API section must state that explicitly, not be omitted.
- Generated or vendored module → still requires ownership, error contract, and test plan before modification.
- Module wrapping a single external call → dependency injection and error contract still block; skip nothing.
- Lost session context → re-read the supplied spec and the verifier findings before continuing.
