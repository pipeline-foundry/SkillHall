# Palette Separation Rubric

Per-finding grades for judging whether a multi-swatch palette survives colour degradation
(CVD, grayscale print, small marks, poor displays). Never grade a whole palette at once.

## Grades

| Grade | Meaning | Consequence |
| :--- | :--- | :--- |
| **BLOCKER** | Two series are indistinguishable for a stated viewer or medium, and no other channel rescues them. | Do not ship. Fix or add redundant encoding. |
| **WARN** | Separation is fragile at small sizes or dependent on a single channel. | Ship only with the declared backup channel, or fix. |
| **INFO** | Cosmetic or robustness note with no legibility consequence at declared scale. | Optional. |

## 1. Mode Discipline
- **BLOCKER:** ordered ramp used for unordered categories (implies false rank); diverging ramp treated as two categorical sets; sequential steps separated by hue alone.
- **WARN:** ramp direction undeclared (low→high must map light→dark or dark→light consistently).
- **INFO:** series semantics ambiguous in the brief.

## 2. Relative Luminance and Pairwise Delta
Linearize per channel (`c/12.92` if `c <= 0.04045`, else `((c+0.055)/1.055)**2.4`), then
`Y = 0.2126R + 0.7152G + 0.0722B`. Report `Y` and `|ΔY|` per pair. Never label these CIE L*,
ΔE, or library-measured distances.
- **BLOCKER:** two categorical swatches with near-identical luminance and overlapping hue region (they collapse to one gray).
- **WARN:** adjacent sequential steps at effectively equal luminance (plateau); gap that only holds above a certain stroke width.
- **INFO:** one series visually dominates without semantic reason.

## 3. Colour-Vision Deficiency Axes
Simulate or reason per axis; label un-simulated calls `[HEURISTIC-CVD]`, and name the tool/matrix when one is used.
- **Red–green (deutero/protan):** red vs green, red vs brown, orange vs olive, green vs gray at similar luminance.
- **Blue–yellow (tritan):** blue vs teal, purple vs pink/gray, green vs blue at similar luminance.
- **BLOCKER:** the pair holds only on the confused axis with no luminance gap and no backup channel.
- **WARN:** pair rests on a thin luminance margin alone.

## 4. Grayscale and Print Collapse
- **BLOCKER:** categorical pair collapses in grayscale and the medium includes mono print or any grayscale channel.
- **WARN:** grayscale survivability unstated for report/academic figures that usually print mono.

## 5. Redundant Encoding
Any pair that cannot be made both colour- and grayscale-separable carries a non-colour channel: dash pattern, marker shape, hatch/texture, direct label, or positional offset.
- **BLOCKER:** any series lacks a fallback channel while the palette holds a BLOCKER pair.
- **WARN:** fallback channels duplicated across series (two dashed lines).
- **INFO:** legend entry treated as the only backup for many series.

## 6. Brand-Locked Swatches
- **BLOCKER:** a locked hex was altered or dropped from the table.
- **BLOCKER:** unlocked neighbours presented as replacements for the locked brand colour.
- Adjust unlocked swatches only, keep locked hexes verbatim, and say so explicitly.

## 7. Surface Context
- **BLOCKER:** separation judged with no declared surface where the surface changes the verdict.
- **WARN:** surface assumed — record the assumption.
- **INFO:** dark-mode surface supplied after a light-surface audit.

## 8. Series Count Ceiling
- **WARN:** more than 8 colour-coded series on one surface with no faceting, grouping, or direct labels.
- **BLOCKER:** more separable colours demanded than the medium can carry, while every structural alternative is refused.

## Anti-Patterns (auto-fail signals)
- Declaring a palette "colourblind safe" from side-by-side eyeballing on one monitor.
- Presenting heuristic luminance arithmetic as WCAG contrast certification.
- Fixing a collision by shifting hue only and leaving luminance unchanged.
- Certifying text-on-background ratios — that is a different audit.
- A single legend as the only redundancy for 8+ series.

## Quality Checklist
1. Usage mode declared; every judgement consistent with it.
2. Every hex carries computed `Y`; every claim traces to a supplied artifact.
3. Every risk tag names an axis and a method label.
4. Locked swatches appear verbatim and unmodified.
5. Each series has a unique declared non-colour channel.
6. Surface assumption stated or flagged unresolved.
7. Series count vs. medium capacity addressed.
8. No WCAG text-contrast claim made or implied.

## Edge Cases
- **Two series:** a luminance-first split beats any hue choice; say so plainly.
- **Locked anchors already collide:** state the defect is unfixable without unlock approval and escalate.
- **Diverging ramps:** midpoint near-neutral and lightest; hue direction must flip, not just shift saturation.
- **Dark brand red/green pairs:** both dark; mandate dash plus marker, not colour.
- **Screenshot-only evidence:** sampled hexes are approximate; label them sampled, not authoritative.
