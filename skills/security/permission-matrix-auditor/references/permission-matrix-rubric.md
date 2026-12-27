# Permission Matrix Rubric

## Table of Contents

- [1. Matrix Completeness and Default-Deny Rules](#1-matrix-completeness-and-default-deny-rules)
- [2. Least Privilege and Tenant Isolation Rules](#2-least-privilege-and-tenant-isolation-rules)
- [3. Negative Testing and Conflict Rules](#3-negative-testing-and-conflict-rules)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)

## 1. Matrix Completeness and Default-Deny Rules

- The permission matrix inventories every role, resource, action, endpoint, and data owner; unlisted routes and actions are gaps, not implicit allows.
- Default-deny is the stated policy: unknown roles, unknown actions, and new routes inherit nothing; middleware ordering and fallback handlers are checked, not assumed.
- Concrete failure modes: matrix covers the UI menus but not the API routes behind them; a new endpoint ships before the matrix is updated.
- A missing permission matrix or missing default-deny statement is a blocker.

## 2. Least Privilege and Tenant Isolation Rules

- Least privilege is mapped per role: each grant ties to a job function, and broad grants (wildcard admin grants above all) fail.
- Tenant isolation and object-level authorization are separate from role checks: ownership or tenant scope derives from the authenticated session and is enforced in the query or policy layer, never from client input.
- Bulk, export, search, nested-resource, download, and indirect-reference paths (related IDs, GraphQL fields) get the same object-level check as single reads.
- Anti-pattern: role check in the handler, ownership check nowhere; the matrix says deny but the query returns the object.

## 3. Negative Testing and Conflict Rules

- Negative tests cover unauthenticated, wrong-role, cross-tenant, stale-role, deleted-object, and privilege-elevation attempts, asserting both the expected status and the absence of data.
- Conflicting allow and deny entries resolve by one stated rule: deny wins (explicit deny overrides allow), recorded in the matrix so reviewers can audit ties.
- Denial responses must not leak object existence, and denied access is logged server-side.
- Untested routes are labeled explicitly; a matrix without negative tests is an unverified claim.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing permission matrix; missing default-deny; missing least-privilege mapping; missing tenant isolation or object-level check; missing negative tests; missing deny-wins rule; wildcard admin grant; allow-by-default; unresolved placeholder; UTF-8 BOM | Fail-closed: do not approve the authorization design |
| WARN | Stale-role behavior unstated; denial logging owner unnamed; one route untested | Close before launch; record owner and due point |
| INFO | Matrix review cadence unstated; synthetic-tenant test data noted without owner | Track to closure |

## 5. Edge Cases

- No matrix exists: derive an observed matrix from route and role checks, mark it provisional, and require owner confirmation.
- Synthetic tenants only: never test authorization boundaries against real customer data or production without documented authorization.
- Role removed mid-session: state whether live sessions keep stale grants until rotation.
- Lost session context: re-read the matrix, route inventory, and current decisions before continuing.
