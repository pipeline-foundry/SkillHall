# File upload boundary review: invoice attachments

Authorization check: every upload and download requires an authenticated session and access control; tenant and owner are derived server-side, never from client-supplied fields.
Size cap: maximum file size 10 MB per file, 50 MB per day per tenant; declared and actual bytes both enforced, oversized uploads abort cleanly.
Type allowlist: PDF, PNG, and JPEG only, verified by magic-byte inspection plus content sniffing defense (X-Content-Type-Options nosniff on responses).
Path traversal guard: filenames are sanitized and discarded for storage keys; objects use a server-generated unguessable object key under a tenant-scoped prefix.
Quarantine and scan: uploads sit in quarantine until a malware scan passes; parsing runs in a sandboxed worker outside the web process.
Tenant isolation: storage prefixes and credentials are per-tenant, buckets are private, and object-level authorization is checked on every retrieval.
Safe download: downloads require authorization or a short-lived signed URL, set Content-Disposition attachment, and are served from an isolated domain.
