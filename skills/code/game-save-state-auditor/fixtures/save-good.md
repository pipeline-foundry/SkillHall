# Save System Integrity Audit - platformer build 1.4

## Atomic write path
Every slot is written to a temporary file in the same directory, flushed with fsync, then promoted with an atomic rename onto the live slot. The previous file stays in place as the last-known-good backup until the new file validates, so a crash at any point leaves a loadable save.

## Version header
Each container starts with a version header: magic bytes, schema version, payload length, checksum, and build id. The loader reads the header before touching any game state.

## Migration chain
Migrations are ordered single-step functions: v3 -> v4 -> v5, v5 -> v6. Each step validates its own output and preserves unknown fields, so data written by a mod survives a migration instead of being dropped or defaulted to null.

## Load validation
On load the checksum is verified before mutating game state. A mismatched or truncated file is quarantined rather than deleted, and the next validated generation is used instead.

## Autosave rotation
Autosave keeps a rotating ring of three generations plus the manual slot. Generation N+1 is written while generation N stays loadable, and pruning of older generations runs only after validation succeeds.

## Crash and roundtrip tests
The test matrix covers a roundtrip load/save for each supported schema version, crash injection between write, fsync and rename, a power-loss simulation, and a corrupt-newest-generation case asserting fallback to the previous slot.

## Future version guard
A save from a newer build is rejected with a clear message and the file stays untouched; a downgrade path is rejected rather than partially parsed.
