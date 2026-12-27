---
name: permission-matrix-auditor
description: "Reviews an authorized role, resource, and action permission matrix, default policy, tenant ownership, and object-level authorization using negative tests. Use when checking whether roles map least privilege and whether handlers enforce both role and object ownership across single-resource, bulk, search, export, and nested routes. Do not use for generic authentication code review, OAuth flow auditing, session cookie review, or exploit development."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Permission Matrix Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_permission_matrix.py` deterministic verifier, `references/permission-matrix-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Find permission matrix gaps and object-level authorization failures through matrix mapping, handler review, and negative-test evidence.

## Inputs Expected

- Role, resource, and action matrix with role definitions and the default policy.
- Route and handler inventory with resource lookup and the ownership model.
- Tenant or ownership schema and the authentication context source.
- Existing positive and negative authorization tests.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_permission_matrix.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the gap table, object-level findings, negative-test plan, and next actions.

## Execution Protocol

1. Confirm authorization and map every role, resource, action, endpoint, and data owner; record unlisted routes and actions as gaps in the permission matrix.
2. Verify default-deny behavior: unknown roles, unknown actions, and new routes must not inherit access; check middleware ordering and fallback handlers.
3. Separate role checks from object-level checks; verify ownership or tenant scope derives from the authenticated session and is enforced in the data query or policy layer, not from client input.
4. Enumerate object-level cases beyond simple reads: nested resources, bulk operations, exports, search results, GraphQL fields, file downloads, and indirect references through related IDs.
5. Apply least-privilege mapping per role and a stated deny-wins rule for conflicting allow and deny entries; flag wildcard grants as blockers.
6. Design negative tests for unauthenticated, wrong-role, cross-tenant, stale-role, deleted-object, and privilege-elevation paths, with expected status and no-data assertions.
7. Report matrix gaps, missing enforcement points, and remediation, labeling untested routes explicitly; never claim exhaustive coverage from a partial inventory.

## Failure Modes / Anti-Patterns

- Wildcard admin grant, or grants with no job-function justification under least privilege.
- Allow-by-default for new routes instead of default-deny.
- Role check present but no object-level ownership or tenant-isolation check.
- Conflicting allow and deny entries with no deny-wins conflict rule.
- Negative tests missing, or asserting status while ignoring leaked data.
- Denial responses that confirm object existence, or denials never logged.
- Leaving `TBD`/`TODO` placeholders or unlisted routes in a matrix presented as complete.

## Worked Example

Raw brief: "Check whether support, billing, and admin roles map cleanly, and whether tenant data stays separated."

Review excerpt: Permission matrix inventoried per route with owners. Default-deny stated for unknown roles and new routes. Least-privilege mapping ties each grant to a job function. Tenant isolation enforced in the query layer from the session. Deny wins recorded for conflicts. Negative tests cover wrong-role and cross-tenant attempts with no-data assertions.

Fixture check: given `fixtures/permission-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/permission-bad.md` (wildcard admin grant, ID swapping, allow-by-default) it emits `RESULT: FAIL` with blockers such as `missing-permission-matrix`, `missing-default-deny`, `missing-least-privilege`, `wildcard-admin-grant`, `allow-by-default`, and `missing-negative-tests`, exit code 1.

## Output Contract

- Permission matrix gap table with role, resource, action, expected policy, observed enforcement, and remediation.
- Object-level authorization findings mapped to each affected handler or query.
- Negative-test plan with expected status and data-leak checks.
- Explicit list of untested routes and assumptions.

## Verification Before Finishing

- Run `python scripts/audit_permission_matrix.py <matrix.md> --format text --dry-run` on the review and confirm exit code 0 (permission matrix, default-deny, least-privilege mapping, tenant isolation with object-level checks, deny-wins rule, and negative tests all present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_permission_matrix.py`, `references/permission-matrix-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before using real customer data or testing production authorization boundaries without documented authorization; use synthetic tenants or approved staging data. If the matrix or route inventory is incomplete, perform a provisional review of supplied paths and list missing inventory items rather than claiming coverage. Escalate regulated or contractual access-control requirements to the system owner or compliance reviewer.

**Degraded mode:** if no matrix exists, derive an observed matrix from route and role checks, mark it provisional, and recommend owner confirmation; if negative tests are unavailable, provide concrete test cases with expected outcomes. If an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the matrix and current decisions before continuing.

## Gotchas

- A role check without an ownership check authorizes the wrong tenant's object with correct credentials.
- "Deny by default" in a slide deck is not default-deny until fallback handlers actually deny.
