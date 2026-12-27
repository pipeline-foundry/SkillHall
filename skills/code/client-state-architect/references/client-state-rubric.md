# Client State Rubric

## Table of Contents

- [1. State Ownership](#1-state-ownership)
- [2. Async Ordering and Invalidation](#2-async-ordering-and-invalidation)
- [3. Lifecycle, Reset, and Multi-Tenancy](#3-lifecycle-reset-and-multi-tenancy)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. State Ownership

- Every piece of state is classified once: server state, URL state, client/UI state, or derived state. A prose paragraph is not enough; the design carries an ownership table that can be diffed in review.
- Server data has exactly one owner (the query cache). Copying the same response into a second global store produces two truths and guaranteed drift.
- URL state (filter, sort, pagination, selected id) is deep-linkable and is the single source of truth for anything a user would expect to share or bookmark.
- Derived state is computed, never stored. Storing a computed total alongside its inputs invites updates that touch one and not the other.

## 2. Async Ordering and Invalidation

- Overlapping requests are ordered explicitly: request sequence numbers, `AbortController` on key change, or a latest-wins rule keyed to the query key. "Responses arrive in order" is an assumption, not a design.
- A stale response that arrives after the filter changed must be dropped, not written into the cache.
- Every mutation names what it invalidates and when (on success, before navigation, or both). Missing invalidation is the mechanism behind "the list shows the old row after editing".
- Optimistic updates carry a rollback path: on error the previous snapshot is restored and an error state is shown. Optimistic without revert is a data-integrity defect, not a UX preference.

## 3. Lifecycle, Reset, and Multi-Tenancy

- Logout, session expiry, and tenant or account switch clear the entire query cache and store, reset URL state, and drop in-flight requests through one reset function.
- Navigation lifecycle is stated: unmount aborts in-flight requests; back navigation restores state from the URL and refetches only when the data is older than the stale time.
- Loading, error, and empty states are defined per surface; they are part of the contract, not an implementation detail.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | No ownership map; duplicated server data in two stores; no ordering rule for overlapping requests; tenant switch with no cache clear; optimistic update with no rollback | Block the feature; the design has a known data-corruption path |
| WARN | Invalidation stated but incomplete; URL state with no back-navigation rule; loading or error state undefined | Resolve before release |
| INFO | Ownership table present but missing derived-row annotations; stale-time value unstated | Track to closure |

## 5. Anti-Patterns

- "We assume requests always return in order" — the single most common cause of a filter showing another filter's rows.
- Copying server data into Redux/Zustand "so components can pick whichever is easier".
- Keeping the optimistic value after failure "so the UI stays fast".
- Tenant switch implemented as a page reload that leaves the persisted cache intact on disk.
- Filter state in component local state, so refresh loses it and support cannot reproduce a bug.
- Placeholders (`TBD`, `TODO`, `FIXME`) left in a state contract already implemented.

## 6. Edge Cases

- Pagination plus filtering: the cursor belongs to the filter; changing the filter must drop the cursor.
- Infinite lists with optimistic insert: the inserted row must be removed on revert, including from the paginated cache slots.
- Background refetch while the user edits: the refetch must not clobber an in-progress optimistic patch.
- Multiple tabs sharing persisted cache: state invalidation across tabs needs a storage event or version bump.
- Server-sent invalidation: the client must merge, not replace, when a delta event arrives during an in-flight fetch.
