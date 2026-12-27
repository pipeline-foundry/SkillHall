---
name: stock-provenance-auditor
description: "Audits creative asset manifests for stock images, fonts, music loops, brushes, and 3D models: source provenance, purchase receipts, license-tier scope such as seats, print run, broadcast, and redistribution, plus mandatory attribution and credit strings. Use when a campaign, template, game build, or print run must be cleared for release and third-party creative assets need source, license, and credit evidence reconciled. Do not use for auditing software package lockfiles or binaries, giving legal rulings on infringement or fair use, or judging artistic quality."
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

# Stock Provenance Auditor

Creative files carry hidden supply chains just like code dependencies. Reconcile where each asset came from, which license tier was purchased, and how it is embedded or redistributed, then gate release on the evidence actually supplied.

Honest status: Layer-1 static contract with verifier-backed depth. The deterministic verifier and the domain rubric exist and are cited below; empirical effectiveness is unmeasured and this revision carries no empirical verification badge.

## Inputs Expected

- Asset manifest as CSV, JSON, or Markdown with filenames, asset types, and vendor or source URLs.
- Purchase receipts, invoices, or order IDs per asset.
- Supplied license summaries or certificates: seat counts, print-run caps, broadcast scope, redistribution terms.
- Deployment context: units printed, machines using a font, channels in use, client handoff bundles.
- Required attribution strings and their placement requirements.

## Abstract Capability Contract

- `list_workspace` to enumerate supplied manifests, invoices, and license documents.
- `read_target` to inspect manifest rows, receipt IDs, and license terms with locators.
- `search_corpus` to match each asset filename and provenance ID across invoices and credit blocks.
- `check_ref` to cross-check license tier fields against the planned deployment.
- `run_verifier` to execute `scripts/audit_stock_provenance.py` and capture raw output.
- `emit_report` to deliver the ledger, mismatch table, and release gate summary.

## Execution Protocol

1. Normalize manifest rows into one ledger entry per unique asset: asset ID, type, source URL or vendor, and receipt or order ID.
2. Classify provenance: `TIER_A_VERIFIED` requires both a matching receipt and supplied license terms; `TIER_B_PARTIAL` has a source but no confirmed tier; `TIER_C_UNKNOWN` covers rehosted files, screenshots, ripped audio, and missing URLs.
3. Compare licensed scope with actual deployment: seats against machines, print cap against planned units, editorial-only against commercial use, redistribution against client handoff.
4. Flag raw font or asset files inside client deliverables and source handoffs as redistribution risk when the license restricts raw sharing.
5. Verify attribution: the verbatim credit string, required link placement, and share-alike notices from the supplied license summary.
6. Order remediation by effort: obtain the missing invoice or license file, upgrade the tier, replace the asset, or add the credit line.
7. Publish a release gate summary with counts per tier and the blockers that prevent sign-off.

## Failure Modes / Anti-Patterns

- Marking an asset `TIER_A_VERIFIED` from a vendor logo or marketing page with no receipt and no license text on file.
- Treating a receipt ID as proof of commercial use without reading the license scope.
- Copying an attribution string from another asset or inventing a plausible one.
- Assuming an editorial-only or personal-use license covers advertising, resale, or templating.
- Recording a shortened link as if it named the vendor, instead of marking the final domain unresolved.
- Inventing license URLs or order IDs so a compliance sheet looks complete.

## Worked Example

Manifest row: font F-01, source URL supplied, receipt ID INV-201, license PDF on file granting five desktop seats and no raw-file redistribution. Deployment: nine designer machines and the TTF included in the client handoff bundle.

Verdict: provenance `TIER_A_VERIFIED`, with two scope mismatches — seat overage of four on nine machines against five seats, and a redistribution risk because the raw TTF ships to the client. Remediation: purchase the additional seats and ship an outline or webfont deliverable instead of the raw TTF, or obtain a written client-font agreement. Flagged as an operational compliance check for legal review, with no infringement ruling given.

Fixture check: `fixtures/stock-provenance-good.md` yields `RESULT: PASS`, exit code 0. `fixtures/stock-provenance-bad.md` yields `RESULT: FAIL` with unverified tier A, missing source, missing license URL, missing attribution, and missing receipt blockers, exit code 1.

## Output Contract

- Provenance ledger: asset ID, tier, source reference, and receipt or order identifier.
- License-scope mismatch table covering seats, print run, editorial-only, redistribution, and attribution.
- Missing-evidence and credit-remediation worklist ordered by release impact.
- Release gate summary with per-tier counts and the owner handoff to procurement, legal, or the art producer.
- Explicit status tags on every material claim, with unresolved evidence marked.

## Verification Before Finishing

- Run `python scripts/audit_stock_provenance.py <manifest> --format text --dry-run` and confirm exit code 0 with no blockers.
- Re-run with `--format json` to attach the machine-readable ledger to the sign-off packet.
- Confirm no asset is marked tier A without both a receipt ID and license terms on file.
- Confirm each cited path exists: `scripts/audit_stock_provenance.py`, `references/stock-provenance-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before giving legal rulings on infringement, fair use, or license enforceability; label the output as an operational compliance check for legal review. STOP if asked to invent receipts, fabricate license URLs, or pull assets from unauthorized mirrors: refuse and mark the asset `TIER_C_UNKNOWN`.

ESCALATE to legal and procurement when a print cap, seat count, or broadcast scope is exceeded, or when raw asset redistribution is suspected.

**Degraded mode:** if license terms sit behind a login and are not supplied, tag the license-scope fields as source-missing and cap the verdict at `TIER_B_PARTIAL`. If a manifest URL is shortened or redirected, record it verbatim and mark the final vendor domain unresolved instead of guessing. If print quantities or seat counts are absent from the brief, mark those checks pending rather than assuming compliance. After lost session context, re-read the active manifest and the saved deliverable before changing findings.

## Gotchas

- A public-domain or CC0 asset is cited by license URL and origin record; do not downgrade it solely because no purchase exists.
- A font embedded in a compiled build still needs recorded entitlement and attribution.
- Seat counts are per licensed user, not per install; state the interpretation used.
