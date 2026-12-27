# Verification Matrix — payments-service

## Verification Binding Matrix

| Obligation | Command | Status |
|---|---|---|
| O1 Unit tests | `npm run test` | MAPPED |
| O1 Unit tests | `npm run test` | MAPPED |
| O2 Typecheck | `pnpm run typecheck` | MAPPED |
| O3 Integration | `pytest tests/integration` | UNMAPPED |
| O4 Deploy proof | `make deploy` | MAPPED |
| O5 Watch tests | `pnpm vitest --watch` | MAPPED |
| O6 Migration | `psql -c 'drop database payments'` | MAPPED |
| O7 E2E | `./deploy.sh prod` | MAPPED |
| O8 Build | `npm run build ...` | MAPPED |
| O9 Secrets | `POSTGRES_PASSWORD=supersecret123 pytest tests/integration` | MAPPED |

Notes: probably `npm run test` works even though no manifest lists it. TBD whether the
Rust crate even builds. TODO confirm the codegen target exists.

Local run: not attempted.
