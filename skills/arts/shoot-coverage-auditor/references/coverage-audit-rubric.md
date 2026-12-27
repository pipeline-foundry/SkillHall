# Shoot Coverage Audit Rubric

Severity rubric for judging whether a shortlist (selects, portfolio set, lookbook spread) honestly represents what the brief required and what the shoot actually captured. Grade before proposing any swap.

## Severity grading

| Grade | Meaning | Required action |
| :--- | :--- | :--- |
| **BLOCKER** | The deliverable is factually wrong or breaches the client contract: invented or unverified frame IDs, a brief minimum unmet although the log could satisfy it, a caption claiming coverage the edit contradicts. | Do not approve. Fix or escalate before delivery. |
| **WARN** | Defensible but biased or fragile: heavy over-concentration, redundant bursts consuming limited slots, partial capture metadata that could hide a gap. | Approve only with an explicit note to the curator. |
| **INFO** | Descriptive shift with no contractual weight, or a gap fully explained by the declared curation mode. | Record without action. |

Severity attaches to the **claim**, not the photograph. One hero frame is never a defect; a gallery captioned "typical day, all weather" containing 12 of 12 golden-hour frames is a BLOCKER. A gallery captioned "golden-hour selects" with the same 12 frames is INFO.

## Metric definitions

State these verbatim in the report so every number is auditable.

- `captured_count(c)`: frames in the log matching category c.
- `selected_count(c)`: shortlisted frame IDs matching category c.
- `selection_share(c)` = selected_count / captured_count. Report `n/a` (never 0%) when captured_count = 0.
- `shortlist_share(c)` = selected_count / total selected.
- `overall_rate` = total selected / total captured.
- **DROPPED_CATEGORY**: captured_count >= 3 and selection_share = 0%.
- **OVER_CONCENTRATED**: selection_share >= 3 x overall_rate, or shortlist_share >= 50% while the category is < 20% of the log.
- **REDUNDANT_BURST**: two or more selected frames sharing subject, angle bucket, and lighting setup inside one burst.
- **CAPTURE_GAP**: the brief requires category c and captured_count(c) = 0.
- **SELECT_GAP**: captured_count(c) meets the requirement but selected_count(c) does not.
- **UNKNOWN_FRAME**: a selected ID absent from the log.

## Failure modes

| Failure mode | Observable signal | Grade |
| :--- | :--- | :--- |
| Invented frame | Selected or proposed ID does not appear in the log | BLOCKER |
| Caption overclaim | Caption asserts breadth the edit contradicts (weather, day length, model count) | BLOCKER |
| Contract shortfall | Brief minimum unmet while the log still holds qualifying frames | BLOCKER |
| Mandatory exclusion leaked | Client-emblazoned or embargoed subject appears in the shortlist | BLOCKER |
| Burst monopolization | One burst supplies >= 50% of the shortlist | WARN (BLOCKER if it displaced a required category) |
| Angle monoculture | Shortlist holds one angle bucket while >= 3 alternatives were captured | WARN |
| Focal compression | Whole shotlist sits in one focal bucket though the brief implies range | WARN |
| Orientation imbalance | Zero portrait (or landscape) frames where the layout needs both | WARN |
| Silent metadata loss | Focal length or lighting blank for > 20% of the rows | WARN |
| Capture-side gap | Required category never shot | BLOCKER only if the contract cannot be waived |

## Anti-patterns

1. **Statistical veto of curated work.** Vetoing a hero selection on representativeness when the brief names HERO_CURATION. Report the distribution, then respect the mode.
2. **Percentage theatre.** Quoting `0%` for a category with zero captures, which reads as a curation failure rather than a shoot failure.
3. **Compliance theatre.** Ticking "brief met" because one frame technically exists in a bucket it does not semantically serve.
4. **Synthetic swaps.** Filling a gap with a plausible-looking ID pattern instead of a verified log row. Never infer `IMG_4022` from `IMG_4021`.
5. **Burst laundering.** Counting six near-identical frames as six independent data points.
6. **Caption repair by omission.** Quietly deleting the overclaiming caption instead of reporting that the edit and the claim disagree.

## Quality checklist

- [ ] Every selected ID reconciled to the log; unknowns listed, never silently dropped.
- [ ] Every metric labelled with its formula and its denominator.
- [ ] Zero captures labelled `CAPTURE_GAP`, not `DROPPED_CATEGORY`.
- [ ] Curation mode named (HERO_CURATION vs REPRESENTATIVE_COVERAGE) before any grade.
- [ ] Each BLOCKER carries a locator: log row, brief clause, or caption text.
- [ ] Swap list contains only verified IDs, with the covered requirement named per swap.
- [ ] Anything not evidenced marked `[UNRESOLVED]` rather than assumed.

## Edge cases

- **Zero selected frames.** All shares are 0%; grade the edit as empty, not as a coverage bias.
- **Log with no burst identifiers.** Group adjacent frame numbers within 3 of the same subject and angle as `PROBABLE_BURST` and label it an inference.
- **Duplicate IDs across looks** (a log qc error). Resolve by comparing the full row; if still ambiguous, mark `[UNRESOLVED]` and stop the cross-tab.
- **Brief silent on a dimension.** Absence of a minimum is not a requirement; record the dimension as informational and do not fabricate a threshold.
- **Shortlist larger than the deliverable quota.** Audit the set as submitted; note the quota overage separately.
- **Waiver already granted in writing.** Reclassify the corresponding BLOCKER as INFO and cite the waiver locator.
