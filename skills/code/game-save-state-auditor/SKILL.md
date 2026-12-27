---
name: game-save-state-auditor
description: "Audit player save/load designs and post-incident reports for atomic persistence, version headers, migration chains, corruption recovery, autosave rotation, and future-version handling. Use when reviewing a local save system, a save-format migration, a lost-progress incident, or a save/load test plan. Do not use for backend database migration audits, server-side account storage design, cloud-sync bandwidth tuning, or writing save editors and cheat tools."
license: MIT
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "save-data,persistence,versioning,migration,atomic-write"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Game Save State Auditor

Honest status: Layer-1 static contract with verifier-backed depth. The deterministic checks in `scripts/save_integrity_checker.py` and the rubric in `references/save-integrity-rubric.md` cover concrete structural requirements. Empirical effectiveness on shipped games is unmeasured; this revision carries no empirical verification badge.

Audit how a game writes, versions, migrates, and recovers player save data, then return an atomicity verdict, migration risk list, and recovery test matrix.

## Inputs Expected

- Save/load source, save container format, and the field or struct definitions.
- Version header layout and the migration map (which version steps exist, in what order).
- Autosave policy: slot count, rotation rule, prune timing, manual slot behavior.
- Existing crash, corruption, interrupted-write, and roundtrip test logs or fixtures.
- The incident report or design doc being audited, as Markdown.

## Abstract Capability Contract

- `read_target` to inspect the supplied design, source artifacts, and binding constraints.
- `run_verifier` to execute `scripts/save_integrity_checker.py` and record deterministic findings or pending checks.
- `verify_state` to keep provenance, distinguishing observed code behavior from design intent.
- `emit_report` to deliver the verdict, findings, and test matrix with evidence and next actions.

## Use When / Do Not Use For

- **Use when** reviewing an atomic write path, a save version header, a migration chain, an autosave rotation scheme, a corrupt-save recovery path, a future-version or downgrade case, or a save/load test plan.
- **Do not use for** backend SQL/NoSQL migration audits, server account-storage or MMO persistence sharding design, cloud-sync bandwidth work, netcode reconciliation, or producing save editors and cheat tools.

## Execution Protocol

1. Locate the write path and classify it: in-place overwrite, temp-write plus atomic replace, or unknown. Flag any direct in-place write as a blocker and quote the line.
2. Confirm the durability barrier: flush and fsync must precede the replace, and a crash between rename and directory sync must be considered.
3. Map the version header contents (magic, schema version, length, checksum, build id). Absence of a version field blocks every later migration claim.
4. Walk the migration chain step by step: ordered, single-purpose steps, each validating its own output, preserving unknown and modded fields, logging every defaulted field.
5. Check load validation order: header, checksum, structure, then mutation of game state. Any mutation before validation is a blocker.
6. Review autosave rotation and recovery: at least two validated generations plus the manual slot, last-known-good fallback, corruption quarantine, prune only after validation.
7. Check future-version and downgrade behavior: reject and leave bytes untouched, never partially parse.
8. Require test evidence: roundtrip per supported version, crash injection at write/fsync/rename, corrupt-newest-generation fallback. Record missing evidence as pending, not as passing.
9. Produce the verdict with a per-check mapping to the rubric and a crash/version compatibility matrix.

## Failure Modes / Anti-Patterns

- In-place overwrite of the live slot, so a crash leaves a truncated save and no rollback.
- Rename without fsync, presented as durable because "rename is atomic".
- Header written last, so a partial file looks like a valid payload with no version.
- Unordered migrations, or migrations that stop at the first unknown key and default it away silently.
- Single autosave slot, or pruning that deletes the last known good before the new file validates.
- Corrupt saves deleted instead of quarantined, destroying diagnostic evidence.
- Newer-build save partially parsed by an older build.
- Claiming atomicity or compatibility with no crash or cross-version test evidence.
- Leaving `TBD`/`TODO`/`FIXME` placeholders or a UTF-8 BOM in the delivered document.

## Worked Example

Brief: "Our save function opens `player.sav` directly and writes in place; autosave overwrites one slot every few minutes. Migration to the new format is TODO."

Finding set: `missing-temp-file-write`, `missing-atomic-replace`, `missing-durability-barrier`, `missing-version-header`, `missing-migration-chain`, `missing-ordered-migration`, `missing-unknown-field-preservation`, `missing-integrity-check`, `missing-validation-order`, `missing-last-known-good`, `missing-corruption-quarantine`, `missing-roundtrip-test`, `missing-crash-test`, `missing-future-version-guard`, plus `unresolved-placeholder` on the TODO line.

Verdict: not shippable. Required end state: temp file in the same directory, flush and fsync, atomic rename, version header with checksum validated before mutation, ordered v-to-v steps preserving unknown fields, a rotating autosave ring with last-known-good fallback and quarantine, and a crash matrix at write/fsync/rename.

Fixture check: `fixtures/save-good.md` emits `RESULT: PASS` with exit code 0; `fixtures/save-bad.md` emits `RESULT: FAIL` with the blocker list above and exit code 1.

## Output Contract

- **Verdict:** PASS / FAIL with the blocker count and the rubric IDs that fired.
- **Atomicity evidence:** quoted write sequence and where the durability barrier sits.
- **Version and migration risks:** header fields present or missing, ordered step list, field-preservation gaps.
- **Recovery matrix:** per version and per crash point, what was tested, what is pending.
- **Unverified claims:** every compatibility or atomicity claim without test evidence, listed explicitly.

## Verification Before Finishing

- Run `python scripts/save_integrity_checker.py <deliverable.md> --format text --dry-run` and confirm exit code 0 for a compliant deliverable.
- Confirm the negative control fails: `python scripts/save_integrity_checker.py fixtures/save-bad.md` must exit 1, and `fixtures/save-good.md` must exit 0.
- Re-run with `--format json` for a machine-readable finding list, and confirm `"result": "PASS"` on the good fixture.
- Confirm every path cited here exists on disk: `scripts/save_integrity_checker.py`, `references/save-integrity-rubric.md`, `fixtures/save-good.md`, `fixtures/save-bad.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.
- Cite the rubric item (B1-B9, W1-W5, I1-I3) for each finding so the verdict is traceable.

## STOP / Escalate

STOP and escalate, returning a provisional checklist only, when:

- No save format, version header, or migration code is supplied; state that atomicity is unverified rather than assuming a pattern.
- The migration target schema is ambiguous; request the version map before claiming cross-version compatibility.
- Live save data would be modified to gather evidence; require a copy of the fixture instead of mutating the player's file.
- The request is to build a save editor, cheat tool, or integrity bypass; decline and offer the audit instead.

## Degraded-Mode Fallback

If runtime crash hooks are unavailable, deliver a crash-injection test plan instead of a test result, and label the atomicity claim as pending evidence. If only one version sample exists, mark all cross-version and forward-compatibility claims unverified. If an artifact, log, or measurement is missing, state that evidence is pending; never present a design intent as an observed result. After lost session context, re-read the supplied save code and the current verdict before continuing.
