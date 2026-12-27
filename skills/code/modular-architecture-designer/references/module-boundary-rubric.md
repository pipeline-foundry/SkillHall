# Module Boundary Rubric

Severity scale: **BLOCKER** (architecture undeliverable as described), **WARN** (design weakness), **INFO** (note).

## Required Sections

| Check | Severity | Passing evidence |
| --- | --- | --- |
| Module boundaries named | BLOCKER | module list with one responsibility each |
| Public API per module | BLOCKER | inputs, outputs, invariants per module |
| Dependency direction | BLOCKER | allowed/forbidden edges listed |
| Testability statement | BLOCKER | each module testable in isolation |
| Migration plan | WARN | incremental steps with rollback |
| Ownership mapping | WARN | module to owning team |

## Structural Failures

- Circular dependency between two modules: BLOCKER, neither is testable alone.
- Core module importing a volatile UI, framework, or presentation module: BLOCKER.
- Public API returning internal storage rows, SQL strings, or ORM entities: BLOCKER.
- Module reachable only by booting the full application: BLOCKER.
- Single module holding unrelated responsibilities at different change rates: WARN.
- God "utils" module depended on by everything: WARN.

## Interface Failures

- Public API with no documented invariants: WARN.
- Interface shaped by the current database schema rather than the domain: WARN.
- No versioning or deprecation path for a consumed public interface: WARN.
- Interface accepting unbounded free-form maps instead of typed fields: INFO.

## Anti-Patterns

- Boundary drawn along file or folder layout with no responsibility test.
- "Layered" claimed in prose while the edges prove otherwise.
- Migration described as a rewrite with no rollback step.
- Coupling measured by import count alone, ignoring transitive fan-in.

## Edge Cases

- Two modules that legitimately share an entity: extract the entity, keep both dependent on it.
- Dependency cycles of length three or more: report the smallest extractable shared unit.
- Plugin or extension points: direction must be inverted so the core does not import plugins.
- Monorepo package that is public but unowned: flag ownership as unresolved rather than inventing one.
- Generated code: exclude from boundary judgement but name it as excluded.

## Review Order

1. Responsibilities and boundaries.
2. Public APIs and invariants.
3. Dependency direction and cycles.
4. Testability.
5. Evolution and migration.
6. Ownership.

## Placeholders

Any `TBD`, `TODO`, `FIXME`, or `XXX` in a diagnosis section is a BLOCKER: an unresolved decision presented as a design.