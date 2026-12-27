# Save Integrity Rubric

Domain rubric for game save/load correctness: atomic persistence, version headers, migration chains, corruption recovery, and autosave rotation. Severity levels: BLOCKER stops sign-off, WARN requires justification, INFO is advisory. Each item is checked deterministically by `save_integrity_checker.py`.

## BLOCKER — Persistence integrity

- **B1 In-place overwrite.** The deliverable writes directly into the live slot. Required: temporary file in the same directory, then atomic replace. A crash mid-write must leave the previous file intact.
- **B2 No durability barrier.** Bytes are written without flush/fsync before the replace. A power loss can leave a zero-length or partial slot even with a rename.
- **B3 Unvalidated load path.** Load mutates game state before verifying checksum and structure. Validation order must be: read header, verify checksum, parse, then apply.
- **B4 Missing version header.** No magic, schema version, payload length, or checksum in the container. Without a version field every later migration is guesswork.
- **B5 Unordered or lossy migration.** Steps are applied in an unknown order, or unknown/modded fields are dropped or silently defaulted. Required: ordered single-step functions, each validating its own output, preserving unknown fields.
- **B6 No last-known-good fallback.** Autosave overwrites the only loadable generation. Required: a rotating ring with at least two validated generations plus the manual slot, pruning only after the new file validates.
- **B7 Corrupt file destroys evidence.** Corrupt saves are deleted or overwritten instead of quarantined. Quarantine preserves the bytes for diagnosis and rollback.
- **B8 Future-version save parsed anyway.** A newer build's save is partially applied by an older build. Required: reject on version greater than supported maximum, leave the file untouched.
- **B9 No recovery test evidence.** No crash-injection, interrupted-write, or roundtrip test matrix covering old, current, and future versions.

## WARN — Reviewable weaknesses

- **W1 No migration fixture set.** Migration code exists but there is no fixture of an old-version save to prove the chain.
- **W2 Backup pruning mid-write.** Pruning runs before validation succeeds, so a failed write can delete the only good copy.
- **W3 Unlogged defaults.** Missing fields are defaulted with no log line, so silent data loss is invisible in support cases.
- **W4 Single-version evidence.** Only one version sample exists; cross-version claims are unverified.
- **W5 Cloud-sync assumptions.** Sync is assumed atomic across devices with no conflict or merge rule stated.

## INFO — Residual notes

- **I1** Save format is binary and undocumented; a short field map would reduce future migration risk.
- **I2** Slot naming and directory layout are not specified; naming drift complicates support.
- **I3** Compression or encryption changes the checksum surface; note which layer owns integrity.

## Failure modes

| Failure mode | Symptom | Detection |
| --- | --- | --- |
| Truncated write | Save loads to blank or partially reset world | B1, B2 via crash-injection at write/fsync/rename points |
| Version skew | Old build mangles a newer save | B4, B8 via future-version fixture |
| Migration loss | Inventory or quest fields vanish after patch | B5 via unknown-key fixture |
| Autosave collapse | One corrupt autosave loses all progress | B6, B7 via corrupt-newest-generation test |

## Anti-patterns

- "It works on my machine": no crash matrix, so the atomic claim is untested.
- Writing the header last: a truncated file has a valid-looking payload and no version.
- Treating rename as durability: rename is atomic, not durable; fsync must precede it.
- Migrating in place without a pre-migration copy, destroying the only rollback.
- Defaulting unknown fields to null to "normalize" the schema.

## Edge cases to state explicitly

- Crash exactly between rename and directory fsync.
- Save from a newer build, then a downgrade to the older build.
- Two autosave generations validated at once after an interrupted prune.
- Save modified by a mod that adds fields the build does not know.
- Read-only install directory where the temp file cannot be created.

## Scoring

Every B-item is a sign-off blocker. A deliverable passes only when all B-items are evidenced in the text, not asserted. W-items must carry a written justification or be fixed; I-items are recorded as residual risk.
