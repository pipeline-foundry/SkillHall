# Vendor Assurance Rubric

## Table of Contents

- [1. Attestation Authority and Scope](#1-attestation-authority-and-scope)
- [2. Freshness, Subprocessors, and Breach SLA](#2-freshness-subprocessors-and-breach-sla)
- [3. Claim Verification and Anti-Patterns](#3-claim-verification-and-anti-patterns)
- [4. Severity Levels](#4-severity-levels)
- [5. Edge Cases](#5-edge-cases)

## 1. Attestation Authority and Scope

- Split compound claims into atomic verifiable claims with exact wording and document locators.
- Distinguish independent SOC 2 Type II (operating effectiveness over a period), SOC 2 Type I (design at a point in time), accredited ISO 27001 certificate, and self-attested marketing statements.
- SOC 2 Type I described as "SOC 2 certified" is `MISLABELED_ATTESTATION`.
- Verify five scope dimensions: specific system/services covered, testing period, auditor exceptions/qualifications, carve-outs (inclusive vs carve-out method), and Complementary User Entity Controls (CUECs).
- Check certificate number, accredited issuer, legal entity name, and issue/expiry date; a different parent or subsidiary entity is `ENTITY_MISMATCH`.

## 2. Freshness, Subprocessors, and Breach SLA

- Record report period end or certificate expiry date (`YYYY-MM-DD`) and compare against the assessment date; coverage ending more than 12 months earlier without a bridge letter is `STALE_COVERAGE`.
- Require a documented subprocessor list (or an explicit no-subprocessor statement) and verify each subprocessor against the vendor's data flows.
- Require a breach notification SLA expressed in hours or days and confirm it is backed by the supplied contract or security terms.
- Verify quantitative claims against exact report wording; marketing numbers outside report scope are `NOT_COVERED_BY_REPORT`.

## 3. Claim Verification and Anti-Patterns

- Classify every claim as `SUPPORTED`, `SCOPE_MISMATCH`, `STALE_COVERAGE`, `MISLABELED_ATTESTATION`, `CUEC_DEPENDENT`, or `[SOURCE-MISSING]`.
- Never treat a website badge or questionnaire checkbox as independent audit evidence.
- Never provide formal legal compliance certification; provide documentary evidence verification for security and compliance reviewers.
- Unresolved `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` tokens fail the verification gate.

## 4. Severity Levels

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing SOC 2 / ISO 27001 attestation, missing explicit system/service scope, missing expiry or period-end date, missing subprocessor list, missing breach SLA, stale coverage without bridge letter, UTF-8 BOM, unresolved placeholder | Do not approve vendor; escalate to CISO/legal |
| WARN | Type I report marketed as certification, entity mismatch, unconfirmed CUECs, executive-summary-only evidence | Request bridge letter, certificate PDF, or CUEC checklist |
| INFO | Formatting or citation polish in the verification matrix | Track as hygiene |

## 5. Edge Cases

- Full SOC 2 report under NDA: verify only period and scope in permitted executive summary plus bridge letter; mark control exceptions `[SOURCE-MISSING]`.
- "ISO compliant" with no certificate number: record claim verbatim and mark certificate fields `[UNVERIFIED]`.
- Restricted data (health, financial, children's data) with scope mismatch or expired coverage: mandatory `[ESCALATE]`.
- Pen-test summary older than 12 months or covering a thin application slice: note residual coverage gap and request attestation letter with test dates.
