---
name: pdf-redaction-verifier
description: "Verifies that PDF redactions are real removals rather than cosmetic overlays, checking extractable text, hidden OCR layers, annotations, attachments, and metadata for leaked content. Use when reviewing a redacted PDF before public release, filing, or disclosure and needing evidence that covered text is not still extractable, selectable, searchable, or recoverable from PDF object layers. Do not use for scrubbing personal data from repositories, screenshots, or archives (route to security/personal-data-scrubber), general PII inventories (route to security/privacy-pii-auditor), fact-checking notice wording (route to security/breach-notice-fact-checker), or giving legal advice on disclosure obligations."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# PDF Redaction Verifier

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/verify_pdf_redaction.py` deterministic verifier, `references/pdf-redaction-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Treat visible black boxes as untrusted until extraction proves the underlying text, OCR layer, annotations, attachments, and metadata are gone; audit the actual PDF objects, not the rendered page. The verifier audits the verification receipt; object-level inspection of the PDF itself is done with the tools available in the working environment.

## Inputs Expected

- Redacted PDF and the intended redaction scope (terms, fields, or regions per page) from the document owner.
- Original pre-redaction source if available, plus the page range to audit.
- Release context and whether flattening or rasterization is allowed as remediation.

## Abstract Capability Contract

- `read_target` to inspect the supplied artifacts, briefs, and evidence within scope.
- `run_verifier` to execute `scripts/verify_pdf_redaction.py` and record deterministic findings or pending checks.
- `verify_state` to confirm every stated claim traces to a supplied artifact locator before reporting.
- `emit_report` to deliver the claim inventory, per-layer table, classifications, remediation plan, and release verdict.

## Execution Protocol

1. Capture the Redaction Claim Inventory: every intended hidden item (names, account numbers, addresses, terms), the pages involved, and the release context; mark any unstated scope UNRESOLVED before judging completeness.
2. Run the text-layer extraction check: extract text per page and search for every redacted term, including partial tokens, hyphenated line breaks, and case variants; any hit is a leak even under a black box.
3. Check OCR and image layers: for scanned pages verify no hidden OCR text layer sits beneath images; if rasterization was used, confirm no residual text objects remain and re-OCR the rendered output.
4. Inspect annotations and form fields: comments, sticky notes, popup text, field values, and link targets for redacted content.
5. Inspect metadata, bookmarks, and attachments: document-info metadata, XMP fields, outline labels, embedded files, and incremental revision history.
6. Classify each redaction: COSMETIC_OVERLAY (drawing over intact text), VECTOR_REMOVAL_UNVERIFIED (object removal not proven), or TRUE_REMOVAL (objects removed or page rasterized and verified); never accept overlay-only redaction.
7. Write the remediation plan (true object removal or rasterization from the pre-redaction source, annotation flattening, metadata sanitization, attachment removal, full re-check) and emit the receipt with a SAFE_TO_RELEASE, DO_NOT_RELEASE, or UNRESOLVED verdict.

## Failure Modes / Anti-Patterns

- Black rectangle over extractable text presented as redacted: a cosmetic overlay, never safe to release.
- Hidden OCR layer left beneath scanned page images.
- Redacted content surviving in annotations, form fields, metadata, bookmarks, or attachments.
- Incremental save history resurrecting pre-redaction object versions.
- Classification skipped, so overlays and true removals are reported identically.
- Release verdict claimed without checking every layer, or scope assumed instead of owner-supplied.
- Leaving `TBD`/`TODO` placeholders or UNRESOLVED items in a receipt presented as final.

## Worked Example

Raw brief: "Check the filing exhibits before public release; names and account numbers are blacked out."

Receipt excerpt: Claim inventory lists terms per page. Text-layer extraction finds zero hits. OCR check passes on scanned pages. Annotations, metadata, and attachments are clean. Every item classified TRUE_REMOVAL. Verdict SAFE_TO_RELEASE.

Fixture check: given `fixtures/redaction-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/redaction-bad.md` (black rectangles only, no layer checks) it emits `RESULT: FAIL` with blockers such as `missing-text-layer-check`, `missing-ocr-layer-check`, `missing-annotations-check`, `missing-metadata-check`, `visual-only-overlay`, and `missing-release-verdict`, exit code 1.

## Output Contract

- Redaction Claim Inventory (terms, pages, release context).
- Per-layer audit table (text layer, OCR/image layer, annotations and forms, metadata and bookmarks, attachments) with PASS / LEAK / UNRESOLVED.
- Redaction classification per item (COSMETIC_OVERLAY, VECTOR_REMOVAL_UNVERIFIED, TRUE_REMOVAL).
- Remediation plan and final release verdict SAFE_TO_RELEASE / DO_NOT_RELEASE / UNRESOLVED.

## Verification Before Finishing

- Run `python scripts/verify_pdf_redaction.py <receipt.md> --format text --dry-run` on the verification receipt and confirm exit code 0 (text-layer, OCR, annotations, metadata, and attachment checks present, classification and release verdict stated, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/verify_pdf_redaction.py`, `references/pdf-redaction-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and flag COSMETIC_OVERLAY when a black rectangle covers extractable text; never mark the document safe for release. Never claim a PDF is safely redacted without checking the text layer, OCR layer, annotations, attachments, and metadata. Do not decide what must be redacted legally; require an owner-supplied scope and flag gaps. If the PDF cannot be parsed, mark affected checks UNRESOLVED rather than assuming safe.

**Degraded mode:** if only rendered page images are available, state that text-layer and object inspection is unavailable and require the original PDF before sign-off; if the terms list is incomplete, list the terms actually searched and mark scope UNRESOLVED. If an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the active inputs and saved receipt before changing findings.

## Gotchas

- Searchable is leaked: if the viewer search finds a covered term, the redaction failed regardless of appearance.
- Rasterizing without re-OCR verification can preserve the very terms it was meant to destroy.
