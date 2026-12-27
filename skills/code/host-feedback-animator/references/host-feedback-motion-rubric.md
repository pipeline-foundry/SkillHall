# Host Feedback Motion Spec Rubric

## Table of Contents

- [1. Blocker Gates](#1-blocker-gates)
- [2. Section Requirements](#2-section-requirements)
- [3. Anti-Patterns](#3-anti-patterns)
- [4. Severity Classes](#4-severity-classes)
- [5. Edge Cases](#5-edge-cases)
- [6. Verification Commands](#6-verification-commands)

## 1. Blocker Gates

A motion spec fails closed when any of the following is absent or unverifiable:

- Cue trigger: the host event, node addition, attribute toggle, or text-signature change that starts the animation, stated once per surface.
- Timing budget: entrance, exit, and stagger durations in ms or s, plus the host timeout the animation must finish before.
- Reduced-motion fallback: the concrete non-animated end state applied when prefers-reduced-motion: reduce matches.
- Interruption and cancel path: what happens on dismissal, timeout, SPA navigation, node reuse, and extension unload.
- No unresolved placeholder tokens (TBD, TODO, FIXME) anywhere in the spec.
- Encoding is UTF-8 without BOM; a BOM or non-UTF-8 body is a hard fail.

## 2. Section Requirements

- Every required section names concrete host artifacts: surface type, selector or container, label variants, locale strings.
- Durations are single numbers with explicit units; mixing units without stating the conversion is a defect.
- The cue trigger distinguishes added nodes from reused nodes with in-place text updates, since characterData changes never fire childList.
- The reduced-motion branch states the final visual state, not merely "skip animation", so the surface stays readable.
- The cancel path covers every teardown trigger the host controls: dismissal, timeout, route change, teardown.
- Claims that cannot be tied to an observed host artifact are tagged unresolved rather than asserted.

## 3. Anti-Patterns

- Animating only newly added nodes and silently dropping reused-node text updates.
- Writing framework-managed attributes (className, permanent inline style) to drive motion.
- Injecting permanent CSS overrides on the host document root instead of per-run animations.
- Treating "respect reduced motion" as a statement of intent with no described end state.
- Relying on one exact English label when the host localizes its feedback surface.
- Omitting the cancel path because the surface "usually disappears on its own".

## 4. Severity Classes

| Class | Criteria | Verifier behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing cue trigger, timing budget, reduced-motion fallback, or cancel path; BOM; unresolved placeholder; unreadable target | Exit 1, fail-closed |
| WARN | No parseable ms/s duration; no named easing; zero-length or negative duration | Reported only, exit code unchanged |
| INFO | Stylistic naming, optional stagger detail, alternative easing | Advisory text only |

## 5. Edge Cases

- Host reuses one live-region node: requires a text-signature trigger, not node addition.
- Host exposes no theme tokens: colors resolve from computed styles; the spec must name the fallback.
- Web Animations API unavailable: the spec documents the limitation instead of substituting persistent style writes.
- Motion still running when the node is removed: the cancel path must release the animation before the node is discarded.
- Locale variants added later: the trigger list must allow extension without rewriting the animation profile.

## 6. Verification Commands

- Deterministic gate: run the verifier against the spec and require exit code 0.
- Machine-readable audit: request JSON output to list blockers and advisories separately.
- Oracle smoke test: the good fixture must pass and the bad fixture must fail.
