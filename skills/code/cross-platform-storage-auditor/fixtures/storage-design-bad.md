# Local Note Store

## Where it lives

We hardcode the path as /Users/analyst/NoteStore and build subpaths by concatenating strings, which works on all platforms we tried.

## Migration

We rewrite the database file in place during startup so there is no extra disk usage. If the process dies mid-way the file is probably fine.

## Filenames

We use the note title as the filename and assume all filesystems are case sensitive.

## TBD

Backup and rollback policy to be decided later.
