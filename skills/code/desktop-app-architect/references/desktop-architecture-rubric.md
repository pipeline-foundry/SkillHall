# Desktop Architecture Rubric

## Table of Contents

- [1. Process and Privilege Boundary](#1-process-and-privilege-boundary)
- [2. IPC Contract](#2-ipc-contract)
- [3. Filesystem, Offline, and Platform](#3-filesystem-offline-and-platform)
- [4. Severity Classes](#4-severity-classes)
- [5. Anti-Patterns](#5-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Process and Privilege Boundary

- The ADR names the processes and what each is allowed to do: main (windows, filesystem, updates, menu, tray), renderer (UI only), utility or worker processes where used.
- Privileged capability lives only in the main process. Any design where the renderer holds filesystem, shell, or OS integration authority has already given up the boundary.
- Renderer hardening is stated concretely: `sandbox: true`, `contextIsolation: true`, `nodeIntegration: false`, and a Content-Security-Policy with no inline script and no remote origins.

## 2. IPC Contract

- Channels are enumerated and allowlisted in a preload script exposed through `contextBridge`. A generic bridge ("send any channel", "expose the whole ipcRenderer") is equivalent to node integration.
- Every main-process handler validates its payload against a schema before use; unvalidated IPC is the classic privilege-escalation path.
- Every handler verifies the sender frame or origin, so an embedded frame cannot call privileged channels.
- The contract names the channels, not just the mechanism.

## 3. Filesystem, Offline, and Platform

- The renderer never receives an actionable path. The main process canonicalizes user-chosen paths, checks containment within the granted root, and rejects traversal; macOS external folders use scoped bookmarks.
- Offline support states the write path (local store plus outbox), the drain order, and the conflict rule (version counter, merge, user prompt, or documented last-write-wins). "Sync when the connection returns" is not a conflict rule.
- Platform integration is inventoried per target: menu bar, tray or app indicator, dock, deep links or custom protocol, notarization and code signing, auto-launch, per-user versus machine install.
- Update ownership is assigned to one process, and the update path states signature verification and rollback.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | `nodeIntegration: true` or equivalent; generic IPC bridge; no renderer sandbox or CSP; no filesystem isolation; offline edits with no conflict rule | Do not build; the security and data-integrity model is absent |
| WARN | IPC payloads unvalidated; channels not enumerated; platform inventory incomplete; update path unprotected | Resolve before the first release |
| INFO | Menu or tray items undecided; notarization unconfirmed; crash reporting unassigned | Track to closure |

## 5. Anti-Patterns

- `nodeIntegration: true` justified by "it saves a preload script".
- Forwarding the entire `ipcRenderer` through `contextBridge`, which is node integration with extra steps.
- Passing a user-typed path straight from the renderer into the filesystem layer.
- Loading remote content in the privileged window.
- "We will support offline by syncing when it reconnects", with no conflict rule.
- Placeholders (`TBD`, `TODO`, `FIXME`) for menu, notarization, or update behaviour in a shipped ADR.

## 6. Edge Cases

- Deep links and custom protocols: parse and validate in the main process only; never let a URL drive a privileged path.
- Multiple windows: each renderer needs its own sender-frame check; a check that only validates "some window" is insufficient.
- Auto-launch and background agents: state the permission prompt and whether the app can start without a window.
- File watchers on large workspaces: state the watch scope and the fallback when the OS watch limit is hit.
- Crash reporting: which process reports, and what user data is excluded from the payload.
