# CommonGround Customer Portal - Accessibility Claim Audit

## Claim Matrix

| Claim | Source | Verdict |
| :--- | :--- | :--- |
| "Our web portal conforms to WCAG 2.1 Level AA as of 2026-05-01, for the 40 core-journey templates evaluated." | public statement, /accessibility, captured 2026-12-20 | SUPPORTED_IN_SCOPE |

Claim level: partial conformance. The statement names the evaluated scope, the method, the date, and the 3 open keyboard issues.

Surfaces: marketing site, authenticated web app, iOS app, Android app, PDF statements, embedded payment widget.
Tested surfaces: 40 authenticated web-app templates and 6 marketing pages, tested 2026-05-01.
Outside report scope: iOS app, Android app, PDF statements, embedded payment widget - no conformance evidence supplied, tagged OUTSIDE_REPORT_SCOPE.

## Report Evidence

Supplied report: independent accessibility audit dated 2026-05-01. The report evaluated WCAG 2.1 Level AA across 40 core-journey templates.
Method: manual keyboard-only review plus assistive technology testing with NVDA and VoiceOver on desktop, TalkBack on Android.
Open barriers: SC 2.1.1 Keyboard - Partially Supports, 3 remaining keyboard traps in the legacy report-table modal, listed as open issues in the statement.
Freshness: report date 2026-05-01, re-verification scheduled 2027-05-01, freshness window respected -> current build status UNVERIFIED beyond the tested templates.

## Corrected Statement

"We assessed 40 core-journey templates of the CommonGround web portal against WCAG 2.1 Level AA in May 2026, using keyboard-only review and screen readers (NVDA, VoiceOver, TalkBack). Three keyboard issues remain in the legacy report-table modal and are scheduled for a follow-up release. Our iOS and Android apps and PDF statements were outside this assessment. We welcome feedback at accessibility@commonground.example."
