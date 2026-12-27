# Cross-Platform Storage Rubric

## Table of Contents

- [1. Locations and Permissions](#1-locations-and-permissions)
- [2. Identity and Schema](#2-identity-and-schema)
- [3. Migration Safety and Path Portability](#3-migration-safety-and-path-portability)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Locations and Permissions

- Each target resolves its store through the platform API (`appDataDir`, `getPath('userData')`, `XDG_DATA_HOME`), never through a hardcoded absolute path and never through string concatenation with literal separators.
- The sandbox model is stated per platform: macOS entitlements and containers, Windows per-user versus machine install, Linux file permissions. A path that is readable in development outside a sandbox may be unreadable inside it.
- User-selected external folders require scoped bookmarks or equivalent persisted grants; a remembered path without a grant fails after restart.

## 2. Identity and Schema

- Records carry a stable generated identifier (UUID or equivalent), independent of filename, path, and case. Deriving identity from a filename breaks on case-insensitive volumes and on rename.
- The store records an explicit `schema_version` and refuses to write with a version it does not understand.
- Upgrades run in ascending order with a recorded version per step so a partial upgrade is detectable and resumable.

## 3. Migration Safety and Path Portability

- Migrations are atomic: temp file in the same directory, fsync, atomic rename; or a transaction with a pre-migration backup. Rewriting a database in place during startup has no failure mode that leaves the data intact.
- The temp file must be on the same volume, or the rename degrades into a copy and loses atomicity.
- A rollback exists: restore the backup on failure of the migration or of the post-migration integrity check.
- Unicode names are normalized (NFC) for storage and comparison while the original display form is preserved.
- Windows reserved names (CON, PRN, AUX, NUL, COM1-9, LPT1-9), trailing dots and spaces, and the 260-character path limit are handled explicitly.
- Durability is stated: fsync, journal, or documented crash behaviour for single-file stores.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Hardcoded user path; in-place non-atomic migration; no schema version; identity derived from filename; no rollback; no Unicode or case handling | Block the release; data loss on corruption, crash, or rename |
| WARN | No sandbox statement; temp file volume unstated; durability unstated; reserved-name handling missing | Resolve before the store ships cross-platform |
| INFO | Normalization policy stated but display form undocumented; backup retention unset | Track to closure |

## 5. Anti-Patterns

- `/Users/<name>/...` hardcoded and declared portable because "it worked on the machines we tried".
- Rewriting the database in place at startup so a crash leaves a half-migrated file.
- Using the note title as the filename and calling it an identity.
- Assuming every filesystem is case-sensitive, so two notes silently collide on macOS.
- Normalizing filenames while keeping the original unnormalized string as the lookup key.
- Placeholders (`TBD`, `TODO`, `FIXME`) in a migration or backup section.

## 6. Edge Cases

- Downgrade: an older build opening a newer store must refuse to write, not migrate backwards.
- Roaming versus local profiles on Windows: state which is authoritative when both exist.
- Concurrent instances: a second instance must not migrate while the first holds the store open.
- Disk full during migration: the temp write fails and the original must remain untouched.
- Network or synced folders (iCloud, OneDrive): rename atomicity and partial-file visibility differ; document the behaviour.
