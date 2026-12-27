---
name: style-token-contract-writer
description: "Use when visual direction, mood notes, or approved reference descriptions must become a portable, vendor-neutral style token contract with exact numeric tokens, units, color spaces, forbidden motifs, and an explicit split between mechanically checkable rules and human aesthetic judgment, so several tools, studios, or model-agnostic generators execute one look. Do not use for writing CSS custom-property UI color ramps or design-system tokens (route to design/web-color-architect), for rendering or generating the artwork itself, for judging a finished piece without reference criteria, or for building a software module."
license: MIT
compatibility: "Any harness that reads files and emits Markdown; no network access and no image tooling required."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "arts"
  tags: "style-tokens,portable-contract,visual-parameters,vendor-neutral,design-handoff"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Style Token Contract Writer

Replace "moody cinematic warm vibes" with exact, tool-neutral parameters. Separate deterministic visual tokens from subjective aesthetic goals so every executor knows what is mechanically checkable and what requires human judgment.

**Honest status of this package:** `LAYER1_ONLY`, `depth_tier: playbook`. The correctness standard lives in `references/style-token-rubric.md`. No empirical 2x2 promotion receipt is bound to this revision, so no claim of measured effectiveness is made and `status: VERIFIED` must not be stamped.

## Use when

- Art direction must drive more than one tool, vendor, studio, or generator and the contract cannot embed one vendor's prompt syntax.
- A brief contains relative adjectives ("soft", "warm", "muted", "cinematic") that an executor cannot check.
- A palette, line, texture, or composition rule set needs numbers, units, and a color space before production starts.
- A handoff needs an auditable boundary between pixel/geometry checks and taste decisions.

## Do not use for

- CSS custom properties, semantic UI ramps, dark/light theme tokens, or accessibility contrast systems for interfaces.
- Producing, rendering, upscaling, or retouching image files, or writing prompt strings for a specific generator.
- Aesthetics verdicts on a finished artwork with no agreed reference criteria.
- Software modules, schemas for application data, or build pipelines.

## Inputs

- Visual direction notes, approved reference descriptions, or an existing moodboard spec.
- Target medium and output surface (sRGB web, CMYK print, 3D render, 2D animation).
- Known constraints: resolution, aspect ratio, color space, painterly vs line art, forbidden elements.
- Reference examples labeled by the art director with what specifically to borrow.

## Protocol

1. **Fix medium and color space first.** Numeric color and luminance tokens are meaningless without their space (sRGB hex vs CMYK ink vs Rec.709). Record it before any value.
2. **Color and value tokens.** Each role gets a name, exact hex or ink value, allowed value range (for example shadow luminance <= 20%), saturation ceiling, and neutral-to-accent area ratio (for example 80:20).
3. **Shape, line, and texture tokens.** Proportion ratios, stroke width bounds in px or pt, corner radius range, edge sharpness rule (for example 80% hard silhouette edges, 20% soft interior transitions), grain frequency in concrete units.
4. **Composition and camera tokens.** Horizon as a height fraction, focal subject screen-area percentage band (for example 15% to 25%), lens range as full-frame equivalents (for example 35mm to 50mm), key light direction in degrees.
5. **Forbidden motifs.** Pair each Do rule with the specific Avoid failure it prevents, so the negative is executable rather than moralizing.
6. **Split every rule.** Classify as *Deterministic check* (measurable value, dimension bound, exact hex membership, coverage arithmetic) or *Human aesthetic review* (taste, emotional resonance, originality). Nothing subjective may be listed as a check.
7. **Keep syntax vendor-neutral.** Named keys, plain units, explicit ranges. Never embed one vendor's parameter flags, seed strings, or magic syntax.
8. **Tag provenance.** Every number is either sourced from the brief (cite the note) or tagged `[ASSUMED]` for approval. Unresolvable items become `[UNRESOLVED]`.

## Failure Modes and Anti-Patterns

| Failure mode | Symptom | Correct move |
| :--- | :--- | :--- |
| Adjective laundering | "warm and cinematic" enters the token table as a value | Convert to numbers or move to Human review |
| Unspaced color | Hexes given with no color space, then used for CMYK print | Name the space; flag gamut risk |
| Invented precision | Fabricated hue angles, focal lengths, or coverage percentages | Tag `[ASSUMED]` and require approval |
| Fake verifiability | "Mood score >= 8" listed as a deterministic check | Demote to Human review |
| Vendor leakage | Model-specific flags, seeds, or parameter names pasted in | Rewrite as neutral key plus range |
| Single-rule contradiction | Saturation ceiling coexists with a pure saturated accent | Surface conflict, do not silently average |
| Coverage vagueness | "Minimal accent" with no area bound | State percent-of-frame bound |
| Gamut blindness | Fluorescent hex promised identical in four-color CMYK | Escalate for spot ink or proofed match |

## Worked Example

Brief: "cozy coastal gouache, sRGB web editorial, square format, paper cream #F5EFE0, sea slate #3B5B6E, terracotta #C85A32 as a small accent only, flat matte shapes, no glossy 3D gradients, no pure black outlines, warm low horizon around 68% height." Structure: warm dark neutral rather than #000000 for outline contrast; warm/cool balance named; outer line weight and inner detail weight given separately; no #000000 stroke in the allowed-ink list; edge sharpness and grain frequency in stated units; subject area band stated as a percentage; key light angle given in degrees; horizon recorded as an allowed band around the brief's 68%. Every row above carries either a deterministic check or a Human review tag, and anything the brief never supplied is marked `[ASSUMED]` rather than presented as measured. The precise severity grading for these judgments is defined in `references/style-token-rubric.md`.

## Output Contract

1. **Header** — medium, color space, aspect ratio, and status line (`LAYER1_ONLY`).
2. **Token tables** — Color/Value, Shape/Line/Texture, Composition/Camera. Columns: token name, value with units, allowed range, provenance (`brief` / `[ASSUMED]` / `[UNRESOLVED]`).
3. **Do / Avoid pairs** — one line per rule, each pairing the executable rule with the failure it prevents.
4. **Verification split** — two lists: deterministic checks with check type, and human aesthetic review items.
5. **Open items** — `[ASSUMED]` defaults awaiting art director confirmation, and `[UNRESOLVED]` conflicts with the decision owner named.
6. **Status tags on every material claim** — no untagged numbers.

## Verification Before Finishing

Walk `references/style-token-rubric.md` and confirm, at minimum:

- Every color token carries a color space and a unit; no bare hex floats free.
- No adjective is asserted as verifiable; each subjective goal sits under Human review.
- Coverage, line weight, and dimension claims all have numeric bounds.
- No vendor flag, seed string, or model-specific parameter appears anywhere in the deliverable.
- Every number is provenance-tagged; `[ASSUMED]` count is stated explicitly.
- Contradictions are escalated, not averaged away.
- Any rubric row graded BLOCKER is resolved or escalated before the contract is called finished.

## STOP and Escalation

- **STOP** before inventing numeric values for attributes the input neither stated nor implied. Tag them `[ASSUMED]` and require approval, or leave `[UNRESOLVED]`.
- **STOP** before labelling a subjective goal as deterministically verifiable.
- **STOP** before copying a vendor seed string or parameter flag into a portable contract.
- **ESCALATE** when the requested color space and the reproduction medium conflict (for example neon RGB hex outside CMYK gamut) and no gamut-mapping rule exists.
- **ESCALATE** when two stated rules cannot both hold (saturation ceiling vs mandatory pure accent, fixed accent coverage vs minimal-accent instruction).
- Emit: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback and Re-Anchoring

- **Adjectives only, no references:** emit a labeled hypothesis table of numeric tokens, every value `[ASSUMED]`, never described as measured or approved.
- **Color space unstated:** assume sRGB, state the assumption, and mark CMYK print proofing as pending human prepress review.
- **Rule conflict:** keep both rules verbatim in the contract, mark the pair `[UNRESOLVED]`, and name the deciding owner instead of picking silently.
- **No numbers at all in the brief:** still deliver structure (roles, ranges, forbidden motifs, verification split) with values `[UNRESOLVED]` rather than fabricating them.
- **After context compaction or session resume:** re-read the active inputs and the saved contract from disk, restate the medium, color space, and assumption count, then continue; never resume from remembered values.
