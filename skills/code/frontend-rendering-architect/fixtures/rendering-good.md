# Rendering plan: storefront and account console

## Route inventory

| Route | Rendering mode | Data fetch timing | Cache key | Hydration boundary and failure behaviour |
| --- | --- | --- | --- | --- |
| `/pricing` | static, generated at build and on publish | build time | URL only; no personal data in the key | no hydration except a billing-period toggle client island |
| `/help/{slug}` | revalidated static with a 600s window | build time plus revalidation on publish | URL only | hydration boundary around the search box; error state falls back to the cached article |
| `/checkout` | server-rendered per request with a client-only payment island | request time for cart and totals | no-store; never cache by a shared key | hydration boundary on payment fields; loading skeleton plus retry when inventory is slow |
| `/console/{tenant}/invoices` | server-rendered per request, streaming for the table | request time, request-scoped session | cache key includes tenant and user; personal rows never edge-cached | loading skeleton per row group, error boundary per region, not-found state for a missing invoice |

## Rejected alternatives

- `/pricing`: rejected client-only rendering because crawlers would receive an empty root and price copy is indexable.
- `/console/{tenant}/invoices`: rejected static rendering rather than per-request because invoice data changes during the session.

## Auth and session handling

The session cookie is read only in the request handler; the console shell is rendered behind the gateway with a request-scoped session and no session data is exposed to the browser payload.

## Assumptions and provisional decisions

- Traffic volume is provisional: if peak traffic triples, the streaming table may need a queue.
- Article freshness is unverified until the editorial publish rate is measured.

## Verification and evidence

1. Verify initial HTML for `/pricing` with scripting disabled and confirm the price copy is present in source.
2. Verify tenant isolation by requesting the console route for two tenants and comparing cached bodies.
3. Verify the checkout shell with a delayed inventory response and confirm the retry message appears.
4. Verify the streaming table with a slow data source and confirm the heading renders before rows.
5. Evidence is recorded as saved response bodies plus a timestamp per check.
