# Performance Audit: Checkout Landing Page

## Evidence

Field evidence: RUM p75 for mobile, measured over 2026-11-01 to 2026-11-30, cohort = mobile browsers on the checkout landing page, traffic-weighted.
Lab evidence: trace artifact `trace-2026-12-02-a.json`, cold cache, throttled Fast 3G, emulated mid-tier mobile device, build `web-4f19c2`.
Classification: the field values below are observed; the savings figures on the proposed fixes are estimates.

## Metric Budgets

| Metric | Measured p75 (mobile) | Budget | Gap |
| :--- | :--- | :--- | :--- |
| LCP | 3.9 s | 2.5 s | 1.4 s over |
| INP | 420 ms | 200 ms | 220 ms over |
| CLS | 0.19 | 0.10 | 0.09 over |
| TTFB | 610 ms | 500 ms | 110 ms over |

Desktop p75 for the same cohort: LCP 1.8 s, INP 140 ms, CLS 0.06. Desktop is inside budget; mobile is not.

## Attributed Findings

1. LCP 3.9 s. The hero is a CSS background image declared in a stylesheet fetched through a render-blocking link, so the image is never discovered during the initial scan. TTFB is 610 ms of the total, resource load accounts for the remainder. Evidence: trace waterfall shows the hero request starting after the stylesheet and after the tag manager bundle.
2. CLS 0.19. Two separate sources: a promotional banner injected after hydration with no reserved box, and a font swap that narrows line widths. Evidence: layout-shift entries in the trace show shifts at banner injection and again at font swap.
3. INP 420 ms on the add-to-cart control. A 700 ms main-thread task during hydration delays input readiness, and a 350 ms task runs inside the tap handler where analytics serialisation is bundled with list logic. Evidence: long-task entries in the interaction trace.

## Prioritised Remediation

1. Move the hero to a discoverable image element with responsive sources and a priority hint. Mechanism: removes render-blocking discovery. Estimated saving 0.9 s, labelled estimate.
2. Split critical CSS from footer rules and inline the critical portion. Mechanism: the image is discovered in the first scan rather than after stylesheet evaluation.
3. Reserve the banner box in the pre-hydration layout and align font fallback metrics. Mechanism: removes both shift sources without hiding the banner.
4. Defer non-critical analytics by chunk and move its serialisation off the tap handler. Mechanism: shortens the long task behind the interaction.

## Verification Plan

Re-measure field p75 for LCP, INP, and CLS on the same mobile cohort for 14 days after rollout, and compare against the desktop cohort as a control.
Run the same lab trace profile on the new build and diff the waterfall to confirm the hero is discovered early.
Regression guardrails: confirm consent gating still blocks analytics before acceptance, that the banner remains visible and dismissible, and that sign-in and accessibility behaviour are unchanged.

## Open Items

The tag manager owner must confirm which tags can be deferred before item 4 ships.