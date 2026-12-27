# Permission matrix review: billing service

Permission matrix: every role, resource, action, and endpoint inventoried with its data owner; unlisted routes are recorded as gaps.
Default-deny: unknown roles, unknown actions, and new routes receive nothing until the matrix grants them; fallback handlers deny.
Least-privilege mapping: each grant ties to a job function; support roles read billing summaries but cannot export or refund.
Tenant isolation and object-level authorization: ownership derives from the authenticated session and is enforced in the query layer for single reads, bulk operations, exports, search, and downloads.
Deny wins: when allow and deny entries conflict, explicit deny overrides allow; the conflict rule is recorded in the matrix.
Negative tests: unauthenticated, wrong-role, and cross-tenant attempts assert the expected status and that no data returns; denials are logged without leaking object existence.
