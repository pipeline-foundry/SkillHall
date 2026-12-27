# Rendering Mode Rubric

Concrete pass/fail criteria for a per-route rendering and hydration plan. Severity drives the verdict: any BLOCKER fails the plan, WARN items must be justified in the plan itself, INFO is context only.

## Table of Contents

- [Severity model](#severity-model)
- [Required plan blocks](#required-plan-blocks)
- [BLOCKER criteria](#blocker-criteria)
- [WARN criteria](#warn-criteria)
- [Failure modes and anti-patterns](#failure-modes-and-anti-patterns)
- [Edge cases](#edge-cases)

## Severity model

- **BLOCKER** - the plan cannot ship: a route has no mode, personalized output would be shared, auth data leaves the server, or the plan cannot be verified.
- **WARN** - the plan is actionable but incomplete: no rejected alternative recorded, no provisional labels, no measurable budget.
- **INFO** - descriptive facts (route count, modes used).

## Required plan blocks

1. Route inventory: one entry per route with a path, rendering mode, data-fetch timing, cache key, hydration boundary.
2. Mode rationale: why the chosen mode beat at least one rejected alternative.
3. Cache and personalization: cache key composition, vary dimensions, and what is never cached.
4. Auth and session handling: which data is request-scoped and stays server-side.
5. Failure states: loading, error, not-found, and slow-data behaviour per rendered shell.
6. Verification and evidence: named checks that can be run before delivery.
7. Assumptions: provisional decisions with the missing input that would change them.

## BLOCKER criteria

| Code | Fails when |
| --- | --- |
| `missing-route-inventory` | No route or matrix section listing route paths. |
| `route-without-rendering-mode` | A route entry carries no mode from the allowed vocabulary. |
| `missing-cache-isolation` | Caching is claimed with no cache key, vary dimension, or no-store rule for personal or tenant output. |
| `auth-data-not-server-scoped` | Auth or session data is planned without stating it stays server-scoped and off shared caches. |
| `missing-hydration-boundary` | Interactive behaviour is planned with no hydration boundary or client island. |
| `missing-failure-states` | Fewer than two of loading, error, not-found, slow-data, retry are defined. |
| `missing-verification-plan` | No verification or evidence step is described. |
| `unresolved-placeholder` | TBD, TODO, FIXME, XXX, PLACEHOLDER, or TKTK remains in the plan. |
| `utf8-bom` / `invalid-encoding` | The deliverable is BOM-prefixed or not valid UTF-8. |
| `empty-document` | The target has no content to audit. |

Allowed modes: static, revalidated static, server-rendered, streaming server-rendered, client-rendered, hybrid (islands, partial prerender).

## WARN criteria

| Code | Fails when |
| --- | --- |
| `missing-rejected-alternative` | No route records why an alternative mode was rejected. |
| `missing-provisional-labels` | No assumption or provisional label is present for unverified inputs. |

## Failure modes and anti-patterns

- Client-render by default for indexable content: crawlers and no-JS users receive an empty root.
- Shared cache key for authenticated HTML: one tenant sees another tenant's payload. Treat any personal or tenant-scoped HTML as no-store.
- Streaming every route "because it is modern": streaming only pays off when the shell is useful before data arrives.
- Hydration boundary shipped without a loading or error state: a failed data source blanks the shell.
- Auth token read in the browser for a server-rendered route: the first paint cannot be trusted and private data reaches the client.
- Deferring mode selection with a placeholder instead of recording a provisional decision and its trigger.

## Edge cases

- Route with both fresh and static regions: split into a cached shell plus a per-request fragment; record both keys separately.
- Personalization only in a header: keep the shell cacheable and move personalization to a client island with an explicit loading state.
- Revalidation without an invalidation trigger: state the publish or webhook event, not just the window.
- Offline or degraded network: name the fallback rendered when the data source is unreachable.
- Fourth locale or tenant added later: confirm the cache key includes it before shipping, not after.
