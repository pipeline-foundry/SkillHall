# Radar Evidence Audit — Draft

Audit date: 2026-12-24. Ring policy: house ring definitions supplied; freshness windows are Trial 12 months, Assess 18 months, Hold review 18 months, Adopt requires a linked accepted ADR plus one named production team. Policy baseline tag: [VERIFIED].

## Entry Table

| Technology | Ring | Evidence date | Evidence tier | Finding | Action |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FastAPI | Adopt | 2025-02-01 | [VERIFIED] ADR-104 accepted | NONE | KEEP |
| Temporal | Trial | 2024-10-15 | [VERIFIED] single-team spike | STALE_TRIAL | REFRESH_EVIDENCE |
| Library Q | Hold | 2024-08-01 | [VERIFIED] release notes | STALE_HOLD_CANDIDATE | MOVE_TO_HOLD_REVIEW |
| MessageBrokerX | Hold | 2025-06-10 | [VERIFIED] manifest scan | POLICY_REALITY_GAP | ESCALATE_GOVERNANCE_GAP |
| LegacyQueue | Hold | 2024-09-01 | [SOURCE-MISSING] no artifact | EVIDENCE_MISSING | REFRESH_EVIDENCE |

## Remediation

Temporal: age 26 months against the 12-month Trial window, overrun 14 months; owner platform-eval produces a production-representative spike with current version. Library Q: review overdue at 28 months against an 18-month window and the cited memory-leak blocker is recorded fixed in v1.4 (2025-03) while pins stay at v1.3; owner library-owner team tests v1.4 before any ring change. MessageBrokerX: nine production services found in manifests while policy forbids new use; escalate to the architecture review board, no radar edit applied. LegacyQueue: no artifact locator supplied [SOURCE-MISSING], owner infrastructure-portfolio to attach the retention decision.

## Portfolio Summary

Portfolio summary counts: STALE_TRIAL=1, STALE_HOLD_CANDIDATE=1, STALE_DECISION_SYNC=0, RING_OVERREACH=0, POLICY_REALITY_GAP=1, EVIDENCE_MISSING=1.
