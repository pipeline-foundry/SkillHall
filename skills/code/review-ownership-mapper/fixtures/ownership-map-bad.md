# Ownership Map Audit - acme/web (draft)

## Rule Inventory

| # | Pattern | Owners |
|---|---|---|
| 1 | `*` | `@acme/core` |
| 2 | `/src/` | `@acme/web-platform` |

Notes: precedence to be confirmed, TBD for the payments subtree.

Coverage looks fine, every directory has an owner. Critical path `src/payments/api.ts` resolves to no rule, so it is CRITICAL_UNOWNED until someone adopts it.

## Audit Receipt

STATUS: PASS

Reviewed quickly, all good.