# Creative Asset Privacy Rubric

## Table of Contents

- [1. Asset Inventory Rules](#1-asset-inventory-rules)
- [2. Metadata Exposure Rules](#2-metadata-exposure-rules)
- [3. Consent and Release Rules](#3-consent-and-release-rules)
- [4. Scope and Channel Rules](#4-scope-and-channel-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Asset Inventory Rules

- Inventory every asset by ID with capture date, planned distribution channel, and territory.
- Sample frames or clip timecodes are recorded per asset; clearance covers only sampled ranges.
- Captions alone never clear an asset: visual subjects must be checked against the release roster.
- Failure mode: a hero image clears review while a recognizable bystander in frame three was never listed.

## 2. Metadata Exposure Rules

- Review embedded EXIF/XMP per file before release. GPS latitude/longitude values are blockers until stripped.
- Device serial numbers and home-studio coordinates are identifying metadata and must be removed or redacted, with the removal method recorded.
- Never alter capture timestamps or fabricate release signatures to make an asset look clean; that is provenance tampering.
- Failure mode: the published file quietly carries the shoot location and camera serial to every downloader.

## 3. Consent and Release Rules

- Every recognizable person maps to a release-roster entry or is marked unreleased. Prominent unreleased subjects are blockers; incidental distant subjects are review items.
- Minors require a guardian-linked release entry plus the platform age-policy note; missing guardian linkage is a blocker.
- Vehicle plates, badge names, monitor documents, and private screens visible or legible in frame need blur/redaction or a property record.
- Failure mode: the lead subject signed, the child next to them did not, and both are in the paid campaign.

## 4. Scope and Channel Rules

- Compare each release's permitted use and expiry against the planned channel (paid, organic, editorial, internal) and embargo date.
- Editorial-only consent used in a paid placement is scope overreach, a blocker for that placement.
- Territory mismatches are flagged per asset, not averaged across the package.
- Failure mode: one broad `release` is stretched across channels it never covered.

## 5. Severity Classes

| Severity | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | GPS coordinates or EXIF retained; device serial present; prominent subject or minor without release/guardian record; legible plate/badge/screen detail; missing manifest, metadata review, or scope match | Hold the asset from release |
| WARN | Incidental unreleased subjects; ambiguous release-ID matches; unsampled timecode ranges | Review or crop/blur before release |
| INFO | Manifest complete, metadata stripped, releases mapped, scope matched per channel | Note as evidence; re-check on re-edits |

## 6. Edge Cases

- Metadata tools unavailable: request a text export or mark the metadata check pending, never assume GPS is absent.
- Video sampled only by thumbnails: cap clearance to sampled ranges and list timecodes needing manual review.
- Inconsistent release naming: match conservatively, flag ambiguous matches instead of merging people.
- Lost session context: re-read the manifest and release roster before continuing.
