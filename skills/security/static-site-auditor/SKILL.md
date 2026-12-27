---
name: static-site-auditor
description: "Audits static web frontends, client-side renderers, build scripts, and package installers for XSS and unsafe HTML injection sinks, unpinned CDN supply-chain dependencies, missing subresource integrity, CSP gaps, root-absolute path leaks, archive Zip Slip traversal, UTF-8 BOM corruption, and missing dual-hash SHA-256 verification. Use when hardening a static site generator, client script, or download installer before publishing. Do not use for visual UI styling or design review, active network penetration testing against live hosts, or prose copy-editing."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "1.2.0"
  spec: "agentskills.io/v1"
  domain: "security"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Static Site Auditor

Audit static frontends, client renderers, and package installers for injection sinks, supply-chain drift, archive traversal, encoding corruption, and integrity gaps. Every finding carries exact `file:line` evidence and a minimal remediation; untrusted payloads are never executed.

Honest status: Layer-1 static contract with verifier-backed depth. The deterministic verifier and the domain rubric exist and are cited below; empirical effectiveness against real-world review is unmeasured and this revision carries no empirical verification badge.

## Inputs Expected

- Target static site files: HTML, client JS, CSS, build generator code, installer scripts, manifests.
- External dependency policy: pinned versions plus integrity hashes, or an approved self-hosting exception.
- Hosting assumption: whether the site is served from a domain root or a subpath.
- Optional release checksum or manifest files used for dual-hash SHA-256 verification.

## Abstract Capability Contract

- `list_workspace` to enumerate HTML, JS, CSS, build, installer, and manifest files in scope.
- `read_target` to inspect sinks, extraction loops, URL builders, and hash checks with line numbers.
- `search_corpus` to locate HTML injection sinks, remote CDN URLs, root-absolute paths, and extract calls.
- `check_ref` to cross-check declared checksums, pins, and archive paths against the rubric invariants.
- `propose_diff` to draft minimal hardening patches using safe DOM APIs and containment checks.
- `run_verifier` to execute `scripts/audit_static_site.py` and capture raw output.
- `emit_report` to deliver the structured audit report defined in the Output Contract.

## Execution Protocol

1. Enumerate frontend assets, generator sources, and installer scripts; search for high-risk sinks: `innerHTML`, `outerHTML`, `document.write`, `insertAdjacentHTML`, `eval`, `new Function`, inline `on*` handlers, and `javascript:` URLs.
2. Confirm every dynamic value reaching the DOM or template output is rendered through safe text APIs or strict context-aware escaping; reject unsafe URL schemes in href, src, and action sinks.
3. Inspect external scripts, styles, and fonts for floating versions (`@latest`, `/latest/`) and for missing Subresource Integrity plus `crossorigin`.
4. Scan emitted HTML, JS, CSS, and JSON references for root-absolute path leaks (`/assets/...`, `/api/...`) that break subpath hosting.
5. Audit archive extraction for Zip Slip: require resolved-destination containment and reject `..`, absolute entry paths, and symlinks escaping the root.
6. Check every text source and generated artifact for a UTF-8 BOM and mixed encoding.
7. Verify dual-hash SHA-256: both the outer archive digest and the expected manifest or inner-file digest, in lowercase hex, before extraction or execution.
8. Confirm each HTML document declares a Content-Security-Policy, preferring `script-src 'self'` with pinned hashes over `'unsafe-inline'`.

## Failure Modes / Anti-Patterns

- Escaping quotes while still allowing a `javascript:` scheme in href or src.
- Loading a CDN bundle with SRI but a floating `@latest` version, so the hash silently invalidates upstream.
- Calling `extractall` or equivalent with no resolved-path containment check.
- Checking a single SHA-256 for an archive while skipping manifest or inner-file verification.
- Adding `script-src *` to silence CSP violations instead of removing the unsafe sink.
- Reporting only a pattern match with no `file:line` evidence and no minimal remediation.
- Treating an inert `application/ld+json` block as an executable inline script.

## Worked Example

Request: "Audit `index.html` and our zip installer before release."

Finding set: `external-cdn-no-sri` and `unpinned-cdn-version` on the `@latest` bundle tag; `unsafe-inline-handler` on an `onclick` attribute; `javascript-url` on a placeholder link; `dangerous-html-sink` where a hash fragment is assigned to `innerHTML`; `missing-csp` because no policy meta exists. Remediation order: replace the sink with `textContent`, remove the inline handler for an addEventListener call, pin the CDN version with an integrity hash, then add a restrictive CSP.

Fixture check: `fixtures/static-site-good.html` yields `RESULT: PASS`, exit code 0. `fixtures/static-site-bad.html` yields `RESULT: FAIL` with the seven blockers above, exit code 1.

## Output Contract

- Scope section: files inspected, check categories covered, and execution mode.
- Findings table: ID, severity, category, `file:line`, evidence, minimal remediation.
- Integrity and encoding summary across XSS sinks, CDN pinning, subpath leaks, Zip Slip, UTF-8 BOM, and dual-hash SHA-256.
- Verification evidence: the verifier command and its raw result, or an explicit static-only label.
- Escalations, residual risks, and one concrete next step.

## Verification Before Finishing

- Run `python scripts/audit_static_site.py <target> --format text --dry-run` and confirm exit code 0 with no blockers.
- Re-run with `--format json` when a machine-readable finding list is required downstream.
- Confirm zero unresolved placeholders and zero BOM bytes in every emitted artifact.
- Confirm each cited path exists: `scripts/audit_static_site.py`, `references/static-site-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and block publication if untrusted input reaches an unsafe HTML or script sink without strict escaping, if an archive extractor permits traversal or symlink escape, if an installer extracts or executes without dual-hash SHA-256 verification, or if an external CDN asset is unpinned or missing integrity without an approved exception.

ESCALATE when remediation requires rotating compromised release keys or changing a trust boundary outside the audited files, using the tagged escalation payload with reason, blocked step, evidence, and required decision.

**Degraded mode:** if runtime scanners cannot execute, perform static source inspection only, label checks `[STATIC-ONLY]`, and print the exact commands for local execution. If an external artifact cannot be fetched to compute its digest, mark it `[UNVERIFIED-EXTERNAL]` rather than fabricating a checksum. After lost session context, re-anchor on the current file list and open findings before continuing.

## Gotchas

- A relative self-hosted asset needs no SRI; do not raise a supply-chain blocker for it.
- A CSP delivered as an HTTP header is not visible in the repository; state the evidence locator or mark the check unverified.
- A generator that adds a BOM on only one platform still fails the gate for that artifact.
