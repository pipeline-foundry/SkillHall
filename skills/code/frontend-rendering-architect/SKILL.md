---
name: frontend-rendering-architect
description: "Chooses server, static, or client rendering per route from data freshness, SEO, auth, interaction, caching, and failure constraints, with hydration and fallback boundaries. Use when planning or diagnosing a route's rendering and hydration behaviour; do not use for framework or version selection, component API design, or client state ownership."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Frontend Rendering Architect

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_rendering_plan.py` deterministic verifier, `references/rendering-mode-rubric.md` domain rubric, oracle fixtures). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Assign a rendering and hydration mode to every route from concrete delivery constraints, then prove the assignment against a deterministic audit before delivery.

## Use when ... Do not use for ...

Use when:

- Planning or auditing a new route or a route set across static, revalidated static, server-rendered, streaming server-rendered, client-rendered, or hybrid output.
- Diagnosing lost crawlable HTML, cross-tenant HTML leakage, hydration mismatch, or a blank shell after a slow data source.
- Deciding where a fetch belongs (build, request, or client) and what the cache key must contain.

Do not use for:

- Framework, bundler, or version selection.
- Component API or design-token decisions.
- Client state ownership, global stores, or form-state architecture.
- Backend data modelling, indexing, or API contract design.

## Inputs Expected

- Route inventory with data source, freshness cadence, indexability, and auth needs per route.
- Caching topology, personalization rules, and traffic assumptions.
- Interaction, offline, and failure requirements per rendered shell.
- Stated or measured HTML, TTFB, hydration, and cache-hit constraints.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, route list, and binding constraints.
- `run_verifier` to execute `scripts/audit_rendering_plan.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the per-route matrix, boundary decisions, and open items with evidence.

## Protocol

1. Classify each route by public indexability, per-user data, write density, freshness window, and cacheability.
2. Assign one mode per route: static, revalidated static, server-rendered, streaming server-rendered, client-rendered, or hybrid; record the rejected alternative and why it lost.
3. Place each fetch at build, request, or client time according to the mode; keep secrets, session cookies, and authorization checks server-side.
4. Define a hydration boundary plus loading, error, not-found, and slow-data behaviour for each rendered shell.
5. Specify cache keys, vary dimensions, and revalidation triggers so personal or tenant data cannot be shared; split personalization out of cacheable shells.
6. Write the verification steps: initial HTML inspection with scripting disabled, tenant A/B cache isolation, hydration mismatch check, and a delayed or failed data source.
7. Label decisions provisional where traffic, auth, or data contracts are unverified instead of inventing assumptions.

## Failure Modes

- Client-only rendering for indexable content: crawlers and no-JS users receive an empty root.
- Shared cache key for authenticated HTML: one tenant receives another tenant's payload.
- Streaming every route for novelty: latency improves only when the shell is useful before data.
- Hydration boundary without loading or error states: a failed fetch blanks the whole shell.
- Session token read in the browser for a server-rendered route: first paint is untrusted and private data leaks.
- Fetch placed at build time for data that changes per user.
- Placeholders such as TBD, TODO, or FIXME left in the delivered matrix.

## Worked Example

Brief: "A public pricing page changes weekly; an account console shows per-tenant income data. Marketing wants crawlable HTML and fast first paint; the console must never leak one tenant's HTML to another."

Plan excerpt: `/pricing` is static, generated at build and on publish, cached by URL only, with no hydration except a billing-period toggle client island. `/console/{tenant}/invoices` is server-rendered per request with the request-scoped session, the cache key includes tenant and user, and personal rows are never edge-cached. Rejected alternative: client-only rendering for `/pricing` (empty root for crawlers) and static rendering for the console (invoice data changes mid-session). Verification: price copy present in source with scripting disabled; tenant A and tenant B responses differ; a delayed inventory response still renders the shell with a retry message.

Fixture check: `fixtures/rendering-good.md` audits to `RESULT: PASS` with exit code 0; `fixtures/rendering-bad.md` audits to `RESULT: FAIL` with `route-without-rendering-mode`, `missing-cache-isolation`, `auth-data-not-server-scoped`, `missing-failure-states`, `missing-verification-plan`, and `unresolved-placeholder`, exit code 1.

## Output Contract

- Per-route rendering matrix: path, mode, data-fetch timing, cache key, hydration boundary.
- Rejected alternatives with the constraint that decided each choice.
- Cache and personalization rules, including what is never cached.
- Failure-state table per rendered shell: loading, error, not-found, slow data.
- Verification steps with the evidence each step produces.
- Open assumptions and provisional decisions with the missing input named.

## Verification Before Finishing

- Run `python scripts/audit_rendering_plan.py <plan.md> --format text --dry-run` and confirm `RESULT: PASS` with exit code 0: every route has a mode, cache isolation is stated, auth data stays server-scoped, two or more failure states exist, a verification step exists, and no placeholder remains.
- Re-run with `--format json` for a machine-readable finding list; confirm `blocker_count` is 0.
- Confirm every path cited here exists on disk: `scripts/audit_rendering_plan.py`, `references/rendering-mode-rubric.md`, `fixtures/rendering-good.md`, `fixtures/rendering-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Report counts only from the verifier output; never state a passing audit that was not executed.

## Stop / Escalate / Degraded Mode

STOP and escalate when:

- A cache design would mix tenant or user data and no isolation contract exists.
- A route needs authenticated first paint but the server data contract is unavailable.
- Shared-shell hydration or error-boundary ownership is unassigned.
- The request asks for secret exposure, cache poisoning, or cross-tenant access to prove a point; decline and return the plan instead.

## Degraded-Mode Fallback

- If traffic, freshness, or latency data is missing, deliver a provisional matrix and state which decisions depend on those inputs.
- If server data access is unavailable, isolate the affected route as client-only with its SEO and first-paint limits stated explicitly rather than changing the whole application.
- If a test environment is unavailable, mark the verification step as pending with the evidence still owed; never claim a live result.
- After lost session context, re-read the supplied route list and current decisions before continuing; re-anchor on the existing matrix instead of regenerating it.

## References

- `references/rendering-mode-rubric.md` - severity model, BLOCKER/WARN criteria, anti-patterns, edge cases.
- `fixtures/trigger-suite.json`, `fixtures/eval-suite.json` - trigger and eval suites.
