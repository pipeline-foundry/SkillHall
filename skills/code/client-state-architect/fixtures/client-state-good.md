# Orders Page State Design

## State ownership

| State | Owner | Source |
| :--- | :--- | :--- |
| order list | server state | `GET /orders?status={filter}` via query cache |
| active filter | URL state | `?status=` search param, single source of truth |
| pagination cursor | URL state | `?cursor=` search param |
| modal open | client state | local component state |
| selected row | client state | local component state |
| list totals | derived state | computed from the server list, never stored |
| optimistic row edits | server state | mutation with optimistic update |

## Ordering and stale responses

Every list fetch carries a request sequence number. A response is applied only if its sequence is the latest for that query key; earlier in-flight requests are aborted with an AbortController when the filter changes. Stale responses are dropped rather than written into the cache.

## Mutation and invalidation

When an order mutation succeeds, the query cache for orders is invalidated and refetched once; the optimistic row is replaced with the server response.

## Optimistic update and rollback

Row edits are optimistic: the cache is patched immediately, and on error the previous cache snapshot is restored with a visible error state.

## Reset on logout and tenant switch

Logout and tenant switch clear the entire query cache and store, reset URL state, and drop any in-flight requests. This is enforced in a single reset function called by the auth boundary, so no tenant can read another tenant's cached rows.

## Loading, error, and navigation

Loading state renders skeleton rows; error state renders a retry action; empty state renders guidance. Back navigation restores the filter from the URL and refetches only if data is older than the stale time. Unmount aborts in-flight requests.
