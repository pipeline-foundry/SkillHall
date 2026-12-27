# File Upload Boundary Rubric

## Table of Contents

- [1. Authorization and Tenant Isolation Rules](#1-authorization-and-tenant-isolation-rules)
- [2. Validation: Size, Type, and Content Checks](#2-validation-size-type-and-content-checks)
- [3. Storage, Processing, and Download Boundaries](#3-storage-processing-and-download-boundaries)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)

## 1. Authorization and Tenant Isolation Rules

- Server-derived identity and an authorization check gate every upload acceptance and every download; client-supplied tenant, owner, or object-key values are never trusted.
- Storage lives under a tenant scope with server-generated unguessable object keys, so one tenant cannot address another tenant's objects by guessing or replaying a key.
- Concrete failure modes: signed upload URL issued before the authorization check; user-chosen filename used as the storage key; tenant identifier taken from request parameters.
- A missing authorization check or missing tenant isolation is a blocker, not a hardening suggestion.

## 2. Validation: Size, Type, and Content Checks

- A numeric size cap (declared and actual bytes, plus count, rate, and quota limits) is enforced at ingress with a defined abort behavior.
- Type handling uses an allowlist of permitted types verified by magic-byte content inspection, not by extension or client-declared Content-Type alone.
- Anti-pattern: an extension-only check, or trusting the uploaded Content-Type header, lets a renamed payload cross the boundary.
- Uploaded content is quarantined until a malware scan passes, and any parsing or decoding happens in a sandboxed or least-privilege worker outside the web process trust zone.
- Archive extraction enforces entry-count, decompressed-size, and traversal limits before any member file is written.

## 3. Storage, Processing, and Download Boundaries

- Storage credentials are least-privilege per scope, buckets and objects are private by default, and object metadata cannot widen access-control lists.
- Processing queues, temp-file locations, and cleanup are owned and bounded; failures return generic errors that leak neither internal paths nor other tenants' data.
- Downloads authorize every retrieval or use a short-lived scoped signed URL, and set Content-Disposition or anti-sniffing headers or serve from an isolated domain.
- Signed URLs and secrets never appear in logs; retention and legal-hold duties are deferred to their owner, not decided here.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing authorization check; missing size cap; missing magic-byte check or type allowlist; missing path-traversal guard; missing quarantine or scan; missing tenant isolation; missing safe-download control; extension-only check; public storage access; unresolved placeholder; UTF-8 BOM | Fail-closed: do not approve the upload boundary |
| WARN | Scan timing unstated; signed-URL expiry unstated; temp-file cleanup owner unnamed | Close before launch; record owner and due point |
| INFO | Retention deferral noted without owner; logging redaction for signed URLs unstated | Track to closure |

## 5. Edge Cases

- Third-party processing delegated outside the app: require its isolation and scanning contract in writing, record residual risk and review owner.
- Public preview of user files: treat preview as a download; authorize it and serve it from an isolated domain with anti-sniffing headers.
- Retried or aborted uploads: partial objects must not become retrievable; quota accounting must survive retries without double-counting or leaking.
- Deferred retention or privacy duties: list them as open items for the owning reviewer instead of deciding them in the boundary review.
- Lost session context: re-read the supplied flow, storage layout, and current decisions before continuing.
