# Usability Evidence Triangulation: checkout address step

## Scope & Context Normalization

- E1 Moderated usability test, 2026-09-01 to 2026-09-05: population 8 desktop broadband panel recruits aged 25-34, device desktop 1440px, version NEW checkout prototype v2, window September 2026, n=8; address entry task success 8/8 (100%).
- E2 Production funnel analytics, 2026-08-01 to 2026-08-31: population all checkout visitors, 65% mobile web of 200,000 checkout starts (130,000 mobile starts), version OLD checkout v1 live in production (prototype v2 launched 2026-09-20), window August 2026, n=200,000 starts; address-step completion 41% mobile vs 88% desktop.
- E3 Support tickets, August 2026: 640 tickets tagged 'checkout address problem', no per-device split supplied; rate 640 / 200,000 = 3.2 tickets per 1,000 checkout starts. Per-device split and tagging method remain [UNRESOLVED].

## Contradiction Matrix

- Row 1, E1 vs E2 (address task success): E1 reports 100% success (8/8) on prototype v2, desktop panel; E2 reports 41% mobile completion on production v1. Classification: TIME_PERIOD_MISMATCH (different versions and windows) plus POPULATION_MISMATCH and ENVIRONMENT_ARTIFACT (desktop lab panel vs mobile web traffic). Resolution: E1 does not disprove the E2 mobile drop-off; the streams measured different versions, devices, and populations.
- Row 2, E3 vs E2 (address problem severity): 640 raw tickets with no baseline or device split. Classification: VOLUME_BIAS. Resolution: normalized rate is 3.2 tickets per 1,000 checkout starts; severity by device is [UNRESOLVED].

## Ranked Hypothesis Ledger

- H1 Mobile-specific input or viewport friction on OLD v1 depresses mobile completion (47 percentage-point gap vs desktop on 130,000 mobile starts). FOR: the same-window device gap in E2. AGAINST: E1 desktop success on v2 does not test mobile v1. Falsifier: mobile session replays and field-error logs for v1 show no abnormal field errors or time-to-complete spike on mobile.
- H2 Funnel definition mismatch: mobile autofill completers are logged as address-step non-completers. FOR: known mobile autofill event differences vs desktop typing. AGAINST: the 47-point gap is large. Falsifier: address-step non-completers almost never place an order within 24 hours, and the ordered funnel still shows the mobile gap after deduplication.

## Next Diagnostic Actions

1. Pull the August funnel split by device and reconcile address-step non-completers against downstream order completion within 24 hours (tests H2).
2. Review 30 mobile session replays of address-step exits by first-time mobile users on v1 (tests H1).
3. Normalize July vs August support rates per 1,000 mobile address-step starts (fixes VOLUME_BIAS).

Open quantitative splits beyond the supplied totals remain [UNRESOLVED].