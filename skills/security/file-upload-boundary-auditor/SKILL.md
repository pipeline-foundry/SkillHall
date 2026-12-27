---
name: file-upload-boundary-auditor
description: "Review an authorized file-upload flow for identity and authorization checks, size/content/type validation, tenant storage isolation, processing boundaries, and safe download or failure handling. Use when user-supplied files cross from a client into storage or processing and could cross tenants, execute in the app trust zone, or be served unsafely. Do not use for image editing, exploit payload construction, offensive testing, or CDN performance tuning."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# File Upload Boundary Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_file_upload_boundary.py` deterministic verifier, `references/file-upload-boundary-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Audit file upload and download boundaries for authorization, content safety, storage isolation, and safe failure before user-supplied bytes cross into storage or processing.

## Inputs Expected

- Upload and download flow, including authorization and URL issuance.
- Storage layout, tenant and owner scoping, and bucket or object permissions.
- Validation, scanning, parsing, and processing steps with their trust boundaries.
- Failure, retry, retention, and logging behavior.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_file_upload_boundary.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver prioritized boundary findings with evidence, severity, minimal fix, and next actions.

## Execution Protocol

1. Map upload authorization: confirm server-derived identity, tenant and owner capability checks, and rejection of client-supplied tenant, owner, or object-key controls before issuing an upload capability or accepting bytes.
2. Check resource limits at ingress: declared and actual bytes, count, rate, quota, timeout, and abort behavior; extension-only or Content-Type-only checks are insufficient.
3. Verify content and type handling: type allowlist, magic-byte or content inspection, malware scan with quarantine where required, and decoding only in a sandboxed or least-privilege worker outside the web process trust zone.
4. Audit storage isolation: server-generated unguessable keys under tenant scope, private buckets and objects, no path traversal or symlink escape, least-privilege storage credentials, and metadata that cannot override ACLs.
5. Review processing boundaries: queue ownership, temp-file location and cleanup, archive extraction limits, execution restrictions, and failures that leak neither other tenants' data nor internal paths.
6. Check safe download and preview: authorize every retrieval or scoped signed URL, set content-disposition or anti-sniffing headers or serve from an isolated domain, scope and expire URLs, and never log secrets or signed URLs.
7. Record assumptions, third-party processing contracts, unresolved evidence, and legal retention deferrals with owners; never present a design-level review as a live test result.

## Failure Modes / Anti-Patterns

- No authorization check, or client-supplied tenant, owner, or object key trusted: a blocker.
- No numeric size cap, so a single upload can exhaust storage or processing capacity.
- Extension-only validation or a trusted client Content-Type, with no magic-byte check or allowlist.
- User-chosen filename used as the storage key, opening path traversal and cross-tenant addressing.
- No quarantine or malware scan, or parsing inside the web process trust zone.
- Public bucket or object access, or downloads that reuse an unauthenticated link.
- Leaving `TBD`/`TODO` placeholders or deferred scan details in a boundary presented as approved.

## Worked Example

Raw brief: "Users upload invoice attachments and profile images; files go to storage and staff download them later."

Review excerpt: Authorization check derives tenant server-side. Size cap 10 MB per file. Type allowlist PDF, PNG, JPEG verified by magic-byte inspection. Filenames sanitized; server-generated object keys under tenant-scoped prefixes. Quarantine until malware scan passes; parsing in a sandboxed worker. Downloads need authorization or a short-lived signed URL with Content-Disposition from an isolated domain.

Fixture check: given `fixtures/upload-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/upload-bad.md` (shared folder, user-picked names, no cap, no scan, reusable links) it emits `RESULT: FAIL` with blockers such as `missing-authorization-check`, `missing-size-cap`, `missing-magic-byte-check`, `missing-path-traversal-guard`, `missing-tenant-isolation`, and `missing-safe-download`, exit code 1.

## Output Contract

- Prioritized boundary findings with evidence, severity, and minimal fix per finding.
- Authorization and tenant/storage isolation matrix.
- Validation, processing, and safe-download requirements or gaps.
- Unresolved evidence, residual risks, and retention or legal review deferrals with owners.

## Verification Before Finishing

- Run `python scripts/audit_file_upload_boundary.py <review.md> --format text --dry-run` on the review and confirm exit code 0 (authorization check, size cap, magic-byte check, path-traversal guard, quarantine, tenant isolation, and safe download all present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_file_upload_boundary.py`, `references/file-upload-boundary-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and escalate if the authorization model or storage layout is missing, if tenant scoping cannot be confirmed, or if a third-party processor has no isolation contract; issue a provisional review listing the missing evidence instead of approving the boundary. Refuse exploit payloads and offensive testing; keep the work defensive and boundary-focused.

Escalate immediately if uploads are publicly reachable, if one tenant can address another tenant's objects, or if parsing runs unsandboxed in the web trust zone.

**Degraded mode:** if only a design is available, publish a design-level checklist with findings marked design-level and questions for missing implementation evidence; if an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied flow and current decisions before continuing.

## Gotchas

- A signed URL issued before the authorization check is still an authorization failure; order matters.
- "The web server handles size limits" is not a size cap unless the numeric limit and abort behavior are stated.
