---
name: vendor-assurance-verifier
description: "Verifies vendor security whitepaper, compliance badge, and questionnaire claims against supplied SOC 2 reports, ISO 27001 certificates, and penetration-test summaries, checking attestation type, system scope, period freshness, auditor exceptions, carve-outs, complementary user entity controls, subprocessors, and breach notification commitments. Use when procurement or security review must decide whether a vendor claim is actually backed by a supplied document. Do not use for triaging legal contract clauses, scoring general commercial vendor selection, or issuing formal legal compliance certifications."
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

# Vendor Assurance Verifier

A "SOC 2 certified" badge can hide a design-only report, a system carve-out, or coverage that ended two years ago. Tie every vendor claim to exact report scope, testing window, exceptions, and complementary user controls.

Honest status: Layer-1 static contract with verifier-backed depth. The deterministic verifier and the domain rubric exist and are cited below; empirical effectiveness is unmeasured and this revision carries no empirical verification badge.

## Inputs Expected

- Vendor claims with locators: website badges, questionnaire answers, whitepaper text, sales deck slides.
- Supplied assurance documents: SOC 2 reports or permitted summaries, ISO certificates with scope statements, penetration-test summaries.
- Questionnaire responses with cited evidence attachments.
- Your organization's required controls baseline and the data-sensitivity tier of the integration.

## Abstract Capability Contract

- `list_workspace` to enumerate supplied claims, reports, and certificates.
- `read_target` to inspect scope paragraphs, testing periods, exceptions, and carve-out language.
- `search_corpus` to locate subprocessor lists, control descriptions, and user entity control sections.
- `check_ref` to compare report periods and system boundaries against claimed coverage and your data flows.
- `run_verifier` to execute `scripts/audit_vendor_assurance.py` and capture raw output.
- `emit_report` to deliver the claim matrix, freshness table, and gap worklist.

## Execution Protocol

1. Split compound vendor statements into atomic claims, each with claim ID, exact wording, and a document locator.
2. Establish authority and type per claim: Type II covers operating effectiveness over a period, Type I covers design at a point in time, an accredited certificate covers a certified scope, and marketing text carries the lowest authority.
3. Check five scope dimensions: the system or service actually covered, the testing period, auditor exceptions and opinion type, carve-outs under the inclusive or carve-out method, and complementary user entity controls.
4. Verify certificate body details: certification number, accredited issuer, issue and expiry date, and legal entity name.
5. Compare quantitative claims such as remediation SLAs or zero-incident statements against exact report wording, and mark anything outside report scope as not covered.
6. Classify each claim as supported, scope mismatch, stale coverage, mislabeled attestation, user-control dependent, or source missing.
7. Deliver the verification matrix plus a follow-up list naming the exact documents to request and the user controls your own team must operate.

## Failure Modes / Anti-Patterns

- Treating a website badge or questionnaire checkbox as independent audit evidence.
- Accepting a Type I design report as proof of operating effectiveness.
- Reading a report that covers a sibling product as coverage for the service your data enters.
- Ignoring carve-outs and assuming the vendor's cloud provider controls are the vendor's own.
- Approving a vendor while the complementary user controls remain unperformed on your side.
- Issuing a legal compliance certification instead of a documentary verification.

## Worked Example

Claims: "SOC 2 Type II certified for the analytics platform", "ISO 27001 certified", "breach notification within 72 hours". Supplied: a Type II report naming the analytics platform with a coverage period ending 2026-06-30, an ISO certificate with a scope statement and expiry in 2027, and an agreement security exhibit stating 72 hours.

Verdicts: all three supported. Notes recorded: zero auditor exceptions, cloud infrastructure under the carve-out method with provider controls separate, two reviewed subprocessors, and user controls for SSO plus quarterly access review left with our own team. The reviewer accepts the residual risk and tracks the user-control checklist internally; no legal certification is issued.

Fixture check: `fixtures/vendor-assurance-good.md` yields `RESULT: PASS`, exit code 0. `fixtures/vendor-assurance-bad.md` yields `RESULT: FAIL` with missing scope, missing expiry, missing subprocessor list, and missing breach SLA, exit code 1.

## Output Contract

- Claim verification matrix: claim ID, vendor wording, source document with page or section, verdict, evidence detail.
- Report scope summary: period tested, services in scope, exceptions, carve-outs, relevant user controls.
- Document freshness table comparing period end and expiry against the review date and any bridge letter.
- Gap and follow-up worklist for the vendor security contact and for internal control owners.

## Verification Before Finishing

- Run `python scripts/audit_vendor_assurance.py <packet> --format text --dry-run` and confirm exit code 0 with no blockers.
- Re-run with `--format json` to attach the matrix to the procurement record.
- Confirm every claim cites a document locator and that no verdict rests on marketing text alone.
- Confirm each cited path exists: `scripts/audit_vendor_assurance.py`, `references/vendor-assurance-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP if the only evidence is a marketing badge or an unreturned questionnaire: mark the claim source missing and do not treat the badge as report evidence.

STOP before providing a formal legal compliance determination; deliver documentary verification for security and compliance reviewers instead.

ESCALATE to the security lead and legal when a vendor processing restricted data, such as health or financial records, shows a scope mismatch or expired coverage.

**Degraded mode:** if the full report is restricted and only a bridge letter plus opinion summary is supplied, verify only the period and scope stated there and mark control exceptions source missing. When a vendor claims ISO compliance without a certificate number, record the claim verbatim and mark the certificate fields unverified. If only a penetration-test executive summary exists, note that it omits reproduction evidence and request an attestation letter with test dates and open-finding status. After lost session context, re-anchor on the supplied packet before changing findings.

## Gotchas

- A bridge letter covers the gap period only; it does not extend the original opinion.
- Certificate expiry and report period end are different dates; check both.
- A rep letter or self-assessment is not an attestation, whatever the PDF header says.
