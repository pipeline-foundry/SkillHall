---
name: palette-separation-auditor
description: "Audits multi-swatch palettes for distinguishability between compared swatches under normal vision and common colour-vision deficiencies. Use when a chart, map, diagram, or game HUD needs 3 to 12 series colours that must stay separable under deuteranopia, protanopia, tritanopia, and grayscale, when a sequential ramp needs monotonic lightness, or when brand-locked hexes constrain the rest. Do not use for designing expressive painterly palettes from mood words, auditing WCAG text-on-background contrast for UI components, or generating CSS theme token ramps."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "palette-separation,cvd-safety,colorblind-simulation,colormap-sequence,categorical-color"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Palette Separation Auditor

A palette can look harmonious on the artist's monitor and collapse into three identical
brown-green blobs for a colour-blind viewer, or into one gray for a mono print. This skill
measures pairwise separation, checks lightness monotonicity, and forces non-colour
redundancy where colour alone cannot carry the distinction.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`.
Judgements are static reasoning over supplied hexes plus optional label or marker rules.
No simulation library, no WCAG certification, no measured empirical lift is claimed.

## Use when

- 3–12 categorical series must remain separable under deuteranopia, protanopia, tritanopia.
- Adjacent serial colours must stay distinguishable in grayscale print or mono export.
- A sequential or diverging ramp needs monotonic, plateau-free lightness.
- Brand-locked hexes constrain the palette and the rest must be fitted around them.
- Series need declared non-colour backups (dash, marker, hatch, direct label).

## Do not use for

- Expressive painterly palettes chosen from mood or atmosphere words.
- WCAG text-on-background contrast certification for UI components (separate audit).
- Generating CSS/Tailwind theme token ramps or design-system colour scales.
- Judging illustration value hierarchy, mood, or composition.

## Inputs

- Each swatch with exact hex and semantic role (series A/B, category name, ramp step index).
- Usage mode: categorical (unordered), sequential (ordered magnitude), or diverging.
- Required series count and the background surface hex (light or dark).
- Brand-mandated anchor colours that cannot be changed.
- The output medium (screen, mono print, projection), because grayscale collapse only
  blocks when the medium actually loses colour.

If surface or medium is missing, proceed on a stated assumption and flag it unresolved.

## Protocol

1. **Classify the mode before judging colour.** Unordered categories must not be given an
   ordered ramp; sequential must run monotonic light→dark (or dark→light) with a declared
   direction; diverging needs three zones with a near-neutral midpoint and a hue flip.
2. **Compute relative luminance per hex.** Linearize each sRGB channel
   (`c/12.92` for `c <= 0.04045`, else `((c+0.055)/1.055)**2.4`), then
   `Y = 0.2126R + 0.7152G + 0.0722B`. Tabulate `Y` and the pairwise `|ΔY|`.
   These are luminance values only — never report them as CIE L*, ΔE, or ΔE2000.
3. **Sweep the CVD axes.** Red–green covers red/green, red/brown, orange/olive.
   Blue–yellow covers blue/teal, purple/pink, green/blue. Flag pairs that survive only on
   the confused axis. Without a simulation tool every such call is `[HEURISTIC-CVD]`;
   when a tool or matrix is used, name it and its parameters.
4. **Check grayscale collapse.** Compute luminance for each pair and mark pairs that fall
   within a small luminance band *and* share a hue region. Such pairs lose colour-only
   coding in mono output and need redundancy.
5. **Require one unique non-colour channel per series** — dash pattern, marker shape,
   hatch/texture, direct end-of-line label, or positional offset. Duplicated channels
   (two dashed lines) do not count as backup.
6. **Validate sequential ramps.** Steps must be strictly ordered in luminance with no
   flat plateau between neighbours and no reversal. Report the computed step deltas.
7. **Respect locked swatches.** Locked hexes are immutable: keep them verbatim, adjust only
   unlocked neighbours, and state explicitly that the locked value was untouched.
8. **Address the series ceiling.** If the count exceeds what the medium can separate,
   propose faceting, small multiples, or grouping into "Other" as the primary fix instead
   of adding more near-identical hues.
9. **Apply the rubric.** Grade each finding BLOCKER, WARN, or INFO using
   `references/palette-separation-rubric.md`, and cite the rubric section per finding.

## Failure Modes and Anti-Patterns

- **Eyeball certification:** declaring "colourblind safe" from side-by-side swatches on one
  monitor. Never accepted as evidence.
- **Hue-only fixes:** nudging hue while luminance is unchanged — the pair still collapses in
  grayscale and often under CVD too.
- **Ramp misuse:** giving unordered categories a sequential ramp, which invents rank.
- **Silent locked-hex edits:** rewriting a brand anchor and presenting it as compliant.
- **Contrast overreach:** quoting WCAG text contrast ratios from palette swatch analysis.
- **Legend-only redundancy:** treating a legend as the backup channel for 8+ series.
- **Tool inflation:** describing heuristic luminance arithmetic as simulated CVD output.
- **Plateau blindness:** sequential steps that all look "fine" while two neighbours share
  near-identical luminance.

## Worked Example

Input: 4 categorical line series, light surface (#FFFFFF), brand blue #0072B2 locked.

| Series | Hex | Y (approx) | Channel | Finding |
| :--- | :--- | :--- | :--- | :--- |
| A | #0072B2 locked | ~0.166 | solid + circle | INFO — locked anchor, kept verbatim |
| B | #D55E00 | ~0.244 | dashed + square | WARN — red–green risk vs C at similar Y |
| C | #009E73 | ~0.283 | dotted + triangle | WARN — contrasts only weakly with B |
| D | #CC79A7 | ~0.336 | dash-dot + diamond | INFO — lighter, survives grayscale |

Findings: B/C pair is `CVD_COLLISION_RISK [HEURISTIC-CVD]` (WARN, not BLOCKER, because
dash and marker backup already exist). Suggested unlocked revisions: B → #E69F00 (lighter
amber), D → #7A5195 (darker purple) to widen the luminance ladder around the locked blue.
Locked #0072B2 unchanged. Grayscale survives because luminance deltas are non-trivial and
each series keeps a unique dash/marker pair.

## Output Contract

1. **Scope header** — mode, series count, surface hex (or stated assumption), medium.
2. **Luminance table** — hex, role, computed `Y`, locked/unlocked flag.
3. **Pairwise risk table** — pair, shared confusion axis, `|ΔY|`, grade, tag
   (`CVD_COLLISION_RISK`, `LOW_SEPARATION`, `GRAYSCALE_COLLAPSE`).
4. **Revised palette** — unlocked hex changes only, with locked values restated verbatim.
5. **Redundancy table** — one unique non-colour channel per series.
6. **Method and limits line** — calculation method used, which calls are `[HEURISTIC-CVD]`,
   and what was not verified.
7. **Unresolved list** — `[UNRESOLVED]` items such as missing surface or unrun simulation.

## Verification Before Finishing

Re-read `references/palette-separation-rubric.md` and confirm, item by item:

- Every finding carries a grade (BLOCKER/WARN/INFO) and the rubric section it came from.
- No claim exceeds the method: luminance arithmetic is labelled as such, CVD calls are
  labelled `[HEURISTIC-CVD]` unless a named tool produced them.
- Every locked hex appears unchanged; no lock was silently dropped.
- No WCAG text-contrast claim appears anywhere in the deliverable.
- Every series has a unique declared non-colour channel.
- The surface assumption and medium limits are stated, not implied.

## STOP and Escalation Rules

- **STOP** before changing any brand-locked hex. Emit alternates for unlocked neighbours and
  state that the lock requires owner approval to move.
- **STOP** if asked to certify WCAG text contrast or full accessibility compliance for UI
  text; that is a different audit and must not be implied by this one.
- **STOP** if asked to declare a palette safe without supplying hex values or a medium.
- **ESCALATE** when the requested series count exceeds what one surface can separate and
  every structural alternative (faceting, grouping, small multiples) is refused.
- Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`
  when a defect cannot be resolved inside the given constraints.

## Degraded-Mode Fallback

- **No simulation capability:** compute luminance numerically and reason about the two
  confusion axes heuristically, tagging every such call `[HEURISTIC-CVD]`. Say plainly
  that no matrix simulation was run.
- **No surface hex:** assume neutral #FFFFFF, record the assumption in the scope header,
  and list dark-surface validation as `[UNRESOLVED]`.
- **Hexes sampled from screenshots:** mark them as sampled approximations, not
  authoritative single sources of truth.
- **More than 10 categories:** recommend faceting or "Other" grouping as the primary fix
  rather than adding tiny hue shifts.
- **Post-compaction resume:** re-read the inputs and the last deliverable, re-derive the
  luminance table from the supplied hexes, and only then continue. Never carry numeric
  claims from memory of a compacted session.
