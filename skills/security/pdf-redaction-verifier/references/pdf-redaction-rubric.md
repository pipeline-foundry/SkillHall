# PDF Redaction Rubric

## Table of Contents

- [1. Text-Layer and OCR Rules](#1-text-layer-and-ocr-rules)
- [2. Annotations, Metadata, and Attachments Rules](#2-annotations-metadata-and-attachments-rules)
- [3. Classification and Release Verdict Rules](#3-classification-and-release-verdict-rules)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)

## 1. Text-Layer and OCR Rules

- The text-layer extraction check searches extractable text per page for every redacted term, including partial tokens, hyphenated line breaks, and case variants; any hit is a leak even when a black rectangle covers it visually.
- The OCR layer check covers scanned pages: no hidden OCR text layer may sit beneath page images, and rasterized output is re-OCR'd to confirm no redacted term survives.
- Concrete failure modes: black-box overlay drawn over intact text objects (COSMETIC_OVERLAY); redaction applied to the rendered view only; search highlights still finding covered terms.
- A visual-only overlay is never a redaction, however clean the rendered page looks.

## 2. Annotations, Metadata, and Attachments Rules

- Annotations and form fields are checked for redacted content: comments, sticky notes, popup text, field values, and link targets all count as content layers.
- Metadata is checked and stripped: document-info fields, XMP packets, outline and bookmark labels, and authoring-tool strings can carry the removed content.
- Attachments and embedded files are inventoried and checked; incremental revision history must not resurrect pre-redaction object versions.
- Anti-pattern: flattening annotations cosmetically while their underlying objects and popups remain in the file.

## 3. Classification and Release Verdict Rules

- Every redacted item is classified: COSMETIC_OVERLAY (drawing over intact text), VECTOR_REMOVAL_UNVERIFIED (object removal claimed but not proven), or TRUE_REMOVAL (objects removed or page rasterized and re-verified).
- The verification receipt reports per-layer status (PASS / LEAK / UNRESOLVED) and an overall release verdict: SAFE_TO_RELEASE only when every layer passes, otherwise DO_NOT_RELEASE.
- Remediation starts from the pre-redaction source: true object removal or rasterization, annotation flattening, metadata sanitization, attachment removal, then a full re-check of every layer.
- The redaction scope itself (what must be hidden) comes from the document owner; this rubric verifies removal, not legal sufficiency.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing text-layer check; missing OCR layer check; missing annotations check; missing metadata check; missing attachment check; missing overlay classification; missing release verdict; visual-only overlay accepted; unresolved placeholder; UTF-8 BOM | Fail-closed: DO_NOT_RELEASE |
| WARN | Term list incomplete for some pages; incremental history uninspectable; rasterization quality unstated | Verdict stays UNRESOLVED until closed |
| INFO | Bookmark labels checked but outline source unstated | Track to closure |

## 5. Edge Cases

- Image-only pages with no OCR available: mark the OCR check UNRESOLVED rather than assuming safe.
- Only rendered page images supplied: text-layer and object inspection are unavailable; require the actual PDF before sign-off.
- Partial tokens across line breaks: search normalized text (hyphenation and whitespace removed) as well as raw extraction.
- Lost session context: re-read the redaction claim inventory and current receipt before changing findings.
