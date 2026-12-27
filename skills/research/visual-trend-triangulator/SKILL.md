---
name: visual-trend-triangulator
description: "Verifies a claimed visual or aesthetic trend (color, style, UI look, fashion or interior motif) by triangulating real adoption evidence across independent sources and exposing circular forecast echo chains. Use when a stakeholder claims a look is dominant right now and you must test that claim against dated, counted adoption data across regions, channels, and time windows before commitments are made. Do not use for comparing commercial product features or pricing tiers, writing art direction from taste, scraping gated social platforms, or designing a new palette."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "research"
  tags: "visual-trends,trend-triangulation,echo-chains,adoption-evidence,aesthetic-research"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Visual Trend Triangulator

Trend reports cite each other in loops, so ten articles can trace back to one press release. This skill separates independent adoption signal (sell-through, shipment mix, assortment share, dated search volume) from commentary that restates a forecast, then returns a maturity verdict the reader can act on. Layer 1 static contract only: effectiveness on real teams is unmeasured.

## Inputs

- Trend claim as stated, with the named style or color and its claimed scope (global, region, category).
- Supplied articles, runway or market reports, retailer listings, platform exports, with dates where available.
- Freshness window (6, 12, 24 months) and target market or audience.
- Upstream forecast or study identifier, when known.

## Capability contract

- `read_target` - inspect supplied artifacts and the current draft deliverable.
- `list_workspace` - enumerate supplied files and any existing evidence ledger.
- `search_corpus` - locate dates, sample sizes, and upstream report titles inside the artifacts.
- `check_ref` - compare windows and geographic scopes before aligning any metric.
- `verify_state` - confirm each claim, tag, and figure traces to a supplied locator.
- `emit_report` - deliver the structure defined in the Output Contract.

## Protocol

1. Normalize the claim into testable bounds: exact visual feature (not "minimalism"), category, region, window. Write the normalized line first and reuse its wording everywhere.
2. Trace every article to its earliest cited ancestor. Group articles descending from one forecast, press release, or dataset into one Echo Cluster. Count one cluster as one independent source.
3. Assign a channel class per cluster: Adoption (sell-through, unit share, assortment, shipment mix), Observation (runway count, editorial shelf share, storefront audit), Commentary (opinion without underlying count).
4. Record n, window, and unit for every figure. Flag runway-to-retail leaps as SCOPE_LEAP. Missing numbers become [UNVERIFIED] and are excluded from the verdict, not estimated.
5. Compare metrics only on matching unit and window. Label each comparison ALIGNED, TIME_PERIOD_MISMATCH, GEO_MISMATCH, or DEFINITION_MISMATCH.
6. Assign maturity from the evidence floor: VERIFIED_ADOPTION requires two independent Adoption clusters with matching region and window and at least six months of persistence. One Adoption cluster or under six months is EMERGING_SIGNAL. No Adoption cluster is FORECAST_ECHO_ONLY.
7. Name the contradictions rather than smoothing them, and size the recommended next step to the verdict.
8. Grade the finished report against `references/visual-evidence-rubric.md` and resolve every BLOCKER before emitting.

## Failure Modes / Anti-Patterns

- Link counting instead of lineage counting: many citations, one ancestor, falsely read as consensus.
- Recency theater: a fresh article quoted as fresh evidence while its data year is stale.
- Channel confusion: runway appearances or forecast language presented as consumer adoption.
- Unit drift: SKU assortment share compared with unit sell-through share as if one series.
- Scope widening mid-report: opening on one country and concluding on "global".
- Verdict inflation with prose hedging instead of a downgraded tag.
- Invented figures: percentages, indices, or dates with no artifact behind them.
- Taste substitution: arguing the look is good rather than that it is adopted.

## Worked Example

Claim: "Butter yellow is the dominant 2026 US home-textile color." Sources: A1 blog (Jan 2026) cites forecast R1 and says buyers everywhere choose it; A2 magazine (Feb 2026) repeats "dominates 2026 homes" citing R1; A3 newsletter (Mar 2026) cites A1; R1 is a forecaster press release (Nov 2024) predicting the color, panel of 14, no sell-through. R2 is a US retail sell-through report (Q1 2026, n=420,000 units) showing 3.1 percent of units versus 1.9 percent a year earlier.

Result: A1, A2, A3 collapse into one cluster tracing to R1, which is Commentary/Prediction, so zero independent Adoption clusters exist among the articles. That single cluster of forecast-derived reporting is FORECAST_ECHO_ONLY. R2 is the only Adoption cluster: one cluster, directional growth of +1.2 percentage points, which contradicts "dominant" while supporting "rising". Final tag: FORECAST_ECHO_ONLY for the dominance claim, with R2 reported separately as a single-cluster EMERGING_SIGNAL on butter yellow share. Recommendation: capsule test in one bedding line, not a full assortment commitment.

## Output Contract

1. Normalized claim line: feature, category, region, window.
2. Echo-cluster table: cluster ID, upstream origin, channel class, n and window, locator.
3. Maturity verdict tag with the two-line justification that produced it.
4. Discrepancy list (ALIGNED, TIME_PERIOD_MISMATCH, GEO_MISMATCH, DEFINITION_MISMATCH) and SCOPE_LEAP flags.
5. Every material claim carries a status tag, with [UNVERIFIED] or [UNRESOLVED] where evidence is absent.
6. Recommended next step sized to the verdict, plus the explicit confidence boundary.

## Verification Before Finishing

- Re-read `references/visual-evidence-rubric.md` and confirm zero BLOCKER conditions remain; print any surviving WARN caveats next to the verdict.
- Confirm each cluster count matches the deduplicated ancestor list, and that no article was counted twice.
- Confirm every number in the report appears in a supplied artifact with matching n, window, and unit.
- Confirm the verdict tag is not stronger than the evidence floor in Protocol step 6.
- Confirm region and window appear in the verdict line itself, not only in a footnote.

## STOP / Escalation

- STOP when deduplication leaves one Echo Cluster: report FORECAST_ECHO_ONLY or [UNRESOLVED], never multi-source consensus.
- STOP before any global claim built on single-country data; print the region boundary instead.
- STOP rather than filling a missing figure with an estimate.
- ESCALATE large inventory or capital commitments to the decision owner with the evidence gaps named, and state that longevity is not guaranteed.
- Format: `[ESCALATE] REASON: <blocker> | EVIDENCE: <locator> | REQUIRED_DECISION: <owner and options>`.

## Degraded-Mode Fallback

- Missing dates or n on secondary articles: tag [UNRESOLVED] for freshness and keep them out of any comparison.
- Images only, no counts: class as qualitative visual observation and cap the verdict at EMERGING_SIGNAL.
- Unspecified market: report each region separately and mark the global generalization [UNRESOLVED].
- Very small context or short output budget: emit the claim line, the cluster table, the verdict tag, and the next step only; omit prose commentary before omitting the cluster table.
- After compaction or session resume: `read_target` the active inputs and the saved draft, then `verify_state` before changing any finding.
