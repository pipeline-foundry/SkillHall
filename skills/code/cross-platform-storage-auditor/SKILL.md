---
name: cross-platform-storage-auditor
description: "Review cross-platform app storage where durable records must survive several operating systems: per-platform locations, sandbox permissions, stable record identity, schema versioning, atomic migration, rollback, and Unicode or case-sensitive path portability. Use when a storage layer or migration proposal spans targets and needs a defect-focused portability review. Do not use for cloud schema migrations, penetration testing, or any filesystem mutation without explicit permission."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "cross-platform,app-storage,path-portability,schema-upgrade,sandbox-permissions,unicode-paths"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Cross-Platform Storage Auditor

Audit a durable storage design for the portability and migration defects that destroy user data across macOS, Windows, and Linux. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Storage locations and how each platform resolves them.
- Sandbox, entitlement, and install model per target (per-user versus machine-wide).
- Record identity and filename policy.
- Schema version, migration sequence, backup, and rollback design.

## Abstract Capability Contract

- `read_target` to inspect the storage design and migration note.
- `run_verifier` to execute `scripts/audit_storage_portability.py` and record deterministic findings.
- `verify_state` to separate documented portability from assumed parity.
- `emit_report` to deliver graded defects with the platform on which each fails.

## Protocol

1. Trace the store location on each target to the platform API that resolves it. Any hardcoded path or string-concatenated separator is a defect.
2. State the sandbox and permission model: entitlements, container paths, scoped bookmarks, per-user versus machine install.
3. Confirm record identity is a generated stable id, never the filename, and that the filename policy survives case-insensitive volumes.
4. Confirm an explicit schema version and ascending, individually recorded migration steps.
5. Check migration atomicity: temp file on the same volume, fsync, atomic rename, or a transaction with a pre-migration backup.
6. Check rollback: a restorable backup and a post-migration integrity check.
7. Check path portability: NFC normalization with preserved display form, Windows reserved names, trailing dots and spaces, and the 260-character limit.
8. Grade every finding by platform and severity.

## Failure Modes / Anti-Patterns

- A hardcoded `/Users/<name>` path shipped as "works everywhere we tried".
- Rewriting the database in place during startup, so a crash leaves a half-migrated file.
- Using the user-visible title as the filename and therefore as the identity.
- Assuming case-sensitive filesystems, so two records collide on a default macOS volume.
- Normalizing a filename for storage but comparing the unnormalized form.
- Temp file created in the system temp directory, making the final rename cross-device.
- Placeholders (`TBD`, `TODO`, `FIXME`) in the backup or rollback section.

## Worked Example

Input: "Store notes at `/Users/analyst/NoteStore`, build paths by concatenation, rewrite the database in place at startup, use the note title as filename, back up later."

Findings: `hardcoded-user-path`, `path-string-concatenation`, `missing-sandbox-model`, `missing-schema-version`, `missing-migration-atomicity`, `missing-rollback-path`, `missing-unicode-normalization`, `missing-case-or-length-handling`, `parity-assumed`, and a `placeholder` blocker. Repair: platform API resolution per target, UUID record identity, `PRAGMA user_version` migrations in ascending order, temp-file-plus-fsync-plus-rename on the same volume with a `VACUUM INTO` backup, restore-on-failure, NFC storage with preserved display name, and reserved-name and path-length handling.

Fixture check: `fixtures/storage-design-good.md` passes with exit code 0. `fixtures/storage-design-bad.md` fails with the blockers listed above, exit code 1.

## Output Contract

- Platform matrix: target, resolved path, permission model, and the API used.
- Identity and schema verdict with the migration sequence.
- Migration atomicity and rollback verdict with the exact file operation described.
- Portability findings grouped by platform with the concrete failure (data loss, collision, unreadable store).
- Graded findings (BLOCKER / WARN / INFO) and the minimal change per finding.

## Verification Before Finishing

- Run `python scripts/audit_storage_portability.py fixtures/storage-design-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_storage_portability.py fixtures/storage-design-bad.md --format text --dry-run` and confirm exit code 1 with the blocker list above.
- Confirm each platform claim names the API that resolves it, not just the folder.
- Confirm `references/storage-portability-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- Confirming the defect requires reading or mutating a live user store; request a copy instead.
- The sandbox entitlement set is not available and the portability conclusion depends on it; mark unverified rather than assuming.
- The migration already shipped and users may be on a corrupted schema; this is an incident, and recovery instructions need human authorization.

Do not use this skill for server-side schema migrations, penetration testing, or any filesystem mutation.

## Degraded-Mode Fallback

- If only source snippets are available, audit the path and migration calls you can see and list unseen targets as explicit gaps.
- If the verifier cannot run, apply `references/storage-portability-rubric.md` manually and state that the deterministic gate did not execute.
- If a platform cannot be tested, state which claims are design-level only and untested.
- After lost session context, re-read the storage design and open findings before continuing.
