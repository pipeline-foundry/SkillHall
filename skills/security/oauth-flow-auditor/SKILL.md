---
name: oauth-flow-auditor
description: "Audits an authorized OAuth 2.0/OIDC application configuration and authorization flow for redirect exactness, state and nonce use, PKCE, issuer and audience validation, token storage, and consent scope. Use when reviewing a registered client, callback handling, token lifecycle, or consent design against applicable OAuth/OIDC guidance. Do not use for token replay, exploitation, secret harvesting, penetration testing, or general API authorization design."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# OAuth Flow Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_oauth_flow.py` deterministic verifier, `references/oauth-flow-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Identify OAuth and OIDC configuration and flow defects from authorized, redacted evidence, and map each defect to a minimal remediation.

## Inputs Expected

- Redacted client configuration: client type, registered redirect URIs, allowed scopes, grant types, and issuer settings.
- Redacted authorization request and response traces or callback handling code.
- Description of token storage, refresh behavior, logout, and revocation.
- Written authorization and the review boundary.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_oauth_flow.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the finding table, unverified-items list, flow summary, and next actions.

## Execution Protocol

1. Confirm the authorized scope and identify client type, grant flow, and applicable OAuth/OIDC profile before judging controls.
2. Compare every registered redirect URI byte-for-byte, including scheme, host, port, path, and query handling; flag wildcards, fragments, open redirects, and unregistered callbacks.
3. Verify the state parameter is generated, bound to the user-agent session, and checked on callback; verify the nonce only where OIDC uses it, and confirm it is bound to the ID token.
4. Require PKCE with S256 for public clients using authorization code and for any profile that requires it; flag missing, plain, or downgraded challenge handling.
5. Check exact issuer matching and ID token audience binding to this client; separately check access token audience for the intended API.
6. Review token storage location, refresh rotation, revocation, logout, and consent scope against least privilege; distinguish configured intent from observed behavior.
7. Report findings with evidence, status, severity, and remediation, plus an explicit unverified-items list; never assert compliance from missing evidence.

## Failure Modes / Anti-Patterns

- Redirect matching by prefix, suffix, or wildcard instead of an exact byte-for-byte match.
- State or nonce generated but never validated, or validated only when present.
- Missing PKCE, or a plain-method challenge downgrade on a public client.
- Issuer or audience checked against the wrong token, or tokens trusted because they parse.
- Tokens in script-readable storage with no stated risk decision.
- Refresh tokens that never rotate, or logout that leaves tokens valid server-side.
- Leaving `TBD`/`TODO` placeholders or secret values in a review presented as evidence.

## Worked Example

Raw brief: "Audit the portal's provider sign-in: registered callback, token handling, and what happens on logout."

Review excerpt: Exact redirect URI match byte-for-byte for the registered callback. PKCE with S256 on every request. State bound to the browser session and checked on callback; nonce bound to the ID token. Exact issuer matching with audience validation per token type. Refresh token only in a secure HttpOnly cookie, rotated on use, revocation on logout.

Fixture check: given `fixtures/oauth-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/oauth-bad.md` (domain-family callbacks, wildcard redirect, localStorage tokens) it emits `RESULT: FAIL` with blockers such as `missing-pkce`, `missing-state-check`, `missing-nonce`, `missing-exact-redirect-uri`, `wildcard-redirect-uri`, and `missing-token-storage-rules`, exit code 1.

## Output Contract

- Finding table with control, evidence, status, severity, and minimal remediation.
- Explicit unverified-items list with the evidence needed to close each item.
- Short flow summary showing the tested authorization and token paths.
- Standard mapping with a version caveat where versions are not supplied.

## Verification Before Finishing

- Run `python scripts/audit_oauth_flow.py <review.md> --format text --dry-run` on the review and confirm exit code 0 (PKCE with S256, state check, nonce, exact redirect URI match, token storage rules, issuer and audience validation, and refresh rotation with revocation all present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_oauth_flow.py`, `references/oauth-flow-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before any live authorization request, token replay, secret access, or testing of a provider without explicit authorization; continue from supplied evidence only. If a determination is blocked by missing configuration or traces, mark it unverified and complete a provisional review. Escalate standard-version ambiguity or regulated compliance questions to authoritative review instead of claiming a current requirement.

**Degraded mode:** if traces are unavailable, review configuration and code, label runtime checks unverified, and list exact captures needed; if client type is ambiguous, analyze public and confidential assumptions separately. If an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the client configuration and traces before continuing.

## Gotchas

- A nonce or state value that is generated but never compared provides no protection; check the comparison.
- "Redirect URI validated" without the word exact usually means prefix or suffix matching in the code.
