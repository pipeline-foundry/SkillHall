# ADR-014: Process Model, IPC, and Filesystem Isolation for NoteDesk

## Context

NoteDesk is a note editor for macOS, Windows, and Linux, built on a web renderer hosted by a native shell.

## Decision: process and privilege boundary

Two processes. The main process owns windows, the menu bar, the tray, the filesystem, and update control. The renderer is unprivileged and owns only UI. All privileged work crosses a single boundary.

## IPC channel contract

A preload script exposes a fixed allowlist of channels via `contextBridge`, each with a typed signature: `notes:read`, `notes:write`, `notes:list`, `dialog:pickFolder`, `app:version`. There is no generic bridge; the renderer cannot invoke arbitrary channels.

Every main-process handler validates its payload against a schema (zod) before use, and every handler checks the sender frame is the main window's top frame (origin check) so an embedded iframe cannot call privileged channels.

## Renderer hardening

`sandbox: true`, `contextIsolation: true`, `nodeIntegration: false`, and `webSecurity` left at its default. A Content-Security-Policy restricts scripts to self with no inline scripts and no remote origins. Remote content is never loaded in the main window.

## Filesystem isolation

The renderer never receives a filesystem path it can act on. The user selects a workspace folder through `dialog:pickFolder`; the main process canonicalizes the path, verifies it resolves inside the granted workspace root, and rejects traversal. All reads and writes use this validated root. On macOS a scoped bookmark is persisted for the chosen folder.

## Offline behaviour

All edits are written to a local SQLite store first and queued in an outbox table. When the connection returns the queue drains in order. Conflict resolution: last-write-wins on a per-note version counter, and when the server version advanced beyond the local base the user is prompted to keep one side; no silent overwrite.

## Platform integration inventory

macOS: menu bar, dock badge, notarized distribution, scoped bookmarks, custom URL scheme `notedesk://`. Windows: system tray, per-user install under the profile, no elevation, jump list. Linux: app indicator, XDG desktop entry, no auto-launch by default. Deep links are parsed and validated in the main process only.

## Update ownership

The main process owns update download and staging; the renderer only renders progress. Updates are signature-verified and staged for rollback (see ADR-015).

## Consequences

Renderer compromise yields UI-only capability. The cost is one IPC round trip per privileged action and a schema to maintain per channel.
