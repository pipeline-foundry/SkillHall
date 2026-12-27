# Retention record: customer analytics

Dataset: support tickets (primary warehouse table)
Purpose: support-history reporting for account holders
Retention TTL: 180 days, then automated deletion
Owner: privacy-ops lead (named role: Data Platform Owner)

Deletion mechanism: nightly expiry job deletes expired rows and writes
tombstones; completion is evidenced by job logs retained 90 days.
Propagation: deletion propagation covers the primary table, the
replica, the cache, the search index, and the analytics export; each
copy's expiry is set from the same 180-day rule and traced in logs.
Backups: nightly snapshots expire after 35 days; restore procedure
runs the expiry job after any restore so stale rows cannot re-enter
reporting (post-restore cleanup recorded in the runbook).
Legal-hold boundary: deletion pauses only for records under an
explicit legal hold approved by the privacy owner; the hold list is
reviewed monthly and holds never change the dataset default.
Deletion tests require named owner authorization before execution.
