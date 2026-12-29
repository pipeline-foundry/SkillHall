# SVG Logo Deliverable Rubric

Severity-graded criteria for geometric inline SVG marks, favicons, monograms, and icon sets. Apply R1-R6 in order to the deliverable specification before shipping. One open BLOCKER invalidates the artifact; it ships only after the defect is fixed or explicitly withheld.

## Table of Contents

- [1. Severity Scale](#1-severity-scale)
- [2. Grid, viewBox, and Stroke Geometry](#2-grid-viewbox-and-stroke-geometry)
- [3. Optical Legibility from 16px to 64px](#3-optical-legibility-from-16px-to-64px)
- [4. Theme Polarity and Contrast](#4-theme-polarity-and-contrast)
- [5. Self-Contained Asset Purity](#5-self-contained-asset-purity)
- [6. Deliverable Completeness](#6-deliverable-completeness)
- [7. Failure Modes and Anti-Patterns](#7-failure-modes-and-anti-patterns)
- [8. Edge Cases](#8-edge-cases)
- [9. Verdict Rule](#9-verdict-rule)

## 1. Severity Scale

| Severity | Meaning | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Artifact is unusable or unsafe as specified: broken geometry, 16px collapse, unreadable polarity, external dependency, unresolved placeholder, or BOM corruption | Fail-closed; withhold the artifact until fixed |
| WARN | Artifact renders but a stated condition is unmet or a rationale is absent (cap/join omitted, safe padding unstated) | Ship only with the gap named and a fix path |
| INFO | Non-blocking craft preference or documentation nicety | Mention only if it changes a decision |

## 2. Grid, viewBox, and Stroke Geometry

- BLOCKER: no explicit integer square `viewBox` (for example `0 0 24 24`, `0 0 32 32`, `0 0 64 64`), or a `viewBox` with non-integer, zero, negative, or non-square dimensions.
- BLOCKER: declared stroke renders below 0.75px at 16px (`stroke_width * 16 / viewBox_size < 0.75`), producing subpixel blur; hairline strokes such as 0.25px on a 100x100 grid collapse to 0.04px.
- BLOCKER: declared internal gap renders below 0.5px at 16px, so separate strokes merge into a blob.
- BLOCKER: the inline `<svg>` snippet fails XML parsing, or its root element is not `svg`.
- WARN: no safe padding declared between geometry and the `viewBox` edge.
- WARN: icon-family deliverable omits uniform stroke weight, linecap, or linejoin.

## 3. Optical Legibility from 16px to 64px

- BLOCKER: no legibility evidence covering both 16px and 64px render targets.
- BLOCKER: deliverable ships a mark described as suffering optical collapse or subpixel blur without a simplified favicon variant or an explicit withheld/STOP status.
- BLOCKER: primitive count exceeds 40 in the rendered mark or declared node budget exceeds 40 without a simplified 16px variant.
- INFO: explicit optical-centering correction for asymmetric letterforms or diagonal silhouettes.

## 4. Theme Polarity and Contrast

- BLOCKER: standalone colored mark has no theme polarity rule (`currentColor` inheritance or paired light/dark fills declared).
- BLOCKER: hardcoded single-theme fill (for example `#111111` or `#000000`) with no `currentColor` or paired dark-mode rule; the mark disappears on the opposite surface.
- WARN: paired light/dark tokens are named without a `prefers-color-scheme` or host-context switch note.
- INFO: monochrome-only mark declared with explicit single-surface scope.

## 5. Self-Contained Asset Purity

- BLOCKER: any external reference or executable payload: `<image>` with a remote or data-raster source, `<script>`, `@import`, external `href` / `xlink:href`, `url(http...)`, or remote font URL. The `xmlns="http://www.w3.org/2000/svg"` namespace declaration is not an external dependency.
- BLOCKER: unresolved `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` anywhere in the deliverable spec.
- BLOCKER: UTF-8 BOM or hidden U+FEFF inside the file; deliverables must be UTF-8 without BOM.
- WARN: unnecessary `<filter>`, `<metadata>`, or `<foreignObject>` bloat that inflates inline markup.

## 6. Deliverable Completeness

- BLOCKER: no "Mark and grid specification" section or no self-contained `<svg>...</svg>` artifact and no explicit withheld status.
- INFO: no named next step for rendered contrast inspection on target surfaces.

## 7. Failure Modes and Anti-Patterns

- Anti-patterns: shipping a full wordmark as a favicon; fractional path coordinates everywhere with no grid snap; uniform stroke weight across an entire family but no 16px check; "accessible on both themes" asserted with a hardcoded dark fill; remote font or raster `<image>` hidden inside inline SVG; deferring polarity or gap details as `TBD`.
- Failure modes: subpixel 16px collapse, stroke/gap fusion, non-square `viewBox` distortion, invisible dark-mode mark, external asset dependency, XML-malformed markup, placeholder-laden spec.

## 8. Edge Cases

- Monochrome UI icon: `currentColor` with one declared stroke weight satisfies polarity; paired hex tokens are unnecessary.
- Detailed brand emblem: allowed at 32px and up only when a separate simplified favicon variant is specified for 16px.
- Existing third-party or registered trademark geometry: STOP and escalate before alteration; never claim trademark clearance.
- Artifact withheld on a BLOCKER: state the exact defect and the minimal vector replacement; do not present the blocked markup as shippable.
- Lost session context: re-read the supplied spec and decisions before repeating a verdict.

## 9. Verdict Rule

- Any BLOCKER open: `RESULT: FAIL` (exit 1); withhold the artifact and list every check ID with file and line.
- Blockers cleared and WARNs named: `RESULT: PASS` (exit 0) with warnings listed as provisional items.
- Every verdict cites the rubric rule ID and verifier check ID, never a vague "looks crisp".