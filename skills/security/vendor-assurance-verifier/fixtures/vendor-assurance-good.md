# Vendor Assurance Verification — Northwind Analytics

Assessment date: 2026-09-01
Vendor claim under review: "SOC 2 Type II certified for the analytics platform, ISO 27001 certified, breach notification within 72 hours."

## Claim verification matrix

| Claim ID | Vendor wording | Source document | Verdict |
|---|---|---|---|
| V1 | "SOC 2 Type II certified" | SOC 2 Type II report, section 1 coverage | SUPPORTED |
| V2 | "ISO 27001 certified" | Certificate IS-77120, scope statement | SUPPORTED |
| V3 | "Breach notification within 72 hours" | Master services agreement, security exhibit | SUPPORTED |

## Report scope summary

- Scope: the Northwind analytics platform and its production environment are named in the report system description.
- Period tested: report date: 2026-06-30; coverage period 2025-07-01 to 2026-06-30, well inside the 12 month freshness window.
- Certificate expiry: 2027-04-15 for certificate IS-77120, issued by an accredited certification body.
- Exceptions: zero exceptions noted by the auditor; opinion is unqualified.
- Carve-outs: cloud infrastructure operates under the carve-out method, so provider controls are separate.
- CUECs: we must enforce SSO and quarterly access reviews for report controls to hold.

## Subprocessors and breach SLA

- Subprocessors: two named subprocessors reviewed against our data flows; no unexpected onward transfer.
- Breach notification: 72 hours stated in the security exhibit and confirmed in the agreement.

## Residual risk

- Owner decision: security reviewer accepts residual risk with the CUEC checklist tracked internally.
