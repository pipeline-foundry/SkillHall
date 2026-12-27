---
name: creative-asset-privacy-auditor
description: Audit photography and video release packages for depicted-person consent coverage, on-set privacy intrusions, and embedded capture metadata before public release. Use when you have a shoot release manifest, still frames or video clips, and captions scheduled for publication or client delivery and need a release-readiness audit. Do not use for auditing source repositories or build archives for credentials, drafting model release contracts, or general runtime data-flow privacy audits.
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Creative Asset Privacy Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_creative_assets.py` deterministic verifier, `references/creative-asset-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Check what a lens captured and embedded, not just what a caption says. Cross-check every recognizable person, minor, plate, screen, and coordinate against the release scope.

## Inputs Expected

- Shot list and asset manifest with file IDs, capture dates, distribution channel, territory.
- Model, property, and minor guardian release log with permitted uses and expiry dates.
- Sampled frames or clip timecodes and raw metadata extracts (EXIF/XMP, GPS, serials).
- Campaign territory and embargo constraints.

## Abstract Capability Contract

- `read_target` to inspect the manifest, sampled frames, metadata extracts, and release log.
- `run_verifier` to execute `scripts/audit_creative_assets.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver per-asset verdicts, the subject-to-release ledger, and remediation notes.

## Execution Protocol

1. Inventory each asset ID with planned channel, territory, capture date, and sampled ranges.
2. Extract embedded metadata per file; flag GPS coordinates, studio coordinates, and device serials.
3. List every recognizable person, minor, plate, badge, monitor document, and logo; map each to a release entry or mark unreleased.
4. Classify unreleased subjects: prominent is a blocker, incidental is review-needed.
5. Compare release scope and expiry against channel and embargo date; flag editorial-only consent in paid placements.
6. For minors, require guardian-linked release plus platform age-policy note.
7. Emit per-asset verdicts (CLEAR, HOLD_METADATA, HOLD_CONSENT, HOLD_SCOPE) with minimal remediation, without altering source media.

## Failure Modes / Anti-Patterns

- Unredacted EXIF/GPS coordinates or device serials in files slated for release.
- Recognizable subjects, especially minors, with no matching release or guardian record.
- Legible plates, badge names, or private screen text left unblurred.
- Scope overreach: editorial consent used for paid placement, or expired consent reused.
- Clearing assets from captions alone, or beyond the sampled ranges.
- Altering timestamps or fabricating releases to make a package look clean.

## Worked Example

Raw brief: "Audit our spring campaign package before publication: two hero assets, a release manifest, and metadata extracts are ready."

Record excerpt: Asset manifest lists channels and territory. EXIF reviewed and stripped; GPS coordinates none present after stripping; device serial fields removed. Model releases cover both recognizable adults; no minors depicted; plate not legible at delivery resolution. Permitted use matches the planned paid and organic channels.

Fixture check: given `fixtures/creative-assets-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/creative-assets-bad.md` (retained EXIF, GPS values, serial present, unreleased lead and minor, legible plate) it emits `RESULT: FAIL` with `exif-retained`, `unredacted-gps-coordinates`, `device-serial-present`, `missing-release-on-file`, and `minor-without-guardian-release` blockers, exit code 1.

## Output Contract

- Asset release matrix: asset ID, channel, verdict tag, remediation action.
- Subject-to-release mapping ledger (person/plate/screen locator to release ID or blocker).
- Embedded metadata exposure list naming exact fields and removal method.
- Escalation queue for counsel, producer, or guardian confirmation.

## Verification Before Finishing

- Run `python scripts/audit_creative_assets.py <release-record.md> --format text --dry-run` on the record and confirm exit code 0 (asset manifest present, EXIF reviewed, model releases and consent coverage recorded, scope/channel match recorded, no retained-GPS/serial/unreleased-subject blockers, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_creative_assets.py`, `references/creative-asset-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before declaring a release legally sufficient; deliver an operational evidence checklist for counsel or the producer. Refuse requests to alter timestamps or fabricate signatures. ESCALATE when recognizable minors or sensitive private locations appear with no guardian or property record, emitting `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

**Degraded mode:** if metadata tools are unavailable, request a text export or mark the metadata check pending rather than assuming GPS is absent; if video cannot be sampled beyond thumbnails, cap clearance to sampled ranges and list timecodes for manual review; match inconsistent release IDs conservatively. After lost session context, re-read the manifest and roster before continuing.

## Gotchas

- The caption describes the intended photo; the metadata and frame edges describe the actual one.
- Metadata stripping is remediation; timestamp editing is tampering. Only the first is allowed here.
