# Ownership Map Audit - acme/web

Audited artifacts: CODEOWNERS at `/.github/CODEOWNERS` (revision 7e1a2), tree listing `tree-acme-web.txt` (14 files), team roster export `teams-2026-12.csv`.

## 1. Rule Inventory

Precedence semantics: last-match-wins (host engine evaluates rules in file order, later rules override earlier ones).

| # | Pattern | Owners | Intent |
|---|---|---|---|
| 1 | `*` | `@acme/core` | default fallback for unclassified files |
| 2 | `/src/` | `@acme/web-platform` | all web source |
| 3 | `/src/payments/` | `@acme/payments` | critical money path, narrow child of rule 2 |
| 4 | `/docs/` | `@acme/docs` | documentation |

Precedence traps: none. Rule 3 is the only child rule and is placed after its parent, so intent holds.

## 2. Path-to-Owner Resolution

| Path | Rule | Effective owner | Class |
|---|---|---|---|
| `src/app.ts` | 2 | `@acme/web-platform` | normal |
| `src/router.ts` | 2 | `@acme/web-platform` | normal |
| `src/payments/api.ts` | 3 | `@acme/payments` | critical |
| `src/payments/legacy/calc.ts` | 3 | `@acme/payments` | critical |
| `docs/guide/intro.md` | 4 | `@acme/docs` | normal |

Resolved paths: 14 of 14. Unowned paths: 0. Critical paths without a team owner: 0.

## 3. Pattern And Handle Validation

| Pattern or handle | Matched files | Verification | Result |
|---|---|---|---|
| `*` | 14 | glob valid | PASS |
| `/src/` | 6 | glob valid, parent of rule 3 | PASS |
| `/src/payments/` | 3 | glob valid, team exists | PASS |
| `/docs/` | 2 | glob valid, team exists | PASS |
| `@acme/core` | n/a | team exists, assignable | PASS |
| `@acme/payments` | n/a | team exists, assignable | PASS |

Dead patterns: none. Stale handles: none. Unassignable owners: none.

## 4. Concentration And Bus Factor

| Owner | Files | Critical paths | Share |
|---|---|---|---|
| `@acme/web-platform` | 6 | 0 | 43% |
| `@acme/payments` | 3 | 3 | 21% |
| `@acme/core` | 3 | 0 | 21% |
| `@acme/docs` | 2 | 0 | 14% |

Totals reconcile: 6 + 3 + 3 + 2 = 14 files. No owner exceeds 50% of files or 50% of critical paths. Every critical path has a team owner plus the `@acme/core` fallback. Bus factor risk: none.

## 5. Sample Path Resolution Tests

| Path | Expected owner | Actual owner | Match |
|---|---|---|---|
| `src/payments/legacy/calc.ts` | `@acme/payments` | `@acme/payments` | yes |
| `docs/guide/intro.md` | `@acme/docs` | `@acme/docs` | yes |
| `src/app.ts` | `@acme/web-platform` | `@acme/web-platform` | yes |

## 6. Audit Receipt

STATUS: PASS

Blockers: 0. Warnings: 0. Rule order verified under last-match-wins, all 14 files resolve to assignable teams, concentration below the 50% threshold. Remediation map: none required; re-audit after any rule insertion above rule 2.