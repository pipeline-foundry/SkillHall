---
name: svg-logo-designer
description: Design scalable, grid-aligned geometric inline SVG logos, favicons, monogram marks, and stroke-consistent custom icon sets engineered for optical legibility from 16px to 64px across light and dark themes with zero external asset dependencies. Use when crafting inline vector marks, tuning integer viewBox grids, balancing stroke weights for small sizes, or verifying theme polarity. Do not use for photorealistic raster illustration, CSS page layouts, or brand copywriting.
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "design"
  tags: "svg,logo,favicon,monogram,icons,vector"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# svg-logo-designer

**Honest status:** `LAYER1_ONLY`, `depth_tier: verifier-backed`, `empirical_tier: UNVERIFIED`. Static contract with a deterministic verifier (`scripts/audit_svg_logo.py`), a severity-graded domain rubric (`references/svg-logo-rubric.md`), and oracle fixtures. No promotion receipt binds this revision; no effectiveness, accuracy, or verified claim is made anywhere in the output.

Engineer crisp, self-contained geometric inline SVG logos, favicons, monogram marks, and icon sets. Snap primitives to clean integer grids, verify optical legibility from 16px to 64px, support light and dark themes cleanly, and avoid any external asset dependencies.

## Use when / Do not use for

- **Use when** designing or auditing an inline vector mark, monogram, favicon, or custom geometric icon set on an explicit integer `viewBox` grid.
- **Use when** snapping misaligned path coordinates, balancing stroke weight for 16px legibility, or adding a simplified favicon variant to a detailed emblem.
- **Use when** declaring light/dark theme polarity (`currentColor` or paired tokens) or removing external raster/font/script dependencies from an SVG mark.
- **Do not use for** photorealistic raster illustration, painting, watercolor portraits, or image compression.
- **Do not use for** CSS page layouts, responsive breakpoints, animation keyframes, or app navigation structure.
- **Do not use for** brand copywriting, tagline generation, trademark clearance, or approving alterations to a registered mark.

If a request mixes an in-scope vector task with an excluded task, answer only the vector part and state plainly which part is out of scope.

## Inputs Expected

- Mark class (product logo, favicon, monogram, or icon set), geometric concept, and minimum rendered size down to 16px.
- Theme polarity requirements (light background, dark background, monochrome, `currentColor`, paired tokens).
- Integration target (inline SVG markup, favicon file, or symbol sprite) and any existing brand mark rules.

## Abstract Capability Contract

- `list_workspace`: inventory existing SVG assets, favicons, and icon directories.
- `read_target`: inspect inline SVG markup, `viewBox` attributes, stroke rules, and color declarations.
- `search_corpus`: locate duplicated icons, external asset links, or mismatched stroke weights.
- `check_ref`: verify integer `viewBox` alignment, XML well-formedness, path cleanliness, and contrast polarity.
- `propose_diff`: draft compact vector updates or markup optimizations within scope.
- `write_artifact`: emit self-contained inline SVG files and specification sheets.
- `run_verifier`: execute `scripts/audit_svg_logo.py` and record deterministic findings or pending checks.
- `verify_state`: assert zero external dependencies, valid integer `viewBox`, and crisp scaling.
- `emit_report`: deliver the structured SVG mark report.

## Protocol

1. Confirm mark class, silhouette intent, and minimum rendered size (down to 16px for favicons and UI icons) before authoring geometry; load `references/svg-logo-rubric.md` before finalizing.
2. Establish an explicit integer square `viewBox` (such as `0 0 24 24`, `0 0 32 32`, or `0 0 64 64`) with stated safe padding and clean primitives (`rect`, `circle`, `line`, `polyline`, `path`).
3. Keep stroke weight, linecap, and linejoin uniform across an icon family; snap primary edges to grid intervals so horizontal and vertical lines stay crisp at 16px. Check effective stroke (`stroke_width * 16 / viewBox_size >= 0.75px`) and internal gap (`>= 0.5px` at 16px); keep the node budget at or under 40 primitives, or supply a simplified favicon variant.
4. Prove optical legibility at 16px, 32px, and 64px in a table: grid alignment, gap/stroke legibility, and variant note. Never ship a description of optical collapse or subpixel blur as an accepted mark.
5. Declare theme polarity: `currentColor` inheritance for UI icons and monochrome marks, or explicit paired light/dark fills with contrast and `prefers-color-scheme` compatibility. Never hardcode a single dark or light fill for a standalone mark used on both surfaces.
6. Enforce zero external asset dependencies: forbid `<image>` payloads, remote font references (`@import`, external `href`), `<script>`, and remote URLs. The SVG `xmlns` namespace declaration is not an external dependency.
7. Emit the inline SVG artifact and run the verifier below; report every BLOCKER as fail-closed and every WARN as a named provisional gap.

## Failure Modes / Anti-Patterns

- **Subpixel 16px collapse:** hairline strokes or tight internal gaps on a large `viewBox` blur or fuse when shrunk to a favicon.
- **Grid drift:** fractional coordinates, non-square or missing `viewBox`, distorted aspect ratio, or excessive anchor nodes.
- **Polarity failure:** hardcoded `#111111` with no `currentColor` or paired dark-mode rule; invisible on the opposite surface.
- **Asset impurity:** embedded raster `<image>`, remote `@import` font, external `href`, or `<script>` inside inline SVG.
- **Placeholder leakage:** `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` left in a spec presented as complete; UTF-8 BOM corruption.
- **Scope hijack:** drifting into photorealistic raster art, CSS layout, copywriting, or trademark approval.

## Worked Example

Brief: "Design a self-contained geometric inline SVG monogram on a 32x32 integer viewBox, legible from 16px to 64px across light and dark themes with zero external dependencies."

Spec excerpt: monogram mark, `viewBox="0 0 32 32"`, 4-unit safe padding, `stroke-width="3"` with round cap/join, 3 primitives, inner gap 6 units; `currentColor` for both surfaces; inline `<rect>` and `<path>` only, no remote references. At 16px the stroke renders at 1.5px and the gap at 3px, so the silhouette holds.

Fixture check: `python scripts/audit_svg_logo.py fixtures/svg-logo-good.md --format text --dry-run` emits `RESULT: PASS`, exit 0. `fixtures/svg-logo-bad.md` (200-node emblem, 0.25px hairline strokes, 0.5px gaps, `#111111` fill, external `<image>` and `@import`, TBD/TODO) emits `RESULT: FAIL` with `placeholder`, `missing-artifact`, `external-asset-dependency`, `hairline-stroke`, `gap-collapse`, `node-budget-exceeded`, `missing-theme-polarity`, and `hardcoded-single-theme-fill` blockers, exit 1.

## Output Contract

```markdown
## SVG logo report

### Mark and grid specification
- Type, integer `viewBox`, safe padding, stroke weight, cap/join, and node budget

### Optical legibility check (16px to 64px)
| Size | Grid alignment | Gap / stroke legibility | Variant note |
|---|---|---|---|

### Theme polarity and purity check
- Light/dark color rule (`currentColor` or paired tokens)
- External dependencies: `none` (or flagged blocker)

### Self-contained SVG artifact
- Inline SVG markup or target file path

### Verification evidence
- Check: raw command and exit result

### Escalations and risks
- `[ESCALATE]` or `[UNCERTAIN]` items, or `none`

### Next step
- one concrete action
```

## Verification Before Finishing

- Run `python scripts/audit_svg_logo.py <spec.md> --format text --dry-run` on the deliverable spec and confirm exit 0 (`RESULT: PASS`).
- Re-run with `--format json` for a machine-readable finding list (`blockers`, `advisories`, `findings`).
- Check the spec against `references/svg-logo-rubric.md` rules R1-R6; confirm zero BLOCKERs and name every WARN.
- Confirm every cited path exists: `scripts/audit_svg_logo.py`, `references/svg-logo-rubric.md`, `fixtures/svg-logo-good.md`, `fixtures/svg-logo-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP / Escalate / Degraded Mode

- **STOP** if the SVG embeds external URLs, remote fonts, raster `<image>` payloads, or `<script>`; withhold the artifact and specify the pure vector replacement.
- **STOP** if a favicon or 16px icon relies on hairline strokes, collapsed gaps, or an oversized node budget; supply a simplified variant instead of shipping the dense mark.
- **STOP** if theme polarity is unspecified for a standalone colored mark or hardcoded fill fails on either surface.
- **STOP** if markup lacks an explicit integer square `viewBox`, fails XML parsing, or carries unresolved placeholders or a UTF-8 BOM.
- **ESCALATE** if the request demands photorealistic shading, raster painting, or unapproved alteration of a registered trademark geometry. Escalation payload: `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <raw refs> | REQUIRED_DECISION: <text>`

**Degraded mode:** if rasterized 16px/32px/64px previews cannot be generated, audit geometry mathematically from the stroke-to-`viewBox` ratio and gap ratio, tag checks `[UNVERIFIED-LOCAL-RUN]`, and print exact manual verification commands. If structured tables fail on a compact output surface, emit tagged lines `SIZE: <px> | GRID: <status> | LEGIBILITY: <status> | NOTE: <text>`. If an existing icon lacks a clean integer `viewBox`, preserve original semantics and propose a snapped replacement without deleting source assets. If an artifact or measurement is unavailable, state that evidence is pending rather than simulating a check. After lost session context, re-read the supplied spec and current decisions before repeating any verdict.

## Fixtures

- `fixtures/trigger-suite.json` and `fixtures/eval-suite.json`: routing and oracle suites.
- `fixtures/svg-logo-good.md` and `fixtures/svg-logo-bad.md`: verifier PASS/FAIL oracles.
- `fixtures/external-asset-ref.md`, `fixtures/subpixel-16px-collapse.md`, and `fixtures/missing-theme-polarity.md`: seeded defect cases with `fixtures/expected.json`.