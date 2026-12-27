---
name: perceptual-encoding-auditor
description: "Audits charts and data graphics for visual encodings that distort magnitude, mislead comparison, or misuse color scales even when underlying numbers are correct Use when you have a chart specification, screenshot description, or figure design and want to verify that visual channels (length, area, angle, position, color) faithfully represent the data values Do not use for tracing report numbers to metric and query IDs (route to data/chart-report-binding-auditor), reviewing UI brand color tokens, or executing SQL queries."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "data"
  tags: "data-visualization,perceptual-distortion,chart-integrity,colormap,encoding"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Perceptual Encoding Auditor

A chart can be numerically accurate and still lie visually. Check that length, position, area, angle, and color lightness map proportionally to the quantities a viewer is meant to compare.

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_perceptual_encoding.py`, `references/perceptual-encoding-rubric.md`, `fixtures/chart-encoding-good.md`, `fixtures/chart-encoding-bad.md`). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs
- Chart type, axis domains (min/max), tick intervals, and baseline/break markers
- Data values or series summary table paired with visual channel assignments (x, y, radius, angle, color hue/lightness)
- Figure caption, title, and stated comparison takeaway
- Target rendering medium and size (print, mobile 360px, desktop dashboard)

## Abstract Capability Contract
- `read_target` to inspect the supplied source artifacts, briefs, or evidence within scope.
- `list_workspace` to enumerate supplied files and reference ledgers relevant to the task.
- - `check_ref` to compute the ratio between visual size ratios and underlying value ratios.
- - `propose_diff` to specify corrected axis domains, scale types, or colormap roles without redrawing the chart.
- `run_verifier` to execute applicable available deterministic checks; record actual results or state which checks remain pending.
- `verify_state` to confirm every stated claim, tag, and numeric value traces to a supplied artifact locator before reporting.
- `emit_report` to deliver the structured deliverable matching the Output contract below.

## Execution protocol
1. Identify the primary visual channel encoding the claim: position along common scale, bar length, bubble area/radius, pie angle, or color lightness/hue.
2. Check bar and length charts for non-zero baselines: compute visual ratio vs value ratio and flag any bar chart starting above zero (unless explicitly marked as a dot/lollipop position plot with clear axis break) as TRUNCATED_BASELINE.
3. Check bubble and symbol encodings for radius-as-area confusion: area must scale linearly with value (radius proportional to square root of value); flag radius-proportional-to-value scaling as AREA_OVEREXAGGERATION and compute inflation factor.
4. Audit aspect ratio and axis stretch: flag line slopes or bar heights that exaggerate small relative change (for example y-axis span of 2 units magnifying a 1.5% change into a cliff) as ASPECT_EXAGGERATION with exact percentage change stated.
5. Audit color mapping: sequential quantities require monotonic lightness progression (not rainbow/red-green rainbow maps); diverging quantities require a meaningful midpoint (0 or stated break-even) with symmetric neutral midpoint; categorical series must not imply order via lightness.
6. Check dual y-axes: compute the ratio of axis ranges and zero positions; flag dual-axis overlays with independently stretched scales that manufacture correlation as DUAL_AXIS_DISTORTION and recommend indexed normalization or side-by-side panels.
7. Deliver corrected encoding specs (baseline, scale type, channel mapping, colormap role, aspect guidance) paired with the honest takeaway sentence the data supports.

## Worked Example

Chart spec: `chart_type: bar`, `y_axis_min: 0`, `y_axis_max: 120`, `x_label: Channel`, `y_label: Revenue`, `units: USD millions`, `palette: blue-orange`, `dual_axis: false`, `area_proportional_to_value: true`. The zero baseline and explicit labels/units make the encoded length ratio equal the data ratio, so the audit records PASS.

Fixture check: `python scripts/audit_perceptual_encoding.py fixtures/chart-encoding-good.md --format text --dry-run` emits `RESULT: PASS` (exit 0). `python scripts/audit_perceptual_encoding.py fixtures/chart-encoding-bad.md --format json` emits `RESULT: FAIL` (exit 1) with `truncated-zero-baseline`, `missing-axis-label`, `missing-units`, `rainbow-palette`, `missing-diverging-midpoint`, `dual-axis-distortion`, `area-overexaggeration`, and `unresolved-placeholder` blockers.

## Verification Before Finishing

- Run `python scripts/audit_perceptual_encoding.py <chart-spec.md> --format text --dry-run` on the spec and confirm exit code 0 (zero baseline for bar/length charts, explicit axis domain, labels, and units, colorblind-safe palette, no unnormalized dual axis, area-proportional symbol sizing, no placeholders).
- Re-run with `--format json` for machine-readable distortion findings with computed magnitudes.
- Confirm every path cited here exists on disk: `scripts/audit_perceptual_encoding.py`, `references/perceptual-encoding-rubric.md`, `fixtures/chart-encoding-good.md`, `fixtures/chart-encoding-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## STOP and escalation
- STOP before changing or recomputing source data values; audit visual representation only and leave data validation to query/metric owners.
- STOP if chart specs lack axis domains or channel mapping definitions; mark distortion checks [UNRESOLVED] rather than guessing from screenshot appearance alone.
- Do not label every non-zero axis deceptive when encoding is point position (scatter/dot plots) and axis labels clearly disclose the domain.
- ESCALATE to data owner when distorted encodings support a public financial or safety claim that would mislead stakeholders.
- When halting on an unresolved blocker, emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

## Output contract
- Encoding audit table (channel, visual ratio vs data ratio, verdict tag, and evidence)
- Specific distortion findings (TRUNCATED_BASELINE, AREA_OVEREXAGGERATION, ASPECT_EXAGGERATION, DUAL_AXIS_DISTORTION, COLOR_MAP_MISMATCH) with computed magnitudes
- Corrected visual encoding spec (baseline, domain, scale, channel, colormap)
- Honest restated takeaway supported by the visual encoding
- Explicit status tags on every material claim using the labels defined in Execution protocol (and `[UNRESOLVED]` where evidence is missing).

## Degraded-mode fallback
- If only an image description without exact axis numbers is available, compute distortion qualitatively and mark ratio figures [UNRESOLVED] pending axis labels.
- If source values are unavailable, evaluate internal visual consistency (color ramp monotonicity, legend labels, baseline marks) without claiming numerical ratios.
- For small multiples, apply checks per panel and flag shared vs independent y-scales explicitly when panel domains differ.
- After context compaction or session resume, re-anchor via `read_target` on the active inputs and saved deliverable, then confirm state with `verify_state` before changing findings.
