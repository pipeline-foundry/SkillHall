---
name: technical-tutorial-designer
description: "Author a grounded, reproducible procedural tutorial that starts at a normal entry point, states prerequisites and version constraints, gives one action per numbered step with expected observable outputs, verifies each phase, and recovers safely from named failures. Use when the job is to teach one concrete technical task from supplied setup, commands, and observed behavior. Do not use for README marketing copy, API reference, release notes, lesson plans, or procedures requiring flags and setup paths that are not grounded in supplied facts."
license: MIT
compatibility: "agentskills.io/v1; pure-judgment editorial craft, no runtime dependency."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "technical-writing,procedural-tutorial,prerequisites,version-constraints,troubleshooting,verification"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# technical-tutorial-designer

Design a tutorial a reader can traverse once, successfully, without guessing. Every step is grounded in supplied facts; every gap is labeled instead of filled.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`. Static lint plus the domain rubric in `references/tutorial-grounding-rubric.md`. No SHA-pinned promotion receipt is bound to this revision, so empirical teaching effectiveness is unmeasured.

## Inputs

- Task outcome and intended reader profile.
- Supported versions, platforms, and the normal entry point.
- Supplied commands, inputs, and literal expected outputs.
- Known errors, recovery actions, rollbacks, and constraints.

## Abstract Capability Contract

- `read_target` — read the brief and every supplied artifact before writing.
- `verify_state` — separate supplied facts from assumptions; tag each unsupplied fact.
- `apply_rubric` — work the checklist in `references/tutorial-grounding-rubric.md` and record actual findings.
- `emit_report` — deliver the tutorial plus gaps, placeholders, and untested claims.

## Protocol

1. **Frame.** One outcome, one reader, one starting state. Prerequisite checklist in the order the reader will hit them.
2. **Open at the real entry point.** Use the supplied console, CLI, or dialog. Never invent flags, menus, paths, credentials, or hidden setup.
3. **One action per step.** Each numbered step = action + exact input/command + expected observable output. Version and platform constraints sit beside the step they govern.
4. **Verify each phase.** Insert an explicit check that confirms prior state before the reader continues, and state how a success signal differs from an error symptom.
5. **Recover per named failure.** Diagnosis → safe recovery or supplied rollback → stop condition. No privilege escalation, no `--force`, no secret in a command.
6. **Keep the main path linear.** Placeholders marked with their source; optional variations isolated after the main path.
7. **Walk it once.** Check prerequisites-before-use, ordering, output-to-next-step continuity, and every claim against the brief; apply the rubric line by line before delivering.

## Failure Modes / Anti-Patterns

| Antipattern | Symptom | Fix |
| :--- | :--- | :--- |
| Invented mechanics | Flag or menu the brief never supplied | Delete it or tag `[NEEDS-CONFIRMATION]` |
| Hidden prerequisite | Step 3 assumes an unlisted sign-in | Move it into the checklist |
| Elevation as recovery | "Rerun as administrator" | Use the supplied role/permission path or stop |
| Documentation dump | Reference tables pasted as steps | Cut to the single traversed path |
| Confidence narration | "simply", "just", "obviously" | Replace with the real action or a check |
| Fake output | Plausible log invented for a gap | Neutral observation prompt, flagged |
| Version sprinkling | Same version note on every step | Attach only where behavior changes |
| No success signal | Ends without confirmation | Add observable completion check |

Full severity grading and edge cases: `references/tutorial-grounding-rubric.md`.

## Worked Example (compressed)

Supplied facts: CLI 2.4+; `acme open`; `acme export --format csv --out report.csv`; output `Exported 240 rows to report.csv`; `permission denied` = folder not writable; no credentials.

**Outcome:** export the workspace to CSV.
**Prerequisites:** Acme CLI 2.4 or later; an open workspace; no credentials required.

1. Run `acme open`. **Expect:** the workspace name is printed. If it is not, stop — the entry point is wrong.
2. Run `acme export --format csv --out report.csv`. **Expect:** `Exported 240 rows to report.csv`.
3. **Verify:** `report.csv` exists and the row count matches the confirmation.

**Recovery:** `permission denied` → the current folder is not writable; switch to a writable folder and rerun. Do not broaden permissions.
**Not covered:** formats other than CSV; exporting without a workspace.

Note what did not happen: no `--force`, no elevated rerun, no invented output line.

## Output Contract

1. **Outcome & reader** — one sentence, plus starting state.
2. **Prerequisites** — ordered, with version/platform constraints attached.
3. **Steps** — numbered, one action each, each with input and expected observable output.
4. **Verification points** — after each phase, with success vs error symptom.
5. **Recovery table** — `failure | diagnosis | safe recovery or rollback | stop condition`.
6. **Boundary** — what the tutorial does not cover.
7. **Gaps** — placeholders, `[NEEDS-CONFIRMATION]` tags, and untested claims.
8. **Verification record** — rubric checklist result and any unresolved WARN.

## Verification Before Finishing

Re-read the draft against `references/tutorial-grounding-rubric.md`:

- BLOCKER count is zero (invented mechanics, hidden prerequisites, unsupported versions, elevation, secrets, no success signal, destructive step without rollback).
- Remaining WARNs are either fixed or listed under Gaps with a reason.
- Every command, flag, path, and output string appears in the brief.
- The draft satisfies all eight Output Contract sections.

End the response with: `RUBRIC: references/tutorial-grounding-rubric.md | BLOCKERS: <n> | WARNS: <n> | GAPS: <n>`.

## STOP / Escalate

Emit `[ESCALATE]` and halt instead of guessing when:

1. **Entry point missing** — no supplied starting console or command; deliver a draft skeleton with the gap labeled, invent nothing.
2. **Fact conflict** — supplied version, output, and command contradict each other; state both readings and stop.
3. **Unsafe recovery required** — the only supplied fix is escalation, credential sharing, or a destructive reset without rollback.
4. **Outcome unverifiable** — no observable success signal exists anywhere in the brief.
5. **Brief asks to omit a prerequisite** — refuse: a tutorial that hides a prerequisite is not reproducible.

## Degraded-Mode Fallback

- **No observable output supplied:** write a neutral observation prompt ("the reader should see a success confirmation") and tag `[NEEDS-CONFIRMATION]`; never fabricate console text.
- **Version support unknown:** mark `must-confirm` and keep platform branches explicit rather than collapsing them.
- **Small context or quantized model:** draft one phase per pass, then run the phase-boundary check before joining; emit plain lines instead of tables.
- **Post-compaction or lost session state:** re-run `read_target` on the brief and `verify_state` on the draft before continuing, then re-check the prerequisite-to-step mapping from line 1.
- **Rubric unavailable:** run the ten-item checklist from memory, tag `[UNVERIFIED-LOCAL-RUN]` in the verification record.

## Fixtures

- `fixtures/trigger-suite.json` — train/validation trigger split.
- `fixtures/eval-suite.json` — capability, regression, and two holdout tasks.
