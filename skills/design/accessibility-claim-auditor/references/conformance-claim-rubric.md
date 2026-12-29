# Conformance Claim Rubric

## Table of Contents

- [1. Claim Level Taxonomy](#1-claim-level-taxonomy)
- [2. Scope Coverage Checks](#2-scope-coverage-checks)
- [3. Method Sufficiency Checks](#3-method-sufficiency-checks)
- [4. Standard Version and Open Barriers](#4-standard-version-and-open-barriers)
- [5. Freshness and Remediation Evidence](#5-freshness-and-remediation-evidence)
- [6. Severity Classes](#6-severity-classes)
- [7. Anti-Patterns and Edge Cases](#7-antipatterns-and-edge-cases)

## 1. Claim Level Taxonomy

- `Full Conformance`: every applicable Level A/AA criterion met in the stated tested scope, with zero open A/AA non-conformances in that scope.
- `Partial Conformance`: some criteria unmet; the claim must enumerate the unmet criteria and the affected surfaces.
- `Supports`: VPAT/ACR row terminology for one criterion, never a whole-product conformance statement.
- `Committed to accessibility`: policy aspiration; it is not a conformance claim and must not be read as one.
- Unsupported signals: "fully compliant", "100% accessible", "WCAG certified". W3C/WAI issues no product certification, so a certification badge needs an identified third-party issuer plus a verifiable certificate.
- Concrete failure mode: renaming an aspiration as "meets WCAG 2.1 AA" without a tested scope behind it.

## 2. Scope Coverage Checks

- Every claimed surface (marketing site, authenticated app, iOS, Android, PDF, embedded widget, third-party iframe) must appear in the report's tested sample; otherwise tag it `OUTSIDE_REPORT_SCOPE`.
- A template or URL sample is not the product: 8 tested templates do not prove untested screens; state the tested sample size.
- Report title scope outranks marketing scope; report title limits bound the claim.
- Concrete failure mode: claim names mobile apps and PDFs while the report evaluates a web portal only.

## 3. Method Sufficiency Checks

- Automated scans (axe-core, WAVE, Lighthouse) detect a subset of criteria and cannot establish focus order logic, meaningful alt text, caption accuracy, screen-reader announcements, or cognitive comprehension.
- Manual expert review: cover keyboard operability, focus management, error identification, and reading order.
- Assistive-technology testing: NVDA, JAWS, VoiceOver, TalkBack, keyboard-only, screen magnification. A claim of full AA without AT testing leaves AT behaviour `[UNVERIFIED]`.
- Automated-only evidence behind a strong conformance claim is `METHOD_INSUFFICIENT_FOR_CLAIM`.
- Concrete failure mode: "0 errors in scanner" presented as "0 accessibility barriers".

## 4. Standard Version and Open Barriers

- Version and level must match exactly: WCAG 2.0 AA, 2.1 AA, 2.2 AA, Level A vs AA vs AAA; non-web documents add PDF/UA scope.
- WCAG 2.2 criteria absent from a 2.1 evaluation (Focus Not Obscured 2.4.11/2.4.12, Dragging Movements 2.5.7, Target Size 2.5.8, Consistent Help 3.2.6, Redundant Entry 3.3.7, Accessible Authentication 3.3.8) remain unevaluated.
- Open barriers: count report rows marked Partially Supports or Does Not Support, and open Level A/AA defects; any open A/AA barrier contradicts "all criteria met" (`OPEN_BARRIERS_CONTRADICTION`). Cite exact criterion IDs.
- `Not Applicable` is valid only when the feature genuinely does not exist; it is invalid when a feature exists but is unsupported (`SUSPECT_NA_SCOPE`).
- Concrete failure mode: a 2.1 AA report cited for a 2.2 AA claim with no delta evaluation.

## 5. Freshness and Remediation Evidence

- Record the report date and the gap to the claim date; an undated report cannot support "current" or "compliant today".
- A statement may carry a stated freshness window; a report older than that window is `STALE_OR_UNVERIFIED_DATE`.
- "All issues resolved" requires an independent re-test on production, not a merge note or staging assertion: otherwise `REMEDIATION_UNVERIFIED`.
- Concrete failure mode: developer merge message treated as conformance evidence.

## 6. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing supplied report; claim names a standard/level the report never evaluated; open A/AA barrier asserted as met; certification claim with no issuer or certificate; report unreadable or BOM-corrupted; unresolved placeholder | Fail the audit; claim must not publish |
| WARN | Automated-only method behind a strong claim; surface outside report scope; stale report; unresolved remediation; partial VPAT row visibility | Publish only with narrowed, qualified wording |
| INFO | Aspirational phrasing, missing feedback contact, wording improvements | Advisory, no gate |

## 7. Anti-Patterns and Edge Cases

- Anti-patterns: blanket "fully accessible"; "certified by W3C"; partial VPAT read as full AA; VPAT Supports row generalized to the whole product.
- Edge case: only 3 VPAT rows supplied out of ~50 criteria means full AA is unverifiable (`PARTIAL_VPAT_VISIBILITY`), even when each supplied row is clean.
- Edge case: report tested core journeys only; other journeys stay `[UNVERIFIED]`, not failed.
- Edge case: iframe or embedded widget owned by a third party needs its own evidence; consent-free inclusion is not coverage.
- Edge case: legal ADA/EAA/Section 508 compliance is a counsel determination; never assert it from an audit report.
- Edge case: lost session context requires re-reading the supplied statement and report before any verdict is repeated.
