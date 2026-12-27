# Verification Binding Matrix — payments-service

Scope: repo at commit `a1b2c3`. Sources inspected: `package.json`, `Makefile`,
`pyproject.toml`, `.github/workflows/ci.yml`.

## Verification Binding Matrix

| Obligation | Command | cwd | Source | Exit | Status |
|---|---|---|---|---|---|
| O1 Schema lint | `python scripts/validate_openapi.py --spec api/openapi.yaml --ci` | repo root | `Makefile` target `openapi-check` + `.github/workflows/ci.yml` line 40 (cross-verified) | exit 0; non-zero on spec drift | MAPPED |
| O2 Typecheck (web-ui) | `pnpm run typecheck` | packages/web-ui | `packages/web-ui/package.json` script `typecheck` = `tsc --noEmit` | exit 0; refuses on type error | MAPPED |
| O3 Unit tests (web-ui) | `pnpm test` | packages/web-ui | `packages/web-ui/package.json` script `test` = `vitest run` | exit 0; non-zero on failing test | MAPPED |
| O4 Python unit tests | `python -m pytest -q` | repo root | `pyproject.toml` `[tool.pytest.ini_options]` testpaths | exit 0; non-zero on failure | MAPPED |
| O5 Generated-client drift | none found | repo root | checked `package.json`, `Makefile`, `.github/workflows/ci.yml`; no codegen target exists | n/a | UNMAPPED |
| O6 Integration suite | `pytest tests/integration -m postgres --maxfail=1` | repo root | `.github/workflows/ci.yml` line 88 | exit 0; blocked locally | BLOCKED_MISSING_PREREQ |
| O7 Rust crate tests | `cargo test -p core-parser` | repo root | `Cargo.toml` crate `core-parser` | exit 0; blocked locally | BLOCKED_MISSING_TOOLING |
| O8 Dev server smoke | `npm start` inside harness on port 4150, health probe then shutdown | repo root | `package.json` script `start` = `node server.js` | exit 0 on successful health probe | WATCH |
| O9 Database reset | `make reset-db` | repo root | `Makefile` target `reset-db` | not a check | DESTRUCTIVE_EXCLUDED |

## Execution order (fast to slow)

1. O1 schema lint — static, seconds.
2. O2 typecheck — packages/web-ui.
3. O3 unit tests — packages/web-ui.
4. O4 Python unit tests — repo root.
5. O6 integration — CI only.

O2 and O3 share the web-ui package and may run concurrently; O6 and O8 both bind
port 5432/4150 respectively and must never overlap.

## Prerequisites and missing tooling

- O6: needs a Postgres service and `POSTGRES_PASSWORD` supplied by the environment
  — never read or print the secret value.
- O7: `cargo` is not installed locally. Install through the official toolchain for the
  OS, then rerun. No remote installer is used here.
- O5: partial substitute offered — none claimed as drift coverage; owner must locate a
  codegen script or run the CI generation job externally.

## Local run status

Commands were mapped from files on disk; the auditor has not executed them.
Tag: [UNVERIFIED-LOCAL-RUN]. O7 is blocked, so no local green claim is made.
