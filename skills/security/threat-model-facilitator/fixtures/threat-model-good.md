# Threat Model — Invoice Upload Service (v2.3)

## Scope

- In-scope: upload API, object storage bucket, approval queue, and admin console for v2.3.
- Out-of-scope: billing provider, corporate IdP internals, and physical datacenter controls.

## Assets and data classification

- Assets: invoice PDFs (confidential customer financial data), session tokens (secrets), approval audit records (business records).
- Actors: external customer, internal approver, platform administrator, third-party OCR vendor.

## Data flows and trust boundaries

- Data flows: browser -> upload API -> object storage -> OCR vendor -> approval queue -> admin console.
- Trust boundaries: browser-to-API, API-to-storage, API-to-OCR vendor, admin console-to-API.

## Misuse cases (STRIDE)

- Spoofing: stolen session token replayed against the upload API.
- Tampering: approver rewrites the stored invoice object after approval.
- Information disclosure: OCR vendor callback leaks invoice content to an unauthenticated caller.
- Elevation of privilege: standard user reaches the admin approval queue.

## Controls, mitigations, and gaps

- Mitigation: enforce object-owner checks server-side on every approval action; gap is unverified in staging.
- Mitigation: require signed vendor callbacks; gap is key rotation cadence undocumented.

## Test evidence

- Negative authorization test: standard user calling the approval endpoint must receive 403.
- Verification step: replay a vendor callback with an invalid signature and confirm rejection plus audit alert.

## Residual risk

- Residual risk: OCR vendor compromise still exposes invoice content in transit; owner is platform security lead, review trigger is vendor change.
