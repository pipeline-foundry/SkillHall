# Stock Provenance Rubric

## Table of Contents

- [1. Source Provenance Rules](#1-source-provenance-rules)
- [2. License Scope and Commercial Use](#2-license-scope-and-commercial-use)
- [3. Attribution and Redistribution](#3-attribution-and-redistribution)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Levels](#5-severity-levels)
- [6. Edge Cases](#6-edge-cases)

## 1. Source Provenance Rules

- Every asset row carries a stable asset ID, asset type, direct vendor/source URL, and a purchase receipt, invoice, or order ID.
- Provenance tiers are strictly defined: `TIER_A_VERIFIED` requires both a matching receipt/invoice ID and supplied license terms on file; `TIER_B_PARTIAL` has a source URL but no confirmed license tier; `TIER_C_UNKNOWN` covers rehosted files, screenshots, ripped audio, or missing URLs.
- Shortened links (bit.ly, tinyurl, t.co) hide the true vendor domain; record verbatim and mark final domain `[UNRESOLVED]`.
- Never fabricate license URLs, purchase receipts, or vendor names.

## 2. License Scope and Commercial Use

- Record an explicit license URL and license tier covering the intended commercial use: seat count, print-run cap, broadcast/streaming rights, editorial-only restrictions, and redistribution or template-inclusion terms.
- Compare licensed scope against actual deployment (number of machines, units printed, campaign channels, client handoffs); excess is an escalation to procurement/legal.
- Missing print quantities or seat counts make that scope check pending, not compliant.
- Label outputs as operational compliance checks for legal review; never give copyright infringement or fair-use rulings.

## 3. Attribution and Redistribution

- Include the verbatim credit string and required placement notes from the supplied license.
- Flag embedded fonts or raw asset files in client deliverables and source handoffs as `REDISTRIBUTION_RISK` when license text restricts raw sharing.
- Unresolved `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` tokens fail the release gate.

## 4. Anti-Patterns

- Marking an asset `TIER_A_VERIFIED` from a vendor logo or marketing page alone.
- Treating a receipt ID as proof of commercial use without the license scope text.
- Copying an attribution string from another asset or guessing a credit line.
- Assuming editorial-only or personal-use licenses cover advertising or template resale.

## 5. Severity Levels

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing source URL/provenance, missing license URL, missing attribution/credit, missing commercial-use entitlement proof, `TIER_A_VERIFIED` without receipt ID, UTF-8 BOM, unresolved placeholder | Hold publication sign-off |
| WARN | `TIER_C_UNKNOWN` asset present, shortened source URL, editorial-only or personal-use restriction without replacement note | Escalate to art producer / procurement; resolve before release |
| INFO | Formatting or ledger ordering improvements, optional provenance metadata | Track as hygiene |

## 6. Edge Cases

- License terms behind a login: tag `[SOURCE-MISSING]`, cap verdict at `TIER_B_PARTIAL`.
- Font embedded in a compiled game build rather than shipped raw: still record entitlement and attribution; note embedding terms explicitly.
- Public-domain or CC0 asset: cite the license URL and origin record; do not downgrade to `TIER_C_UNKNOWN` solely because no purchase exists.
- Re-anchoring after context loss: re-read the active manifest and saved deliverable before changing findings.
