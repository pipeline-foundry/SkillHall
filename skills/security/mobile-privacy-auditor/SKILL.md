---
name: mobile-privacy-auditor
description: "Use when reviewing mobile app permission and data-flow inventories, third-party SDK behavior, telemetry disclosures and user controls against supplied evidence and current official platform requirements. Do not use for legal certification, privacy policy drafting, runtime penetration testing, manifest edits or backend retention audits; the boundary is an evidence-based discrepancy review with verification gaps."
license: MIT
metadata:
  version: "1.1.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Mobile Privacy Auditor

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_mobile_privacy.py` deterministic verifier, `references/mobile-privacy-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Review mobile permissions, SDK data flows, disclosures, and user controls against supplied evidence, with explicit verification limits and no certification.

## Inputs Expected

- App manifests or Info.plist and permission declarations for the target app version.
- SDK and dependency inventory with versions and known data-collection behavior.
- Store privacy labels, Data safety responses, privacy policy text, and consent flows.
- Telemetry or data-flow inventory plus user-control specifications for consent, tracking opt-out, and deletion.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_mobile_privacy.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance and distinguish observations from assumptions.
- `emit_report` to deliver the discrepancy review with evidence, confidence, and requested artifacts; no certification.

## Execution Protocol

1. Establish app version, platform, and evidence baseline; verify applicable platform requirements from current official documentation and record the source and retrieval date, or mark verification unavailable.
2. Inventory declared and runtime permissions and sensitive APIs, mapping each to a user-facing feature, purpose, consent timing, and minimization need.
3. Inventory third-party SDKs and telemetry events or identifiers, recording initialization timing, data types, purpose, sharing, retention, and consent gating from version-specific documentation or supplied test evidence; collect nothing before consent.
4. Compare the inventory against App Store privacy labels, Google Play Data safety, the privacy policy, and in-app notices; flag missing, contradictory, or unverified data types as tracking-disclosure gaps.
5. Review user controls such as granular permissions, tracking opt-out, consent withdrawal, account deletion, and data access, verifying each control maps to the data flow it governs.
6. Check platform-specific requirements that apply, such as tracking permission, only when supported by evidence and current official guidance.
7. Record findings as confirmed discrepancy, unverified behavior, or legal-review item, with requested evidence; never certify compliance.

## Failure Modes / Anti-Patterns

- No SDK inventory, so an SDK collects data nobody disclosed.
- Tracking or telemetry starts before consent, or consent timing is never stated.
- Disclosure mismatch: inventory, privacy label, Data safety, and policy disagree on a data type.
- Permissions with no feature purpose, or sensitive data collected beyond the stated purpose.
- User controls that exist in settings but map to no actual data flow.
- Platform requirements asserted from memory instead of current official documentation.
- Leaving `TBD`/`TODO` placeholders or undated sources in a review presented as complete.

## Worked Example

Raw brief: "Review the shopping app before release: permissions, analytics SDK, privacy labels, and opt-out story."

Review excerpt: SDK inventory lists each third-party SDK with version and purpose. Telemetry inventory maps events to types and retention. Consent timing puts the tracking permission before any identifier is read. Disclosure table reconciles inventory against privacy label and Data safety. Data minimization caps location granularity and retention. User controls map opt-out and deletion to the flows they stop.

Fixture check: given `fixtures/mobile-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/mobile-bad.md` (launch-time permissions, startup analytics, stale listings) it emits `RESULT: FAIL` with blockers such as `missing-sdk-inventory`, `missing-consent-timing`, `missing-tracking-disclosure`, `missing-data-minimization`, and `missing-user-controls`, exit code 1.

## Output Contract

- Permission and data-flow inventory with feature purpose, consent timing, and evidence.
- SDK telemetry inventory and disclosure discrepancy table with status and confidence.
- User-control review and platform-requirement verification notes with sources, dates, and gaps.
- Requested evidence and legal-review items, without certification.

## Verification Before Finishing

- Run `python scripts/audit_mobile_privacy.py <review.md> --format text --dry-run` on the review and confirm exit code 0 (SDK inventory, consent timing, tracking disclosure, data minimization, permission purpose, user controls, and data-flow inventory all present, no unresolved placeholders).
- Re-run with `--format json` for a machine-readable finding list.
- Confirm every path cited here exists on disk: `scripts/audit_mobile_privacy.py`, `references/mobile-privacy-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP and mark the review provisional when SDK versions, event schemas, or runtime-behavior evidence are missing; list the artifacts needed instead of filling gaps by assumption. Escalate legal interpretation, children's-privacy conclusions, and certification requests to counsel or the privacy owner. If current platform requirements cannot be verified from authoritative documentation, record a verification gap rather than claiming compliance.

**Degraded mode:** deliver a static discrepancy review from manifests, SDK documentation, and disclosures with runtime tests listed as unverified, plus an evidence request list per mismatch. If an artifact or measurement is unavailable, state that evidence is pending. After lost session context, re-read the supplied inventories and disclosures before continuing.

## Gotchas

- An SDK initialized at launch collects before consent no matter what the consent screen says later.
- A privacy label that disagrees with the inventory is a finding even when both look plausible alone.
