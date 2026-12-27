---
name: individual-module-designer
description: Design and audit a single module's production specification, covering its single responsibility, public API surface, public/internal boundary, state ownership and mutation limits, error contract, injected dependencies, and public-API test plan. Use when implementing, refactoring, or reviewing one module in isolation, or when checking a module spec for leaked internals, untestable construction, and undocumented shared state. Do not use for whole-system architecture or module-boundary design, prose editing, runtime performance tuning, dependency-upgrade planning, or rewriting existing test assertions.
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Individual Module Designer

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_module_design.py` deterministic verifier, `references/module-design-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Design or audit the specification for exactly one module: its responsibility, public API,
public/internal boundary, state ownership, error contract, injected dependencies, and tests.

## Inputs Expected

- The module source, exported interface, or proposed design text.
- Its callers, dependencies, and expected invariants.
- Compatibility, ownership, and testing constraints.
- Known failure modes, edge cases, and invalid inputs.

## Abstract Capability Contract

- `read_target` to read the module, its interface, and the supplied constraints.
- `run_verifier` to execute `scripts/audit_module_design.py` and record deterministic findings.
- `search_corpus` to locate callers and dependency usage before judging compatibility.
- `verify_state` to keep observations separate from assumptions.
- `emit_report` to deliver the module diagnosis in the declared output contract.

## Execution Protocol

1. State the module's single responsibility in one sentence, naming what it consumes and what it decides.
2. Enumerate the public API: inputs, outputs, raised errors, and invariants per exported symbol.
3. Separate public API from internal structure; name every internal structure as private.
4. Map state ownership and mutation boundaries; state which calls may mutate which state.
5. Define the error contract: every reachable failure path and whether it raises, returns, or reports.
6. Name each dependency, classify it required or optional, and require injection over internal construction.
7. Record edge cases and invalid inputs, then specify unit and contract tests against the public API only.
8. Propose a reversible refactor or migration plan, one shippable step at a time.
9. Re-run the verifier and confirm zero blockers before presenting the spec as implementable.

## Failure Modes / Anti-Patterns

- Responsibility stated as "utilities" or as two unrelated verbs joined by "and".
- Public API that leaks an internal cache dictionary, SQL connection, or mutable bucket map.
- Construction that reads global state or writes to the filesystem, making the module untestable in isolation.
- State mutated without a named owner, so behaviour depends on execution order.
- Error paths reachable from the public API but absent from the contract, or swallowed silently.
- Dependencies constructed internally, so test doubles cannot replace them.
- Test plans that assert private fields or internal call order instead of observable behaviour.
- Leaving `TBD`/`TODO`/`FIXME` placeholders in a spec presented for implementation.

## Worked Example

Raw input: "The module exposes its internal cache dictionary and SQL connection directly."

Diagnosis excerpt: responsibility unstated, so the spec is not implementable yet.
Boundary defect: `[CRITICAL]` the public API leaks an internal cache dictionary and a raw SQL connection,
so every caller couples to the storage layout; fix by exposing an immutable `Decision`-style value object
or a narrow interface, keeping the dictionary private.
Dependencies: the connection must be injected, not constructed inside the module.
Unresolved: `[UNCERTAIN]` ownership boundary — who declares the cache private is the author's ruling.

Fixture check: given `fixtures/module-design-good.md` the audit emits `RESULT: PASS`, exit code 0.
Given `fixtures/module-design-bad.md`, `fixtures/leaky-public-api.md`, or `fixtures/untestable-module.md`
it emits `RESULT: FAIL` with `leaked-internal-structure`, `undocumented-shared-state`, and the
missing-section blockers, exit code 1.

## Output Contract

```markdown
## Module diagnosis - <module>

### 1. Responsibility
- single sentence

### 2. Public API
| Function | Inputs | Outputs | Errors | Invariants |

### 3. Boundary and state
- public/internal separation, state owner, mutation boundaries

### 4. Defects
| Severity | Location | Defect | Why it breaks | Fix |

### 5. Test plan
- unit and contract tests against the public API

### 6. Unresolved
- [UNCERTAIN] items needing the author's ruling
```

Severity tags: `[CRITICAL]` breaks the module contract, `[LOGIC]` weakens the design,
`[UNCERTAIN]` needs a ruling.

## Verification Before Finishing

- Run `python scripts/audit_module_design.py <spec.md> --format text --dry-run` on the specification and confirm exit code 0: responsibility, public API, internal boundary, state ownership, error contract, dependency injection, and test plan all present, with no leaked internals, no placeholder, and no UTF-8 BOM.
- Re-run with `--format json` for the machine-readable finding list and blocker count.
- Confirm every path cited here exists on disk: `scripts/audit_module_design.py`, `references/module-design-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/module-design-good.md`, `fixtures/module-design-bad.md`, `fixtures/leaky-public-api.md`, `fixtures/untestable-module.md`.
- Apply `references/module-design-rubric.md` severity classes to any finding the verifier cannot decide deterministically.

## Stop / Escalate / Degraded Mode

`STOP` if the module's responsibility is unclear, overloaded, or contradicts its exported behaviour;
report the missing statement rather than inventing one. `STOP` if the public API cannot be determined
from the source, and emit `[CRITICAL] api: public API cannot be determined`.
`ESCALATE` when compatibility, ownership, or testing constraints conflict, using:
`[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <refs> | REQUIRED_DECISION: <text>`.
Never invent behaviour that is absent from the supplied material.

**Degraded mode:** if the spec carries only a one-line module description, publish a provisional
diagnosis that reports every absent section as a blocker instead of assuming content; if tests cannot
run, emit `[UNVERIFIED-TEST]` per unrun check; if a table cannot be rendered, emit tagged plain lines
`DEFECT: <severity> | MODULE: <name> | DETAIL: <text>`.

## Gotchas

- A module that is "tested" only through its callers has no public-API test plan; the contract test is still missing.
- An invariant nobody can falsify with a test is documentation, not an invariant.
- A private structure handed back to one "trusted" caller is still a leaked boundary.
