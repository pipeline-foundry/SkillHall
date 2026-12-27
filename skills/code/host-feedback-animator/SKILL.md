---
name: host-feedback-animator
description: "Detect transient feedback UI owned by a third-party host web app after an injected extension action, animate it with theme-aware Web Animations or CSS variables without mutating host framework attributes, and clean it up safely. Use when a browser extension or content script must detect host-owned feedback surfaces such as toasts, live-region prompts, dialogs, option chips, or confirmation follow-ups, animate them across light, dim, and dark host themes without mutating framework-managed attributes, match multiple wording or locale variants, handle reused or re-rendered nodes, and respect reduced-motion and cleanup boundaries. Do not use for greenfield page animation or CSS motion systems (route to design/visual-signature-designer or arts/motion-graphics-director), host selector or idempotent injection recovery (route to code/dynamic-host-dom-adapter), manifest permission audits (route to code/browser-manifest-adapter), unauthorized host automation, or page scraping."
license: MIT
compatibility: "agentskills.io/v1 portable skill; markdown deliverable plus standard-library Python verifier"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "browser-extension,host-ui,waapi,theme-tokens,reduced-motion"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Host Feedback Animator

Treat host feedback as borrowed UI: observe additions and in-place text updates, resolve host theme tokens read-only, animate through WAAPI without touching framework attributes, and cancel everything on hide or teardown. Layer-1 static contract with verifier-backed depth: `scripts/verify_host_feedback_spec.py` is a deterministic verifier, `references/host-feedback-motion-rubric.md` is the domain rubric, and `fixtures/` holds the oracle suites. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Content-script or extension code that injects an action and needs to highlight or animate the host response.
- Observed host feedback DOM samples: toasts, live regions, dialogs, option chips, confirmation follow-ups, with their label wording and locale variants.
- Host theme mechanism: data-theme attributes, CSS custom properties, or computed colors for light, dim, and black or dark states.
- Reduced-motion expectations, teardown triggers, and host framework ownership constraints.

## Abstract Capability Contract

- `read_target` to inspect supplied source artifacts, briefs, or evidence within scope.
- `inspect_dom` to inspect host feedback containers, attributes, and computed theme tokens without mutating the page.
- `probe_variants` to enumerate label wording, locale, and node-reuse variants for the feedback surface.
- `run_verifier` to execute `scripts/verify_host_feedback_spec.py` and record deterministic blockers or pending checks.
- `verify_state` to confirm every stated claim and numeric value traces to a supplied artifact locator before reporting.
- `emit_report` to deliver the motion spec matching the Output Contract below.

## Protocol

1. Build a Host Feedback Surface Inventory before writing motion code: list every surface (toast, live region, dialog, option chip, confirmation follow-up), classify each as added node, reused node with text update, or attribute toggle, and record exact label and locale variants; mark unknown surfaces `[UNRESOLVED]`.
2. Write the cue trigger per surface: childList additions, characterData text-signature changes for reused nodes, or attribute toggles. Never rely on newly added nodes alone or on one exact label string.
3. Resolve theme tokens read-only: determine the active theme state (light, dim, black or dark), read host CSS custom properties or computed foreground and background via `getComputedStyle`, map each effect to resolved ink colors, and fall back to computed host colors when a token is absent; never inject permanent global overrides onto the host root.
4. State the timing budget as numbers with units: entrance, exit, and stagger durations plus the host timeout the run must finish before, and the easing curve per effect.
5. Animate with a non-mutating WAAPI lifecycle: call `element.animate(keyframes, options)` with per-effect entrance profiles using resolved theme colors; do not change framework-managed className, React props, or permanent inline style attributes on host nodes; mount any overlay wrapper in an isolated layer with pointer-events none and remove it on cleanup.
6. Honor reduced motion and accessibility: check `prefers-reduced-motion: reduce`, skip motion or apply an instant non-animated end state, keep feedback readable, do not block host clicks or focus, and never hide host text from assistive technology.
7. Define the interruption and cancel path: on hide, dismissal, timeout, node reuse with a new signature, SPA navigation, or extension unload, cancel and release animations, disconnect observers, and remove injected wrapper nodes; re-trigger once per text signature.
8. Run the deterministic verifier before finishing and record actual results rather than descriptive claims.

## Failure Modes / Anti-Patterns

- Animating only newly added nodes while reused live-region nodes update text in place and never re-trigger.
- Mutating framework-managed className, React props, or permanent inline styles to drive motion.
- Injecting permanent CSS overrides on the host document root instead of using per-run animations.
- Declaring "respects reduced motion" with no described non-animated end state.
- Omitting the timing budget, so entrance or exit outlives the host timeout and the node is removed mid-run.
- Omitting the cancel path, leaving animations and observers attached after dismissal or navigation.
- Matching one exact English label when the host localizes its feedback surface.
- Leaving `TBD`, `TODO`, or `FIXME` placeholders in a spec presented as complete.

## Worked Example

Raw brief: "Our extension clicks Not interested on a host SPA. The host reuses one live-region toast, shows 'Show fewer posts' and 'This post is irrelevant', has a Spanish variant 'No me interesa', uses data-theme light, dim, and black, and removes the toast after 6000ms."

Spec excerpt (`fixtures/motion-spec-good.md`): cue trigger is a characterData mutation whose trimmed text signature becomes "Show fewer posts" or "This post is irrelevant", plus a childList match for "No me interesa"; one re-trigger per signature. Timing budget is 220ms entrance, 160ms exit, 40ms stagger per chip, inside the 6000ms host timeout, with cubic-bezier(0.2, 0, 0, 1) entrance and ease-out exit. Reduced-motion fallback reveals the final state with no transform and no opacity transition. Cancel path calls animation.cancel(), disconnects the observer, and removes the wrapper on dismissal, timeout, navigation, reuse, or unload.

Fixture check: `fixtures/motion-spec-good.md` yields `RESULT: PASS` with exit 0. `fixtures/motion-spec-bad.md` (effect-only prose, no trigger, no budget, no reduced-motion branch, no cancel path, `FIXME` left in) yields `RESULT: FAIL` with the blockers `placeholder`, `missing-cue-trigger`, `missing-timing-budget`, `missing-reduced-motion-fallback`, and `missing-interruption-cancel`, exit 1.

## Output Contract

- Host Feedback Surface Inventory: surface type, added versus reused node, label and locale variants.
- Cue trigger per surface with observer options childList, subtree, and characterData plus reuse signature handling.
- Theme Token Map: theme state, token or computed color, resolved ink, and the named fallback.
- Timing budget in ms or s with easing per effect, plus the host timeout the run must beat.
- Non-mutating WAAPI motion profiles per effect, including the reduced-motion end state.
- Interruption and cancel path listing every teardown trigger.
- Every material claim carries `VERIFIED` or `[UNRESOLVED]` plus its artifact locator.

## Verification Before Finishing

- Run `python scripts/verify_host_feedback_spec.py <spec.md> --format text --dry-run` and confirm exit code 0 with zero blockers: cue trigger, timing budget, reduced-motion fallback, and cancel path all present, no placeholders, no BOM.
- Re-run with `--format json` to separate blockers from advisories (durations, named easing, degenerate durations).
- Confirm every cited path exists on disk: `scripts/verify_host_feedback_spec.py`, `references/host-feedback-motion-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/motion-spec-good.md`, `fixtures/motion-spec-bad.md`.
- Confirm the good fixture still passes and the bad fixture still fails, so the verifier has not drifted.

## Stop / Escalate / Degraded Mode

STOP and emit `[ESCALATE]` if the host surface cannot be observed without mutating framework-managed attributes, scraping private content, or automating host actions beyond the user-triggered injection. Never modify React-managed className or permanent style attributes on host elements, and never inject global CSS overrides onto the host document root.

If reduced-motion preference or host theme tokens cannot be determined, default to no animation and report `[UNRESOLVED]` instead of guessing. When halting, emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>`.

If the host app does not expose theme tokens, read computed colors from the feedback element via `getComputedStyle` and document the fallback. If the host reuses a single live-region node, switch to a text-signature check in addition to MutationObserver. If the Web Animations API is unavailable, document the limitation and never inject persistent style mutations as a silent substitute.

## Degraded-Mode Fallback and Re-Anchoring

- If an observed surface, label variant, or theme state is missing, publish the spec with that entry marked `[UNRESOLVED]` and its artifact locator rather than inventing a selector or color.
- If the verifier cannot run (no Python, read-only target), state that the deterministic gate is pending and keep the draft out of any "verified" claim.
- After context compaction or session resume, re-anchor via `read_target` on the active inputs and saved deliverable, then re-run the verifier and confirm state before changing findings.

## Gotchas

- A spec that reads well as prose can still fail the gate: the verifier looks for an explicit trigger, budget, reduced-motion end state, and cancel path, not adjectives.
- The 6000ms host timeout is a ceiling, not a target; stagger across many chips is the usual way a run overruns it.
