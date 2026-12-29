---
name: game-accessibility-planner
description: "Plan original game accessibility features across input remapping, subtitles, visual and audio feedback, motion options, difficulty assistance, and accessibility testing from supplied platform and control constraints. Use when designing input, feedback, or difficulty accessibility features and an associated playtest plan. Do not use for certifying compliance, legal review, auditing web WCAG, implementing settings UI code, or tuning boss balance."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "design"
  tags: "game-accessibility,input-remapping,subtitles,motion-settings,assist-modes,testing"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Game Accessibility Planner

Honest status: Layer-1 static contract with verifier-backed depth (`scripts/audit_game_accessibility.py` deterministic verifier, `references/game-accessibility-rubric.md` domain rubric, `fixtures/` oracle suites). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Produce a scoped, testable game accessibility plan without claiming formal compliance. Use when designing input, feedback, difficulty, motion, subtitle, or playtest plans. Do not use for certifying compliance, legal review, auditing web WCAG, implementing menu code, or balancing gameplay numbers.

## Inputs Expected

- Platform and supported input devices (keyboard/mouse, gamepad, touch, console, haptics).
- Control list, critical gameplay actions, and critical feedback channels (audio, visual, haptic).
- Supplied audience access needs or research questions.
- Existing feature constraints and features explicitly out of scope.
- Any known gaps, unknown audio, or unsupported hardware to mark unverified.

## Abstract Capability Contract

- `read_target` to inspect the supplied brief, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/audit_game_accessibility.py` and record deterministic findings or pending checks.
- `verify_state` to preserve provenance, distinguish observations from assumptions, and confirm the requested output against constraints.
- `emit_report` to deliver decisions, findings, open questions, and proposed work with evidence and next action.

## Execution Protocol

1. Inventory supplied platforms, input devices, critical actions, critical feedback channels, and out-of-scope items; mark unsupplied platforms, touch, and haptics as unverified.
2. Define input remapping: every gameplay action remappable per supported device, conflict warnings with resolution behavior, hold or toggle choices, one-handed or alternative presets, persistent bindings, and menu usability after remapping.
3. Plan subtitles and captions: speaker labels, directional or off-screen cues, adjustable size and background or contrast, captions for non-speech audio such as grunts, and a caption-review note for unknown audio.
4. Design redundant visual, audio, and haptic feedback: never rely on color alone; pair color with shape, icon, pattern, or text label; add mono audio or independent volume channels; use haptics only where the platform supports them and mark unsupported haptics unverified.
5. Specify motion options: camera-shake control, field-of-view or head-bob control, flash intensity or reduce-flash option, blur control, sensible defaults, and saved preferences.
6. Define difficulty and assistance options that are optional and default to standard so core challenge is preserved by default, including aim assist, hold or toggle prompts, damage reduction, slow-time, or retry options.
7. Build an accessibility testing matrix across tasks, devices or input methods, and settings; define an observation rule that records failures and confusion, and separate observations from compliance claims.
8. State the boundary plainly: this is a design plan, not a compliance certification, and makes no legal compliance claim; list open questions, assumptions, and verification gaps.

## Failure Modes and Anti-Patterns

- Claiming compliance, certification, WCAG conformance, or epilepsy safety from a design plan.
- Remapping only menu actions, or omitting conflict handling, hold or toggle choices, presets, persistence, or menu usability after remapping.
- Subtitles without speaker labels, direction cues, size/background adjustment, or non-speech audio captions.
- Color-only danger indicators; haptics promised on unsupported hardware; no mono audio or volume channels.
- Motion settings without controls, defaults, or saved preferences; assistance forced on by default or erasing core challenge.
- A test plan with tasks only, no observation notes, or compliance-style scoring.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in a deliverable plan, or supplying a file with a UTF-8 BOM.

## Worked Example

Raw brief: "Plan accessibility for a PC action game with keyboard/mouse and controller: remappable actions, subtitles for grunts and direction, color-coded danger, camera shake, and a boss fight. Include testing but do not claim compliance."

Plan excerpt: Platform and input inventory lists PC keyboard/mouse and gamepad; console and touch remain unverified. Input remapping makes every gameplay action remappable with conflict warnings and resolution, hold or toggle choices, a one-handed preset, and persistent bindings. Subtitles include speaker labels, directional arrows, adjustable size and an opaque background, non-speech captions, and a caption review note for unknown audio. Feedback pairs color with shape or icon and adds mono audio. Motion adds camera-shake, field-of-view, head-bob, flash, and blur controls with saved preferences. Assistance is optional and defaults to standard, with aim assist, damage reduction, and retry. Testing covers tasks across devices and settings and records observations. Boundary: not a compliance certification; open questions and assumptions remain unverified.

Fixture check: given `fixtures/accessibility-good.md` the audit emits `RESULT: PASS`, exit code 0. Given `fixtures/accessibility-bad.md` (draft with remap gap, TBD subtitle, and a prohibited compliance claim) it emits `RESULT: FAIL` with blockers including `placeholder`, `forbidden-compliance-claim`, `missing-all-action-coverage`, `missing-remap-conflict-handling`, `missing-testing-plan`, and `missing-compliance-boundary`, exit code 1.

## Output Contract

- Feature matrix with setting, default, affected players, and verification step.
- Input remapping coverage with conflict handling, presets, persistence, and menu behavior.
- Subtitle, feedback, motion, and assistance decisions with defaults and platform assumptions.
- Accessibility test plan with tasks, devices/input methods, settings, and observation notes.
- Boundary statement that the plan is not a compliance certification, plus open questions and unsupported platform assumptions.

## Verification Before Finishing

- Run `python scripts/audit_game_accessibility.py <plan.md> --format text --dry-run` on the draft plan and confirm exit code 0 (no blockers: platform/input inventory, all-action remapping with conflict handling and presets, subtitle labels and cues, redundant feedback, motion controls, optional assistance, test matrix, compliance boundary, no placeholders, no UTF-8 BOM).
- Re-run with `--format json` for a machine-readable blocker and advisory list.
- Confirm every path cited here exists on disk: `scripts/audit_game_accessibility.py`, `references/game-accessibility-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/accessibility-good.md`, `fixtures/accessibility-bad.md`.

## Stop / Escalate / Degraded-Mode Fallback

STOP and defer to qualified standards, legal, or expert review when asked for compliance certification, normative thresholds, flashing safety sign-off, or legal review; decline to label the plan certified or compliant, and offer the design plan plus verification gaps instead.

Escalate when a required platform capability (console haptics, touch, input devices) is unknown and materially changes the plan, or when the supplied constraints conflict with a requested feature; record the gap with an owner rather than inventing support.

**Degraded-mode fallback:** if platform capabilities or available features are incomplete, deliver a provisional plan for generic keyboard, mouse, and gamepad and mark console, touch, and haptics unverified; if feature scope is unclear, cover remapping, subtitles, reduced motion, and one assist option plus validation steps. If an artifact, test, or measurement is unavailable, state that evidence is pending; do not claim a live or empirical result. After lost session context, re-read the supplied source and current decisions before continuing.

## Gotchas

- An unsigned design plan is not a compliance artifact, however complete the feature table looks; the boundary statement belongs in the plan itself.
- A colorblind mode that only changes color still fails redundancy; require shape, icon, pattern, or text alongside color.
