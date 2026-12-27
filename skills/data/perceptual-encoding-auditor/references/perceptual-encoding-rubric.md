# Perceptual Encoding Rubric

## Table of Contents

- [1. Visual Channel Fidelity](#1-visual-channel-fidelity)
- [2. Axis, Baseline, and Scale Rules](#2-axis-baseline-and-scale-rules)
- [3. Color and Colorblind Safety](#3-color-and-colorblind-safety)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Visual Channel Fidelity

- Length and position must encode magnitude proportionally: bar length zero baseline, common axis across compared groups, and disclosed breaks when a domain is truncated.
- Bubble and symbol area must scale linearly with value (radius proportional to the square root of value); radius-proportional-to-value inflates the apparent ratio by the square of the value ratio.
- Pie and donut angles must start from a fixed 12-o'clock reference and sum to the stated whole without optical area distortion from 3D perspective or exploded wedges.
- Every chart must state a data-linked takeaway that the encoding actually supports; correct numbers with a misleading visual are still a defect.

## 2. Axis, Baseline, and Scale Rules

- Declare `y_axis_min`, `y_axis_max`, `x_label`, `y_label`, and explicit units for both axes; missing units or axis labels make magnitude claims unverifiable.
- A bar chart starting above zero is `TRUNCATED_BASELINE` unless it is explicitly a dot/lollipop position plot with a disclosed axis break.
- Compute visual ratio versus value ratio for truncated or stretched domains; a domain that turns a small percentage change into a cliff is `ASPECT_EXAGGERATION`.
- Dual y-axes with independently stretched ranges manufacture correlation; require indexed normalization or side-by-side panels with a stated axis-range ratio.

## 3. Color and Colorblind Safety

- Sequential quantities require monotonic lightness; rainbow, jet, turbo, HSV, and spectral maps break magnitude ordering for colorblind viewers and in grayscale.
- Diverging quantities require a meaningful neutral midpoint (zero, target, or stated break-even) with symmetric lightness on both sides.
- Categorical series must be distinguishable under deuteranopia/protanopia without relying on red-green hue alone, and must not imply ordinal ranking through lightness.
- State the colormap role (categorical, sequential, diverging) so a palette is not reused across incompatible semantic roles.

## 4. Anti-Patterns

- Changing or recomputing source data values to make a chart look honest; the audit changes encoding, not data.
- Labeling every non-zero axis deceptive when a scatter or dot plot uses point position with clearly disclosed domains.
- Calling a convenience `head(N)` or truncated slice representative of population shape.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in a chart spec presented for publication.
- Shipping BOM-prefixed UTF-8 chart specs or Markdown tables that break downstream parsers.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM; unresolved placeholder; truncated zero baseline on bar/length chart; missing axis domain, axis label, or units; rainbow/jet palette; red-green categorical pair; radius-as-area scaling; unnormalized dual axis; diverging scale without midpoint | Fail closed: `audit_perceptual_encoding.py` exits 1; do not publish the figure |
| WARN | Aspect exaggeration with disclosed break; missing honest restated takeaway; small-multiple panels with differing independent y-scales | Report with computed magnitude before release |
| INFO | Medium choices, print/mobile sizing notes, alternative panel layouts | Track as optional improvements |

## 6. Edge Cases

- Dot/lollipop position plot with non-zero domain: permitted when `encoding: position` and `axis_break: disclosed` are explicit; never excuse a bar chart with the same domain.
- Small multiples: audit each panel separately and flag shared versus independent y-scales when panel domains differ.
- Log scale: allowed only when the base, zero/undefined behavior, and reason are disclosed; bar length on a log axis is still a blocker.
- Image-only description without exact axis numbers: compute qualitative distortion and mark ratio figures `[UNRESOLVED]` pending axis labels.
- Source values unavailable: evaluate internal ramp monotonicity and legend labels without claiming numeric ratios.
