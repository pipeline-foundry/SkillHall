# OAuth Flow Rubric

## Table of Contents

- [1. Redirect, State, and Nonce Rules](#1-redirect-state-and-nonce-rules)
- [2. PKCE and Token Validation Rules](#2-pkce-and-token-validation-rules)
- [3. Token Storage and Lifecycle Rules](#3-token-storage-and-lifecycle-rules)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)

## 1. Redirect, State, and Nonce Rules

- Every registered redirect URI is matched exactly, byte-for-byte across scheme, host, port, path, and query handling; wildcards, fragments, prefixes, and unregistered callbacks fail.
- The state parameter is generated per request, bound to the user-agent session, and validated on callback before anything else is trusted.
- Where OIDC ID tokens are used, the nonce is generated per request and bound to the ID token; a nonce that is never checked is decoration.
- Concrete failure modes: redirect matching by host suffix; state compared only when present; error callbacks processed without state validation.

## 2. PKCE and Token Validation Rules

- Public clients (and any profile that requires it) use PKCE with the S256 method; missing, plain, or silently downgraded challenges fail.
- Issuer matching is exact; ID token audience (and authorized party where applicable) binds the token to this client, and access token audience binds it to the intended API.
- Signature, expiry, and issuer checks are part of validation, distinct from merely decoding a token.
- Anti-pattern: accepting a token because it parses, or checking the audience of the wrong token type.

## 3. Token Storage and Lifecycle Rules

- Token storage rules name the location per token type (memory, secure storage, HttpOnly cookie) and why that location fits script exposure; tokens in web storage need an explicit risk decision.
- Refresh rotation and revocation are described: rotated refresh tokens, reuse detection where offered, revocation on logout and compromise, and bounded lifetimes.
- Consent scope is least-privilege; scopes added for convenience are findings.
- Configured intent and observed behavior are reported separately; missing traces leave runtime items unverified.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing PKCE; missing state check; missing nonce where OIDC is used; missing exact redirect URI match; missing token storage rules; missing issuer or audience validation; missing refresh rotation or revocation; wildcard redirect URI; plain PKCE downgrade; unresolved placeholder; UTF-8 BOM | Fail-closed: do not approve the flow configuration |
| WARN | Consent scope broader than features need; token lifetime unstated; logout revocation ambiguous | Close before launch; record owner and due point |
| INFO | Standard version caveat unstated; observed-versus-configured split unclear | Track to closure |

## 5. Edge Cases

- Confidential clients: PKCE still applies where the profile requires it; do not waive it by client type alone.
- Pure OAuth (no OIDC): nonce does not apply, but state still does; say which profile was audited.
- Multiple redirect URIs registered: each one is exact-matched; one wildcard poisons the set.
- Missing traces: mark runtime checks unverified and list the captures needed.
- Lost session context: re-read the client configuration and traces before continuing.
