# Palette Design Rubric (L1 Playbook)

Severity-graded review criteria for expressive art palette deliverables. Read the brief, then apply R1-R7 in order. One open BLOCKER invalidates the palette for the stated use; it stays provisional until resolved.

## Contents

- Severity scale
- R1 Brief and scope integrity
- R2 Value hierarchy in grayscale
- R3 Focal role integrity
- R4 Warm/cool tension
- R5 Saturation ladder
- R6 Medium and reproduction constraints
- R7 Viewing-condition proofing
- Failure modes
- Anti-patterns
- Quality checklist
- Edge cases
- Verdict rule

## Severity scale

| Severity | Meaning | Response |
| :--- | :--- | :--- |
| BLOCKER | Deliverable is wrong or unusable as specified: role missing, hierarchy inverted, scope hijacked, fidelity claimed without proof | Refuse to finalize; fix or escalate |
| WARN | Deliverable is usable but a stated condition is unmet or a rationale is missing | Deliver with the gap named and a fix path |
| INFO | Judgment preference, optional refinement, or documentation nicety | Mention only if it changes a decision |

## R1 Brief and scope integrity

- BLOCKER: requested work is UI tokens, WCAG contrast, brand identity, color grading or press-profile selection; art palette reasoning cannot certify those.
- BLOCKER: palette is delivered with no subject, emotional target or viewing condition named, so no role can be judged.
- WARN: the brief is silent on medium, ink count, or output size and the palette assumes one anyway.

## R2 Value hierarchy in grayscale

- BLOCKER: focal and support roles share the same lightness band, so the picture dies in grayscale.
- BLOCKER: no dark anchor exists; the palette floats with no ground or recess value.
- WARN: value steps are not graded (one abrupt jump mid-range) and midtone work will look flat.
- Check: convert the offered swatches to neutral equivalents and name lightest, midtone and darkest explicitly.

## R3 Focal role integrity

- BLOCKER: more than two areas sit at maximum contrast and saturation simultaneously; the eye has no entry point.
- BLOCKER: the stated focal subject is described in lower contrast than its surroundings.
- WARN: focal separation depends on hue alone and collapses for color-deficient viewers or in reduced reproduction.

## R4 Warm/cool tension

- BLOCKER: the palette is one temperature family with no stated tension, and the brief required contrast between figure and environment.
- WARN: warm/cool split is asserted but no swatch is actually cooler or warmer than its neighbor.
- INFO: a deliberate all-cool or all-warm scheme is legitimate if the reasoning is stated and value separation carries the image.

## R5 Saturation ladder

- BLOCKER: maximum saturation is spread across neutral, support and focal roles at once.
- WARN: saturation is not linked to role, so accents compete with the focal subject.
- WARN: ink or pigment limits are exceeded (for example four requested inks for a three-ink palette).
- INFO: a second-muted accent is acceptable when it stays below the focal saturation ceiling.

## R6 Medium and reproduction constraints

- BLOCKER: fidelity is promised without profiles, paper stock, pigment tests or a physical proof.
- BLOCKER: named pigments or inks are unavailable in the stated medium and no substitute is offered.
- WARN: registration, ink overlap or textile repeat behavior is unaddressed where the medium makes it risky.
- WARN: swatch values are given as exact hex codes for a paint or ink medium that has no such mapping.

## R7 Viewing-condition proofing

- BLOCKER: no proof plan for the stated lights (daylight, warm lamp, screen, gallery spot) even though the brief names them.
- WARN: daylight and warm-lamp variants are identical, which usually means neither was simulated.
- WARN: adjustments are claimed as observed when no proof was performed.
- INFO: proposed fallback adjustments per light source are welcome.

## Failure modes

| ID | Failure mode | Severity |
| :--- | :--- | :--- |
| F1 | Scope hijack into accessibility or product tokens | BLOCKER |
| F2 | Grayscale collapse: focal invisible in value | BLOCKER |
| F3 | Contrast and saturation sprayed across the palette | BLOCKER |
| F4 | Fidelity claim without proof or profile | BLOCKER |
| F5 | Temperature asserted, not applied | WARN |
| F6 | Medium limits ignored (ink count, registration) | WARN |
| F7 | Roles named but never tied to swatches | WARN |
| F8 | Proof steps listed with no expected adjustment | INFO |

## Anti-patterns

- A "mood board" of pleasant swatches with no roles, no values and no constraints.
- Hex code lists presented as an art palette; the medium is paint, ink or dye.
- Copying a trending palette instead of deriving roles from the subject and light.
- Declaring a palette "colorblind safe" or "accessible" without contrast measurement.
- Padding the palette with near-duplicate midtones to look rich.

## Quality checklist

- Every swatch has a role, a value position and a temperature side.
- Exactly one focal role, plus at most one secondary anchor, at peak contrast.
- Grayscale read is stated in words and matches the claims.
- Palette size fits the medium limit, and the limit is quoted.
- Each named viewing condition has a proof action and a conditional adjustment.
- Scope note separates art palette from accessibility or brand tokens.

## Edge cases

- Monochrome scheme: BLOCKER only if focal separation is absent; value alone may carry it.
- Night or low-light scenes: dark anchors dominate, so focal separation must come from local light, not global saturation.
- Reproductions that flatten warm colors: shift the focal toward value contrast and state the compensation.
- Two equally important subjects: allow a dual-focal reading only if their contrast peaks never occur in the same region.
- Supplied reference colors: keep them, but reassign roles explicitly and flag any that break the hierarchy.

## Verdict rule

- Any BLOCKER open: not final. Return the defect list and the minimum change that clears it.
- BLOCKERs cleared and WARNs named: deliver, marking provisional items.
- Verdicts must quote the checklist line they rest on, never a vague "looks balanced".
