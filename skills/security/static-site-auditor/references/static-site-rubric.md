# Static Site Security Rubric

## Table of Contents

- [1. Injection and DOM Sink Rules](#1-injection-and-dom-sink-rules)
- [2. Supply Chain and Integrity Rules](#2-supply-chain-and-integrity-rules)
- [3. CSP, Path, and Encoding Rules](#3-csp-path-and-encoding-rules)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Levels](#5-severity-levels)
- [6. Edge Cases](#6-edge-cases)

## 1. Injection and DOM Sink Rules

- Every dynamic value entering DOM or template output must use safe text APIs (`textContent`, attribute allowlists) or strict context-aware escaping.
- Block unsafe sinks: `innerHTML`, `outerHTML', `document.write`, `insertAdjacentHTML`, `eval`, `new Function`, inline `on*` event handlers, and `javascript:` URLs in href/src/action.
- Inline executable `<script>` bodies are disallowed unless covered by an explicit CSP nonce or hash exception; `application/ld+json` blocks are inert data, not executable scripts.
- Concrete failure mode: rendering an untrusted catalog title via `el.innerHTML` or building a link from an unchecked URL parameter.

## 2. Supply Chain and Integrity Rules

- External CDN scripts, styles, and fonts must be version-pinned and carry Subresource Integrity (`integrity="sha384-..."`) plus `crossorigin`.
- Floating versions (`@latest`, `/latest/`, wildcard tags) are not permitted in production builds.
- Archive installers must verify both the outer archive digest and the expected manifest/inner-file digest with lowercase hex SHA-256 before extraction or execution.
- Archive extraction must enforce destination containment (`realpath`/`resolve` + `commonpath` or `startswith`) and reject `..`, absolute entry paths, and symlinks escaping the root (Zip Slip).
- External digests that cannot be fetched to compute must be labeled `[UNVERIFIED-EXTERNAL]`, never fabricated.

## 3. CSP, Path, and Encoding Rules

- Every HTML document declares a `Content-Security-Policy` meta or header; `script-src 'self'` with pinned hashes is preferred over `'unsafe-inline'`.
- Emitted HTML, JS, CSS, and JSON references must be subpath-safe relative paths; root-absolute `/assets/...` or `/api/...` leaks break subpath hosting.
- Text sources and generated files must be UTF-8 without BOM (`EF BB BF`); a BOM corrupts JSON parsers, shell scripts, and hash parity.
- Unresolved `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` tokens fail the release gate.

## 4. Anti-Patterns

- Escaping only quotes while allowing `javascript:` schemes in href/src.
- Loading a CDN bundle with SRI but a floating `@latest` version (hash invalidates silently on upstream change).
- Checking a single SHA-256 digest for an archive while skipping manifest or inner-file verification.
- Calling `zipfile.extractall` or equivalent without resolved-path containment.
- Adding a permissive CSP with `script-src *` just to silence violations.

## 5. Severity Levels

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Unsafe inline script/handler, dangerous DOM sink, `javascript:` URL, external asset without SRI, floating CDN version, missing CSP, Zip Slip, missing dual-hash SHA-256, UTF-8 BOM, unresolved placeholder | Fail closed; STOP and block publication |
| WARN | Root-absolute path leak, unverified external digest, low-specificity CSP that permits unsafe inline | Report with file:line and remediation; fix before release |
| INFO | Defense-in-depth hardening (nonce rotation, SRI algorithm upgrade, subpath regression test) | Track as backlog item |

## 6. Edge Cases

- Inert JSON-LD script block: not an executable inline script; no blocker.
- Self-hosted static asset with relative path: no SRI requirement, no external CDN blocker.
- CSP supplied via HTTP header outside the repository: state evidence locator; if no header evidence in the target, mark missing CSP.
- Generation script creates a BOM only on one platform: check raw bytes of every emitted artifact.
- Installer downloads an archive from an approved internal mirror: dual-hash SHA-256 still required.
