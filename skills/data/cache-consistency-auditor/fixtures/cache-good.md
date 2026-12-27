# Cache Design — Order Service

Source of truth: the authoritative store is the orders database; every create/update/delete path reaches the cache.
Key isolation: tenant-scoped key schema tenant:tenantId:order:orderId (key composition includes tenant, entity, and schema version).
TTL: 10 minutes maximum; stale-read policy bounds staleness at the TTL and authorization runs before any cache read.
Invalidation: commit-then-delete with versioned writes; deletion uses the outbox with retry on failure.
Negative entries: not-found results are not cached.
Failure behavior: on invalidation failure the read fails closed rather than serving a stale value.
