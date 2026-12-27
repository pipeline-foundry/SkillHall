# Binding Matrix Rubric

Applies to the Markdown Verification Binding Matrix that binds abstract verification
obligations to concrete local commands.

## Severity model

- **BLOCKER** — the mapping cannot be trusted or is unsafe; deliverable is rejected.
- **WARN** — mapping is usable but incomplete or under-evidenced; fix before hand-off.
- **INFO** — observation only; never blocks.

## Required row contract (one row per obligation)

| Field | Requirement |
|---|---|
| Obligation | Unique, discrete check (unit tests, typecheck, schema validation, build). No compound rows. |
| Command | Exact runnable string. No placeholders, no invented targets, no ellipses. |
| Working dir | Repo root or package subdirectory; never blank for a mapped row. |
| Source | Project-controlled evidence: manifest path, script key, Makefile target, CI file with line. |
| Exit | Expected success code (0) and the failure signal relied upon. |
| Status | Exactly one evidence class from the list below. |

## Evidence classes

- `MAPPED` — command proven to exist in a cited project file.
- `PARTIAL_SUBSTITUTE` — closest verified equivalent; explicitly does not cover the obligation.
- `UNMAPPED` — no equivalent exists; candidate sources checked must be listed.
- `BLOCKED_MISSING_TOOLING` — command known, binary absent locally.
- `BLOCKED_MISSING_PREREQ` — command known, service/credential/env prerequisite absent.
- `DESTRUCTIVE_EXCLUDED` — target mutates data or infrastructure; excluded from verification.
- `WATCH` — long-running/interactive command; only usable inside a controlled harness.

## BLOCKER failure modes

1. **Invented command** — a target, script name, or flag absent from every cited manifest.
2. **Provenance-free mapping** — a command with no file/target/CI reference proving it exists.
3. **Missing exit contract** — mapped row without an expected exit code or failure signal.
4. **Status-free row** — obligation with no evidence class, so the reader cannot tell mapped from guessed.
5. **Destructive target mapped as a test** — `make deploy`, `reset-db`, `drop database`, `docker compose down -v`, `git reset --hard`, `rm -rf` used as verification.
6. **Placeholder left in** — `<script>`, `TBD`, `TODO`, `FIXME`, `???`, or trailing ellipsis inside a command.
7. **Interactive command presented as terminating** — watch-mode runners and dev servers listed as checks.
8. **Secret value inlined** — literal password/token/api-key values written into the matrix.
9. **Unmapped row with no candidates** — `UNMAPPED` without the sources actually inspected.
10. **Missing matrix** — no Verification Binding Matrix section, or a section with zero obligations.

## WARN failure modes

- Working directory blank, `?`, or an absolute machine path instead of repo-relative.
- Mapped obligations exist but no fast-to-slow execution order is given.
- No local-run evidence tag (`[UNVERIFIED-LOCAL-RUN]` / `[VERIFIED-LOCAL-RUN]`).
- No prerequisite or missing-tooling section when at least one row is blocked.
- Duplicate obligation identifiers.

## Anti-patterns

- "Probably `npm test` works" — inference substituted for manifest evidence.
- One row for "run all checks" that hides which obligation each command satisfies.
- `test:watch`, `vitest`, `--ui`, `--watch` accepted as pass/fail gates.
- Full-suite command used as the changed-module check, with no scoped variant.
- Monorepo row citing the root script when the package has its own.
- Production deploy, cleanup, or database reset offered as "proof it works".
- Substituting Python results for an unmapped Rust/Go obligation without a `PARTIAL_SUBSTITUTE` tag.

## Edge cases

- **Two sources agree** (Makefile target and CI step identical): cite both, mark cross-verified.
- **CI-only environment** (service container, secret): status `BLOCKED_MISSING_PREREQ`, offer unit-only exclusion tagged `PARTIAL_SUBSTITUTE`.
- **Monorepo with mixed package managers**: one row per package, lockfile-backed, never mixed.
- **Long-running server as smoke test**: allowed only with explicit port and shutdown, tagged `WATCH`.
- **No test runner anywhere**: report `UNMAPPED`; do not invent one, do not install one.
- **Script exists but is untested**: mapping may still be `MAPPED`; note that existence is not effectiveness.

## Acceptance

`audit_binding_matrix.py` exits 0 only when zero BLOCKER findings remain; WARN and INFO
never change the exit code but must be resolved or explicitly accepted.
