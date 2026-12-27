# Session Cookie Rubric

## Table of Contents

- [1. Cookie Attribute Rules](#1-cookie-attribute-rules)
- [2. Lifecycle: Rotation, Expiry, and Logout Rules](#2-lifecycle-rotation-expiry-and-logout-rules)
- [3. CSRF and Isolation Rules](#3-csrf-and-isolation-rules)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)

## 1. Cookie Attribute Rules

- The session cookie carries Secure, HttpOnly, and SameSite (Lax or Strict) together; each missing attribute is its own blocker, not a combined hardening note.
- Scope stays narrow: Path confined to the application, Domain absent or exact, and no overly broad prefix games. Cookie prefixes are used where the platform supports them.
- Concrete failure modes: script-readable HttpOnly-less session cookie; Secure set only on some environments; SameSite=None shipped without Secure.
- Anti-pattern: session identifier placed in the URL, where it leaks into logs, browser history, and Referer headers.

## 2. Lifecycle: Rotation, Expiry, and Logout Rules

- Session ID rotation happens at authentication and at privilege change, and pre-authentication IDs are rejected afterward (fixation defense).
- Expiry is bounded both ways the user experiences it: Max-Age or Expires on the cookie, an idle timeout server-side, and an absolute lifetime regardless of activity.
- Logout invalidates server-side: the session record is destroyed or revoked, the cookie is cleared, and related artifacts (refresh tokens, remembered devices) are addressed explicitly.
- Anti-pattern: client-only logout that deletes the cookie but leaves the server session valid for replay.

## 3. CSRF and Isolation Rules

- Every state-changing route has a CSRF defense: SameSite as a layer plus a synchronizer or double-submit token bound to the session, or an enforced Origin check; state-changing GET requests fail.
- Sessions are isolated across users and tenants: IDs are unguessable, never shared between tenants, and authenticated responses carry cache controls.
- Session IDs never appear in URLs or logs; concurrent-session policy (limit, notify, revoke others) is stated.
- Runtime claims need traces: missing Set-Cookie captures leave attributes unverified rather than assumed present.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing HttpOnly; missing Secure; missing SameSite=Lax/Strict; missing rotation; missing expiry; missing logout invalidation; missing CSRF defense; SameSite=None without Secure; session ID in URL; unresolved placeholder; UTF-8 BOM | Fail-closed: do not approve the session design |
| WARN | Cookie Domain/Path scope unstated; concurrent-session policy unstated; cache headers unstated | Close before launch; record owner and due point |
| INFO | Prefix use noted as future work; stale-session rejection unstated | Track to closure |

## 5. Edge Cases

- TLS terminating at a proxy: the Secure-cookie assumption must be verified at the edge, not inside the app alone.
- Missing Set-Cookie headers: audit lifecycle and CSRF code, and flag cookie attributes as unverified.
- Password change driven session revocation: state whether other sessions die with the credential change.
- Lost session context: re-read the cookie configuration, traces, and current decisions before continuing.
