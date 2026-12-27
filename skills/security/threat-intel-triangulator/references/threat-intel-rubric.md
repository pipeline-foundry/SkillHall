# Threat Intelligence Triangulation Rubric

## Table of Contents

- [1. Source Independence and Echo Control](#1-source-independence-and-echo-control)
- [2. IOC Freshness and Confidence Calibration](#2-ioc-freshness-and-confidence-calibration)
- [3. Handling and Defensive Action Rules](#3-handling-and-defensive-action-rules)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Levels](#5-severity-levels)
- [6. Edge Cases](#6-edge-cases)

## 1. Source Independence and Echo Control

- Inventory each report by origin tier: primary victim/law-enforcement disclosure, vendor with first-party telemetry, vendor citing another vendor, or aggregator/news summary.
- Count reports sharing one unconfirmed upstream origin as ONE echo cluster; never treat circular vendor echo as independent corroboration.
- A single source or echo cluster yields `SINGLE_SOURCE_CLAIM`; independent primary/telemetry agreement yields `SUPPORTED_CONSENSUS`; conflicting credible sources yield `CONTESTED`.
- Require at least two distinct independent source domains plus an explicit corroboration statement before promoting an attribution or IOC claim.

## 2. IOC Freshness and Confidence Calibration

- Every IOC carries `first-seen` and `last-seen` dates (`YYYY-MM-DD`), a source locator, and a TLP marking (`TLP:CLEAR`, `TLP:GREEN`, `TLP:AMBER`, `TLP:RED`).
- IOCs whose last-seen date is more than 90 days before the report date are `IOC_DECAY_RISK` and must not enter auto-blocklists.
- Preserve publisher hedges (`low/moderate/high confidence`, `suspected`, `possible overlap`) verbatim; never upgrade "possible overlap with group X" into "Group X carried out the attack".
- Shared infrastructure or malware-family strings prove `INFRASTRUCTURE_OVERLAP_ONLY`, not actor identity.

## 3. Handling and Defensive Action Rules

- Reconcile timeline and victim-count contradictions by preserving exact numbers and dates side by side (`DIRECT_CONTRADICTION`, `TIME_PERIOD_MISMATCH`, `DEFINITION_MISMATCH`, `UNRESOLVED_DISCREPANCY`); never average conflicting counts.
- Prefer hunt-before-block guidance and TTP-based detections over brittle hashes; check false-positive blast radius before recommending automatic blocking.
- Escalate to incident response if supplied indicators match active compromise in the defender's own logs.
- Unresolved `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` tokens fail the synthesis gate.

## 4. Anti-Patterns

- Citing three vendor blogs that all quote the same initial post as three independent confirmations.
- Shipping an undated IP or domain directly to a perimeter blocklist.
- Automatic blocking of shared CDN, cloud, or residential IP ranges without `BLOCK_BLAST_RADIUS_HIGH`.
- Inventing hashes, actor aliases, or report URLs to fill a matrix cell.

## 5. Severity Levels

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Single-source uncorroborated claim, missing confidence rating, missing TLP marking, missing IOC first-seen/last-seen timestamp, stale IOC (>90 days), UTF-8 BOM, unresolved placeholder | Hold synthesis; block auto-block recommendation |
| WARN | Auto-block guidance without blast-radius assessment, paywalled `SECONDARY-ONLY` claims, circular echo clusters | Mark caveat and downgrade confidence |
| INFO | Alternate spellings of actor aliases, optional TTP enrichment | Track as context |

## 6. Edge Cases

- Paywalled full reports: tag `SECONDARY-ONLY` and cap attribution confidence below publisher originals.
- Shared hosting or dynamic IP reused across years: treat as `IOC_DECAY_RISK` even if a recent blog mentions the address.
- No dates in source reports: mark `[UNRESOLVED]` and declare IOCs unsuitable for auto-block.
- Large report bundles: reconcile one claim dimension per pass while maintaining a cumulative source-locator ledger.
