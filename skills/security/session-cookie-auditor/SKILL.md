---
name: session-cookie-auditor
description: "Audits an authorized application's session lifecycle, cookie attributes, CSRF defenses, expiration, rotation, logout, and user or tenant isolation. Use when reviewing Set-Cookie behavior, login and privilege change handling, session fixation, or state-changing request protections. Do not use for token harvesting, session hijacking, exploitation, OAuth flow design, or broad role authorization review."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Session Cookie Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_session_cookie.py` deterministic verifier, `references/session-cookie-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Review session creation, protection, rotation, and termination for concrete weaknesses from authorized configuration and trace evidence.

## Inputs Expected

- Redacted Set-Cookie examples and cookie configuration.
- Session architecture notes: creation, storage, idle and absolute expiry, TLS termination.
- CSRF implementation and the state-changing route list.
- Logout, password change, rotation, and concurrent-session behavior.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_session_cookie.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the cookie table, lifecycle timeline, CSRF review, and next actions.

## Execution Protocol

1. Confirm authorization and establish the session architecture, cookie names, TLS boundary, and which routes create or change sessions.
2. Inspect each session cookie for Secure, HttpOnly, SameSite, Domain, Path, Max-Age or Expires, and prefix use; flag overly broad scope or any missing attribute.
3. Trace session ID creation, login, privilege elevation, password change, idle timeout, and absolute expiry; verify rotation at authentication and elevation, and rejection of stale or pre-login IDs.
4. Check server-side logout invalidation, clearing of cookies and related artifacts, and options to revoke other sessions; confirm whether logout is client-only.
5. Review CSRF defenses for all state-changing routes: SameSite plus synchronizer or double-submit token binding, Origin or Referer checks, and rejection of state-changing GET requests.
6. Check session isolation across users and tenants, cache headers on authenticated responses, concurrent-session policy, and whether session IDs appear in URLs or logs.
7. Report evidence, severity, and remediation; mark runtime checks unverified when traces are missing.

## Failure Modes / Anti-Patterns

- Session cookie without HttpOnly, Secure, or SameSite=Lax/Strict; each missing attribute is a separate blocker.
- SameSite=None shipped without Secure.
- No rotation at login or privilege change, leaving pre-authentication IDs valid (fixation).
- Client-only logout: cookie deleted, server session still valid.
- State-changing routes relying on SameSite alone, or state-changing GET endpoints.
- Session ID in the URL or in logs.
- Leaving `TBD`/`TODO` placeholders or uncaptured Set-Cookie evidence in a review presented as complete.

## Worked Example

Raw brief: "Review login cookies and logout on the account app from the redacted captures and config."

Review excerpt: Set-Cookie carries Secure, HttpOnly, SameSite=Lax, Path=/account, Max-Age=1800. Idle timeout and absolute expiry bound the server session. Rotation at authentication and elevation rejects pre-login IDs. Logout invalidates the server-side session and clears the cookie. A synchronizer token guards state-changing calls.

Fixture check: given `fixtures/session-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/session-bad.md` (bare Path=/ cookie, SameSite=None without Secure, session ID in URL) it emits `RESULT: FAIL` with blockers such as `missing-httponly`, `missing-secure-attribute`, `missing-samesite`, `missing-rotation`, `missing-expiry`, `samesite-none-without-secure`, and `session-id-in-url`, exit code 1.

## Output Contract

- Cookie assessment table with attribute, observed value, status, and remediation.
- Session lifecycle timeline showing creation, rotation, expiry, and logout behavior.
- CSRF control review mapped to each state-changing route class.
- Unverified runtime checks and required evidence.

## Verification Before Finishing

- Run `python scripts/audit_session_cookie.py <review.md> --format text --dry-run` on the review and confirm exit code 0 (Secure, HttpOnly, and SameSite present, rotation and expiry stated, server-side logout invalidation and CSRF defense described, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_session_cookie.py`, `references/session-cookie-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before harvesting cookies, replaying sessions, or testing third-party systems; use supplied redacted evidence unless authorized staging tests are documented. If route coverage or session traces are incomplete, produce a provisional review listing the exact captures needed rather than claiming full coverage. Escalate compliance or framework-specific requirements that are not supplied to authoritative review.

**Degraded mode:** if Set-Cookie headers are unavailable, audit session lifecycle and CSRF code and flag cookie attributes as unverified; if TLS termination is unclear, state Secure-cookie assumptions and recommend verifying at the edge. If an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the cookie configuration and current decisions before continuing.

## Gotchas

- SameSite is a layer, not a CSRF strategy by itself; state-changing routes still need a token or Origin enforcement.
- Deleting the cookie on logout is not invalidation until the server-side record is destroyed.
