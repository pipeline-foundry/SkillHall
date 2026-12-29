# Game Accessibility Plan Rubric

## 1. Scope and Boundary Rules

- The deliverable is a design plan for game accessibility features and a validation playtest, not a legal or standards certification.
- Plan must state platform and supported input inventory, and mark console, touch, or haptics as unverified where platform support is unknown.
- Every feature decision distinguishes supplied constraints from assumptions and open questions.
- Concrete failure mode: presenting an accessibility design menu as a legal compliance sign-off, or assuming console haptics and touch parity without confirmation.

## 2. Required Domain Checks

- Input remapping: every gameplay action remappable on each supported device; conflict warnings with resolution; hold or toggle choices; one-handed or alternative preset; persistence of bindings; menus remain usable after remapping.
- Subtitles and captions: speaker labels, directional or off-screen cues, adjustable size and background or contrast, non-speech audio captions, and a review note for unknown audio.
- Feedback redundancy: never rely on color alone; pair color with shape, icon, pattern, or text label; add mono audio or independent volume channels; use haptics only where the platform supports them.
- Motion options: camera-shake control, field-of-view or head-bob control, flash intensity or reduce-flash option, blur control, sensible defaults, and saved preferences.
- Difficulty and assistance: optional options that default to standard so core challenge is preserved; concrete choices such as aim assist, hold or toggle prompts, damage reduction, slow-time, or retry.
- Testing: matrix of tasks across devices and settings, an observation rule that records failures and confusion, and separation of design observations from compliance scores.
- Boundary statement: explicit statement that the plan is not a compliance certification and makes no legal compliance claim.
- Concrete failure mode: an accessibility menu with remapping, subtitles, and motion options listed as headings but no test matrix or default behavior.

## 3. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM, unreadable or non-UTF-8 target, unresolved TBD/TODO/FIXME/PLACEHOLDER, missing remapping, subtitle, feedback, motion, assistance, testing, boundary statement, or a forbidden compliance claim | Exit 1; do not present the plan as complete |
| WARN | Haptics mentioned without a platform-support or unverified caveat; missing open questions, assumptions, or verification gaps | Advisory; close before sign-off |
| INFO | Optional notes on fixture coverage or style; does not change PASS/FAIL | None |

## 4. Failure Modes and Anti-Patterns

- Claiming compliance, certification, WCAG conformance, or epilepsy safety from a design document.
- Remapping only menu actions or omitting conflict handling, toggle/hold behavior, presets, or persistence.
- Subtitles without speaker labels, direction cues, size/background adjustment, or non-speech audio captions.
- Color-only danger indicators; haptics promised on unsupported hardware; no mono audio or volume channels.
- Motion settings with no controls, defaults, or saved preferences; assistance forced on by default or erasing challenge.
- Test plan with tasks only, or no observation notes and no separation from compliance claims.
- Leaving placeholders such as TBD, TODO, or FIXME in a deliverable plan.

## 5. Edge Cases

- Unknown input hardware: plan keyboard, mouse, and gamepad; mark console, touch, and haptics unverified with validation steps.
- Audio-only clues: add visual waveform, icon, or pattern equivalents and caption critical sound cues.
- Flashing sequences: provide reduce-flash controls and defer normative flashing thresholds to expert review.
- Mobile one-handed play: include portrait/landscape preset, tap-hold toggles, and sound-off testing.
- Lost session context: re-read the supplied brief and current plan decisions before continuing; do not invent platform capabilities.

## 6. Evidence and Fixture Contract

- Verifier `scripts/audit_game_accessibility.py` checks the blockers in this rubric on Markdown files or directories of Markdown files.
- Fixture `fixtures/accessibility-good.md` must audit PASS with exit code 0; fixture `fixtures/accessibility-bad.md` must audit FAIL with exit code 1.
- Deterministic checks cover structure and domain constraints only; subjective quality and empirical effectiveness require independent review.
