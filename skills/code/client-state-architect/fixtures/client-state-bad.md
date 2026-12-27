# Orders Page State Design

## State

The global store holds orders. We copy the server data into a global store and also keep it in the query cache so components can pick whichever is easier.

## Filters and paging

Filters live in component state, pagination in another store.

## Fetching

We assume requests always return in order, so whichever response arrives last wins for the current filter.

## Updates

Row edits are optimistic and we leave the optimistic value in place after a failure so the UI stays fast.

## Tenant switching

Users can switch tenants from the header.
