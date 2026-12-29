# Interaction Pattern Benchmark: deleting a project

Canonical task: user deletes a project, notices the mistake, and recovers it if the product allows recovery. Step-counting rule: one click per pointer activation, one keystroke per key press, typed field counted as a single entry action.

## Evidence Coverage

| Product | Evidence | Coverage |
| :--- | :--- | :--- |
| Alpha (v4.2 screenshots, 6 frames) | Modal with type-to-confirm, item-count warning, post-confirm state | EVIDENCE_COMPLETE |
| Beta (v2.9 recording, 41s) | Trash icon, toast with Undo and visible 8s timer | EVIDENCE_COMPLETE |
| Gamma (v7.1 screenshots, 3 frames) | Trash icon and generic "Are you sure?" modal only | EVIDENCE_PARTIAL |

## Comparison Matrix

| Dimension | Alpha | Beta | Gamma |
| :--- | :--- | :--- | :--- |
| Steps for canonical task | 2 clicks plus typing the project name | 1 click to delete, 1 click to undo | 2 clicks to confirm, outcome [UNVERIFIED] |
| Active-state feedback | Modal names project and warns about 12 dependent items | Toast states project deleted with Undo | Generic confirmation text, no impact summary |
| Error prevention | Type-to-confirm friction gate | None before action, post-action undo | Generic confirm button |
| Recovery path | Irreversible, modal text states deletion is permanent | Undo active for 8 seconds (timer visible in recording) | Recovery [UNVERIFIED], not captured |
| Progressive disclosure | Full dialog before commit | None | None |
| Keyboard cues | Focus trap visible, Enter behaviour NOT_OBSERVED | NOT_OBSERVED | NOT_OBSERVED |

## Archetypes and Tradeoffs

- Friction-before (Alpha): near-zero accidental deletion even for distracted users; cost is high effort on every intentional delete and no forgiveness after confirmation.
- Recovery-after (Beta): fastest intentional delete; cost is a short 8 second window that fails users who notice the mistake later.
- Generic confirmation (Gamma): moderate effort with low information value; users click through text that names no consequence. Final outcome remains [UNVERIFIED].

## Recommendation for Our Product

Our constraints: medium blast radius deletion inside a web dashboard, frequent expert use, keyboard-heavy operators, accessibility target WCAG 2.2 AA.

1. Recommended: friction-before for destructive set with visible impact count, one-click confirm, plus a 30 second Undo toast. [ASSUMED] duration, to be validated in a prototype test.
2. Alternative: recovery-after only. Rejected for our frequency profile because the 8 second window in the sample is shorter than our observed recovery discovery time, which is [UNRESOLVED] pending instrumentation.
3. Validation step before build: run a 5-user unmoderated test on the prototype confirming recovery discoverability and keyboard focus order, since keyboard navigation is NOT_OBSERVED in every supplied capture.

Note on scope: three products is a small convenience sample. We report the observed mechanisms and do not treat any count here as an adoption mandate for our risk profile.
