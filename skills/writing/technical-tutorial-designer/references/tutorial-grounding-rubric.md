# Tutorial Grounding Rubric (technical-tutorial-designer)

Severity: **BLOCKER** = stops delivery; **WARN** = ship only with an explicit gap note; **INFO** = polish.

## 1. Severity definitions

| Severity | Meaning | Handling |
| :--- | :--- | :--- |
| BLOCKER | Reader cannot complete the task, or the path is unsafe/unsupported | Rewrite or STOP with labeled gap |
| WARN | Reader can complete the task but wastes time or hits an avoidable error | Fix when cheap, else flag |
| INFO | Readability, cadence, formatting | Optional |

## 2. BLOCKER failure modes

- **Invented mechanics.** Flag, menu, command, file path, or credential never supplied in the brief. Grounding is binary: supplied or marked `[NEEDS-CONFIRMATION]`.
- **Hidden prerequisite.** Step 3 silently assumes a sign-in, install, license, or role that never appears in the checklist.
- **Unsupported version.** Procedure uses behavior outside the stated version window, or asserts support for versions the brief never named.
- **Elevation as recovery.** "Rerun as administrator", `chmod 777`, disabling a security check, or forcing a locked migration offered to clear an error.
- **Secret exposure.** Procedure asks the reader to paste tokens, passwords, or keys into a command, URL, or screenshot.
- **No success signal.** The last step ends without a stated, observable confirmation of completion.
- **Destructive step without rollback.** Delete, migrate, overwrite, or revoke action with no supplied revert path.

## 3. WARN failure modes

- Multiple actions packed into one numbered step, so a single failure is untraceable.
- Expected output given as a vague mood ("you should see some logs") instead of literal text.
- Version constraint parked in a preamble far from the step it governs.
- Placeholder (`<your-id>`) used without a statement of where the value comes from.
- Optional branch interleaved into the main path, breaking linear reproducibility.
- Recovery advice without a stop condition, so the reader retries forever.
- Distinguishing expected output from error symptom left implicit.

## 4. INFO failure modes

- No "what this tutorial does not cover" boundary.
- Long undifferentiated output block instead of the two or three lines that matter.
- Inconsistent noun for the same UI element across steps.

## 5. Anti-patterns (reject these shapes)

- **Documentation dump**: reference material pasted in as steps. A tutorial is a single traversed path.
- **Screenshot-only step**: the action exists nowhere in text.
- **Confidence narration**: "simply", "just", "easy", "obviously" where a real unseen step may be involved.
- **Rewritten history**: silently correcting the supplied facts to match plausibility instead of flagging a conflict.
- **Fake output**: plausible-looking console output invented to fill a gap.
- **Recovery table of permissions**: every error answered with a broader privilege or disabled safeguard.
- **Version sprinkling**: ">= 2.0" pasted everywhere without knowing which step actually changed behavior.

## 6. Quality checklist (run before delivering)

1. One stated outcome, one reader profile, one entry point — all traceable to the brief.
2. Every prerequisite appears before its first use.
3. Every numbered step has: action, exact input or command, expected observable output.
4. Every phase boundary has a verification that distinguishes success from error symptom.
5. Each named failure has diagnosis → safe recovery or rollback → stop condition.
6. No invented symbol: grep the draft for commands, flags, and paths absent from the brief.
7. No privilege escalation, secret paste, or unsupplied destructive step.
8. Optional variations are separated from the main path.
9. Untested claims and unknowns are labeled, not smoothed over.
10. The deliverable shape matches the Output Contract sections.

## 7. Edge cases

- **Entry point unknown**: open the tutorial at the last verified state and label the gap; do not invent a console.
- **Version ambiguous ("current")**: write the constraint as must-confirm and give the check command only if supplied.
- **Windows/macOS divergence**: keep one primary platform in the main path; the other becomes an explicit branch.
- **Output varies by data**: state the invariant part ("row count line", "success banner") rather than the full transcript.
- **GUI vs CLI supplied for the same task**: pick the supplied primary path; mention the other only if the brief gives it.
- **Third-party gateway in the middle (proxy, VPN, SSO)**: treat it as a prerequisite, never as a troubleshooting suggestion invented mid-path.
- **Reader already partially set up**: give one sentinel check that proves prior state before step 1.
