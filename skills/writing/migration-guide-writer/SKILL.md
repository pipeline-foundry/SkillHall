---
name: migration-guide-writer
description: "Writes developer upgrade and migration guides from breaking-change contracts, linking exact old-to-new API mappings, deprecation deadlines, verification steps, and rollback instructions. Use when a library, SDK, API, schema, or CLI ships a new version with breaking changes and users need a sequenced, dependency-safe upgrade path grounded in an actual contract diff, changelog, or release note. Do not use for auditing drift between existing docs and code with no upgrade target (route to docs-code-drift-auditor), reviewing a PR's backward compatibility (route to api-contract-checker), writing introductory tutorials, or producing release announcements and marketing copy."
license: MIT
compatibility: "Portable agentskills.io/v1 package; no external runtime dependencies. Quality-First Methodology v2.4, L1 Playbook tier."
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "migration-guide,upgrade-docs,breaking-changes,deprecation,rollback"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Migration Guide Writer

A changelog lists what changed; an upgrade guide moves a developer from version A to version B without downtime or silent corruption. The unit of work is one breaking item: what it was, what it becomes, why the difference can hurt, how to prove the migration took, and what stops you from going back.

This package is L1 Playbook: a strong protocol plus the domain rubric in `references/migration-guide-rubric.md`. Effectiveness is unmeasured (`empirical_tier: UNVERIFIED`); no empirical promotion receipt exists for this revision.

## Use when ... Do not use for ...

Use when:
- A release removes or changes a method, endpoint, config key, CLI flag, schema field, default value, error shape, or wire format, and humans must cross that boundary.
- A team hands over a contract diff, deprecation notice, or release notes and asks for the upgrade path.
- Multiple services or stored data must move together and someone must name the point of no return.

Do not use for:
- Doc-versus-code drift with no upgrade target (route to `docs-code-drift-auditor`).
- Backward-compatibility review of a pull request (route to `api-contract-checker`).
- First-contact tutorials, feature comparisons, launch posts, or changelog editing.

## Inputs
- Pinned source and target versions with release dates and support windows.
- Contract diff or breaking-change list: endpoints, methods, config keys, schemas, CLI flags, defaults.
- Before/after snippets or type signatures for each changed call.
- Runtime prerequisites, deployment topology, and persistence constraints (stored payloads, rolling deploys, backups).

Abstract capabilities used below: `read_target` (inspect supplied artifacts), `list_workspace` (enumerate supplied files and ledgers), `propose_diff` (draft BEFORE/AFTER edits), `verify_state` (trace each claim to a supplied locator), `write_artifact` (save the guide), `emit_report` (deliver per Output Contract).

## Protocol
1. **Version matrix first.** State exact from/to pins, whether a bridge release is required, the source version's end-of-support date, and a reader-effort estimate with its basis. If the target rejects the source version, the guide starts at the bridge, never at the target.
2. **Sort every change into four tracks.** (1) Mechanical replacements: rename or config move, codemod-safe with stated caveats. (2) Behavior shifts: same syntax, different result, flagged loudly. (3) Data and persistence: schema, serialization, wire format. (4) Runtime prerequisites: minimum runtime, OS, database, hardware.
3. **Sequence by dependency, not by changelog order.** Prerequisites, then data/schema expand, then code and config, then traffic switch, then cleanup and contract shot.
4. **Give every breaking item a record.** Change ID, BEFORE block, AFTER block, observable behavioral delta (units, defaults, error types, sync vs async, field presence), and Required Action: CODEMOD, MANUAL_EDIT, CONFIG_ONLY, or DATA_MIGRATION.
5. **Write the state-compatibility section.** Say whether old instances can read data written by new code during a rolling deploy and which writes are irreversible. Expand-contract beats simultaneous cutover wherever the data allows it.
6. **Attach verification that can fail.** Each check names the command or probe, what it proves, and a binary pass criterion. Mark commands not read from the supplied repo as [ASSUMED].
7. **Close with rollback per phase.** Mark every irreversible boundary with a literal `POINT_OF_NO_RETURN` marker and the proof required before crossing it: verified backup, restore drill, or completed dual-write drain.

Work in dependency order and stop expanding scope: the guide covers the supplied diff, not a hypothetical rewrite.

## Failure Modes / Anti-Patterns

- **Silent-break blindness.** Renaming a key or field without checking units, defaults, or nullability. `timeout_seconds: 5` becoming `timeout_ms: 5` is a thousandfold regression that survives review because it looks like a rename.
- **Changelog transcription.** "Removed `legacyField`" with no reader action, no BEFORE/AFTER, and no way to prove the change landed.
- **Fantasy rollback.** "Redeploy the old image" after an irreversible column drop or non-backward-compatible message write. Old code cannot read data that lost the old shape.
- **Direct-jump advice.** Sending readers from an unsupported source version to the target because that is one row in a table.
- **Fabricated tooling.** Inventing a codemod package, CLI flag, or migration endpoint absent from every supplied artifact. Tag [UNVERIFIED] instead.
- **Always-green verification.** Checks that cannot fail ("ensure the app starts") deliver no signal.
- **Mixed-risk batches.** One "apply all renames" step that quietly includes a data rewrite.
- **Audience collapse.** Operator runbook and SDK consumer notes glued together when their prerequisites differ.
- **Deadline omission.** Deprecation date quoted without the removal date, or support windows dropped from the matrix.

## Worked Example (condensed)

Input: SDK v2.7 to v3.0. Diff says `timeout_seconds` is renamed to `timeout_ms`, `getUser(id)` now returns the user object instead of `{ data: user }`, and Node 20 is required.

Correct shape of the output:
- Version matrix: v2.7 to v3.0, direct upgrade supported, v2.7 support ends 2027-05-01, Node 20 prerequisite.
- Step 0 (prerequisite): move the runtime to Node 20 and re-run the existing suite on v2.7 first.
- B2, CONFIG_ONLY: `timeout_seconds: 5` becomes `timeout_ms: 5000`; the rename alone yields 5 milliseconds.
- B1, MANUAL_EDIT, silent shift: `const { data } = client.getUser(id)` becomes `const user = client.getUser(id)`; the old destructuring yields an undefined binding and throws nothing.
- Verification: no remaining `timeout_seconds` references, no destructuring at `getUser` call sites, staging check that returned user IDs are defined and the timeout still holds.
- Rollback: package pin back to v2.7 plus reverting call sites and config. No `POINT_OF_NO_RETURN` in SDK state itself; business writes persisted while on v3.0 are not undone.

The wrong output for the same input is a two-column rename table with no unit note, no silent-shift warning, and no rollback statement.

## Output Contract
Deliver a Markdown guide with these parts, in this order:
1. **Scope & Version Matrix**: from/to pins, bridge requirement, source end-of-life date, effort estimate with basis.
2. **Setup Prerequisites**: runtime, toolchain, and data prerequisites as blocking Step 0.
3. **Sequenced Upgrade Steps**: phase-named and dependency-safe, each carrying Change ID, Required Action tag, BEFORE block, AFTER block, behavior delta, and consequence of skipping.
4. **Behavioral Delta Callouts**: silent shifts, changed defaults, error-shape and unit changes, grouped so the highest-risk item cannot be missed.
5. **Database & State Compatibility**: concurrent-instance readability, irreversible writes, expand-contract status.
6. **Verification**: checks with command or probe, what each proves, binary pass criterion, and [ASSUMED] tags where the command is not from supplied artifacts.
7. **Rollback Plan**: per phase, with literal `POINT_OF_NO_RETURN` markers and pre-crossing requirements.
8. **Open Items**: every claim tagged [UNVERIFIED], [ASSUMED], or [UNRESOLVED] with the artifact needed to close it.

Never silently drop a section. An empty section states why it does not apply (for example "no schema change in this diff").

## Verification Before Finishing
Walk `references/migration-guide-rubric.md` section by section and resolve each finding:
1. Re-read the guide against rubric Sections 1 and 2; every diff item has an ID, action tag, and both blocks.
2. Confirm each verification check can fail; rewrite or delete checks that cannot.
3. Trace every version number, default, date, and tool name to a supplied artifact; tag the rest.
4. Confirm each irreversible boundary has a `POINT_OF_NO_RETURN` marker and a stated pre-crossing proof.
5. Confirm ordering: no step depends on a later step and no cleanup precedes its drain.
6. Report the rubric pass with open INFO items listed explicitly. Report BLOCKER or WARN findings as open, never as done.

## STOP and Escalation Rules
- STOP before writing rollback advice for an irreversible drop or format rewrite; label `POINT_OF_NO_RETURN` and require verified backup or restore-drill evidence.
- STOP if source or target version is unpinned; mark the draft provisional and request exact pins.
- STOP and refuse if asked to omit a backup warning, promise image-only rollback after irreversible state change, or present unverified tooling as official.
- ESCALATE to the release owner when the upgrade needs a coordinated multi-service cutover over shared persisted state with no backward-compatible bridge.
- Emit `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <decision owner and choice>` when halting.

## Degraded-Mode and Re-Anchoring Fallback
- **Only raw changelogs, no official migration notes:** reconstruct candidate steps from diff entries, tag unverified commands and snippets [ASSUMED], and add an explicit confirm-with-release-owner item.
- **Partial before/after snippets:** show the smallest context that compiles or runs, state that surrounding boilerplate is omitted, and keep attribute names identical across blocks.
- **Unknown runtime prerequisites:** make confirm-runtime-compatibility a blocking Step 0 instead of guessing minimum versions.
- **No persistence or backup detail:** state the reversibility claim as conditional and mark recovery-point objective and backup schedule [UNRESOLVED].
- **Small context or post-compaction resume:** re-anchor with `read_target` on the supplied artifacts and the saved guide, then confirm findings with `verify_state` before editing. Never restate a version matrix from memory.
