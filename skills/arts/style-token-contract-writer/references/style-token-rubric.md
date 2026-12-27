# Style Token Contract Rubric

Severity grading and review standard for portable visual style token contracts.
Applies to judgment/editorial/arts crafts where numbers are proposed by a human and
checked mechanically, while taste remains out of scope for automation.

## Severity Grading

| Grade | Meaning | Disposition |
| :--- | :--- | :--- |
| **BLOCKER** | Contract cannot be executed or would mislead an executor: missing color space, adjective presented as a check, invented number presented as measured, vendor leak. | Must be fixed or escalated before delivery. |
| **WARN** | Contract is executable but fragile: ambiguous bound, unstated units, thin coverage definition, unlabeled tolerance. | Fix now if cheap; otherwise list in Open items. |
| **INFO** | Style, ordering, or optional enrichment: table order, extra tokens, nicer phrasing. | Never blocks delivery. |

## BLOCKER Failure Modes

1. **Unspaced color.** Any hex, ink, or luminance value without a declared color space.
2. **Adjective as check.** "Warm", "cinematic", "premium", "cozy", "moody" listed under deterministic checks.
3. **Fabricated precision.** Numbers with no brief source and no `[ASSUMED]` tag, especially hue angles, focal lengths, grain frequency, and coverage percentages.
4. **Vendor leakage.** Model flags, seed strings, parameter names, or tool-specific syntax embedded in the contract.
5. **Silent conflict resolution.** Two incompatible rules merged by averaging instead of escalated as `[UNRESOLVED]`.
6. **Unbounded quantity.** "Minimal", "small", "sparse", "heavy" applied to area, weight, or frequency with no number.
7. **Gamut blindness.** Fluorescent or out-of-gamut color promised to reproduce identically in four-color process without spot ink or proofing.
8. **No human review section.** Contract claims full verifiability with nothing left to judgment.

## WARN Failure Modes

- Units stated in prose but absent from the token cell.
- A range given with no tolerance or working band (for example a bare "68%" where measurement noise exists).
- Roles named by appearance ("blue one") instead of function ("secondary mass").
- Coverage bound given without the measurement basis (pixels, area fraction, or print ratio).
- Forbidden motif listed without the Do rule it protects.
- Token duplicated across two tables with differing values.
- Assumption list present but total count not stated.

## INFO Items

- Deterministic and human-review tables not adjacent.
- Token names not alphabetical or not grouped by role family.
- Missing optional camera or lens tokens for 2D-only work.
- Prose around the tables longer than the tables themselves.

## Anti-Patterns (reject on sight)

- "Trust the art director's eye" standing in for a numeric bound.
- Coverage expressed only as an adjective in the brief and copied verbatim.
- A palette with more than two accents and no dominance ratio.
- Forbidden list made of style opinions rather than detectable properties.
- Any claim that a mood, feeling, or originality level has been measured.
- A contract with a table but no verification split, so no executor knows what to check.

## Quality Checklist

- [ ] Medium, color space, aspect ratio stated in the header.
- [ ] Every color token has value, space, and role.
- [ ] Every area, weight, dimension, and frequency claim numeric with units.
- [ ] Neutral-to-accent dominance ratio stated when accents exist.
- [ ] Forbidden motifs are properties, not opinions.
- [ ] Deterministic checks enumerated by check type.
- [ ] Human review items enumerated separately and explicitly unmeasurable.
- [ ] Provenance tag on every number; assumption count stated.
- [ ] Conflicts surfaced with a named deciding owner.
- [ ] No vendor syntax anywhere in the deliverable.
- [ ] Status line reads `LAYER1_ONLY`; no empirical verification claimed.

## Edge Cases

- **Print spot color requested fluorescent:** escalate for physical ink drawdown or a proofed approximation with delta bounds; never promise identical reproduction.
- **Grayscale work:** luminance tokens plus ink coverage replaces hue tokens; keep the cap on mid-gray area.
- **Multi-surface brief (screen plus print):** produce one contract with per-surface value blocks rather than averaging into one palette.
- **Reference image contradicts written brief:** record both, mark `[UNRESOLVED]`, name the owner; do not let the image silently win.
- **Client supplies hex but forbids hex in deliverable:** preserve the value as a named swatch reference and keep the numeric source in Open items.
- **Animated or 3D target:** add frame-rate, rig, or render-unit tokens only if the brief supplies them; otherwise tag `[ASSUMED]`.
