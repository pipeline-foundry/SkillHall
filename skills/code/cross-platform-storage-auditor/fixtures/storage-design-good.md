# Local Note Store - Cross-Platform Design

## Storage locations

Each target resolves its base directory through the platform API, never by string concatenation:

- macOS: `~/Library/Application Support/NoteStore` resolved with `appDataDir`
- Windows: `%APPDATA%\NoteStore` resolved with `getPath('userData')`
- Linux: `$HOME/.local/share/notestore` resolved from `XDG_DATA_HOME`

Paths are joined with `os.path.join` / `pathlib.Path` (or the platform equivalent), never by string concatenation with literal separators.

## Sandbox and permissions

On macOS the app runs sandboxed with the user-selected file entitlement; the sandbox container path is used for the store and a scoped bookmark is persisted when the user grants access to an external folder. On Windows per-user install, no elevation is required because the store lives under the user profile.

## Record identity

Every note has a stable `uuid` primary key generated once at creation and never reused, so a record moved between platforms keeps its identity even when its filename changes.

## Schema version and upgrade

The database records `schema_version` in `PRAGMA user_version`. Migrations run in ascending order with a recorded version per step, so an older install opening a newer file refuses to write rather than corrupting it.

## Migration atomicity

Each migration writes to a temp file in the same directory as the target, fsyncs it, then performs an atomic rename over the original. The temp file must live on the same volume so the rename cannot degrade into a cross-device copy. SQLite migrations run inside a transaction with a preceding `VACUUM INTO` backup.

## Rollback and backup

Before any migration the current database is copied to `backup-v<old>.db` with its schema version recorded. If a migration fails or the integrity check fails afterwards, the app restores the backup and reports the failure rather than starting with partial data.

## Unicode and case handling

Filenames are normalized to NFC before storage, while the original display form is preserved in a `display_name` column for rendering. Comparisons use the normalized form. Because macOS volumes may be case-insensitive, record identity is never derived from the filename; a case-insensitive collision is impossible by construction.

## Reserved names and path length

Attachments avoid Windows reserved names (CON, PRN, AUX, NUL, COM1-9, LPT1-9) and trailing dots or spaces. Attachment paths are kept under the 260-character limit by storing content-addressed files under a short prefix rather than nesting user-provided names.
