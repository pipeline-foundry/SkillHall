# Visual Evidence Rubric

Severity determines whether a trend verdict may leave the workspace at all.

| Grade | Meaning | Required action |
| :--- | :--- | :--- |
| BLOCKER | Verdict is unsupported or self-referential | Withhold verdict, emit [ESCALATE] |
| WARN | Verdict may stand only with the caveat printed next to it | Attach caveat inline |
| INFO | Improves reader calibration | Note in the confidence boundary |

## BLOCKER conditions

1. A maturity claim rests on one Echo Cluster. Several articles citing the same forecast are one source, not agreement.
2. Commentary, runway observation, or forecast language is presented as adoption evidence (sell-through, assortment share, shipment mix).
3. A quantitative figure has no sample size, no window, or no unit. Mark [UNVERIFIED] and exclude it from the verdict rather than averaging it in.
4. Two metrics are compared across different units or windows without a mismatch tag (SKU share versus unit sell-through share is a definition mismatch, not growth).
5. Single-country data generalizes to "global" without the region boundary printed in the verdict line.
6. A percentage, index, or date appears that no supplied artifact supports.
7. A maturity verdict is inverted: FORECAST_ECHO_ONLY upgraded to VERIFIED_ADOPTION on the strength of press coverage.

## WARN conditions

1. Window shorter than six months is treated as persistence; state the short window explicitly.
2. Sample quantified as a panel, survey, or expert count rather than transactions; the verdict may hold but must not be called sell-through.
3. Echo Cluster deduplicated but a secondary article adds an original quote of unknown provenance; keep the cluster count, flag the unattributed quote.
4. Direction of change stated without magnitude ("rising") when the artifact gives only a signed delta.
5. Category boundary fuzzy (home textiles versus apparel) and sources straddle it; name the straddle.
6. Adoption evidence exists only for one channel (single retailer, single marketplace) while the claim spans all retail.

## INFO observations

1. Price tier or distribution channel narrows the adoption story usefully (mass versus premium).
2. Persistence trend is monotonic, seasonal, or a single-quarter spike; the shape matters more than the level.
3. An upstream forecaster's historical hit rate, when supplied, calibrates how much weight the forecast deserves.
4. Seasonal confounders (holiday quarters) that inflate share.

## Anti-patterns

- Counting links instead of lineages: ten citations, one ancestor, one source.
- Recency theater: labelling a source fresh because the article is new while its data year is stale.
- Rounding rhetoric: "nearly a third" from a 31 percent figure with an undisclosed n.
- Verdict inflation: choosing the strongest available tag and hedging in prose instead of downgrading the tag.
- Aesthetic confidence: premium brand usage mistaken for category-wide consumer adoption.
- Silent scope widening mid-report: starting on US bedding, ending on global home.

## Quality checklist

- [ ] One normalized claim line: feature, category, region, window.
- [ ] Every source traced to an upstream origin, clusters counted, duplicates merged.
- [ ] Every number carries n, window, and unit or is tagged [UNVERIFIED].
- [ ] Channel class assigned per cluster, not per article.
- [ ] Cross-source comparison states ALIGNED, TIME_PERIOD_MISMATCH, GEO_MISMATCH, or DEFINITION_MISMATCH.
- [ ] Maturity tag follows the evidence floor, not the loudest source.
- [ ] Recommended next step is proportional to the verdict (capsule test, not full line).
- [ ] Contradictions listed rather than smoothed.

## Edge cases

- One adoption cluster plus one commentary cluster: EMERGING_SIGNAL, never VERIFIED_ADOPTION.
- Two adoption clusters, different regions, same window: report per region, generalize only with an explicit [UNRESOLVED] on the global claim.
- Two adoption clusters, same region, non-overlapping windows: not persistence; downgrade to EMERGING_SIGNAL.
- Adoption data contradicts the forecast but only for one SKU family: verdict follows the data, forecast noted as failed for that family.
- Images supplied with no counts: qualitative visual observation, cap at EMERGING_SIGNAL, never infer share from frequency of appearance.
- Source set contains a vendor selling the look: treat as interested commentary, not adoption.
