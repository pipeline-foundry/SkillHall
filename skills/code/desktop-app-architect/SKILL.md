---
name: desktop-app-architect
description: "Plan process and privilege boundaries, IPC channel contracts, renderer hardening, filesystem isolation, offline conflict behaviour, platform integration, and update ownership for a desktop application. Use when designing a desktop app architecture or reviewing an architecture decision record before implementation. Do not use for generic web architecture, raw deployment automation, or detailed updater-manifest review, which belongs to the update integrity audit."
license: MIT
compatibility: "agentskills.io/v1; Python 3.10+ stdlib verifier, no network"
metadata:
  version: "2.0.0"
  spec: "agentskills.io/v1"
  category: "code"
  tags: "desktop-architecture,process-isolation,ipc-security,filesystem-isolation,offline-architecture,platform-integration"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Desktop App Architect

Produce or review an architecture decision record for a desktop application: who holds privilege, how IPC crosses the boundary, how files are reached, what happens offline, what each platform expects, and who owns updates. Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

## Inputs Expected

- Target platforms and distribution model (store, direct download, enterprise deployment).
- Framework and shell (Electron, Tauri, native, or hybrid) and its security defaults.
- Data model, sync requirements, and offline expectations.
- Platform integration asks: tray, menu, deep links, notifications, auto-launch, file associations.

## Abstract Capability Contract

- `read_target` to inspect the supplied ADR, configuration, and platform requirements.
- `run_verifier` to execute `scripts/audit_desktop_architecture.py` and record deterministic findings.
- `verify_state` to separate documented security settings from assumed framework defaults.
- `emit_report` to deliver the ADR review with graded findings per boundary.

## Protocol

1. Draw the process model: main, renderer, utility workers, and what each may do. Privileged capability belongs to the main process only.
2. Enumerate IPC channels and the preload allowlist; state the payload schema per channel and the sender-frame check.
3. Record renderer hardening explicitly: `sandbox: true`, `contextIsolation: true`, `nodeIntegration: false`, and a CSP with no inline script and no remote origins.
4. Define filesystem isolation: the renderer never holds an actionable path; the main process canonicalizes, containment-checks, and rejects traversal; external folders use scoped bookmarks.
5. Define offline behaviour: local-first write path, outbox drain order, and the conflict rule named explicitly.
6. Inventory platform integration per target, including signing and notarization.
7. Assign update ownership to one process and cross-reference the update integrity audit for manifest and rollback details.
8. Run the verifier and grade the gaps.

## Failure Modes / Anti-Patterns

- `nodeIntegration: true` justified by avoiding a preload script.
- Exposing the whole `ipcRenderer` through `contextBridge`, which is node integration with extra steps.
- Passing a user-typed path from the renderer directly into the filesystem layer.
- Loading remote content in the privileged window.
- "Support offline by syncing when the connection returns" with no conflict rule.
- Sandbox or CSP disabled to make a dependency work.
- Placeholders (`TBD`, `TODO`, `FIXME`) for menu, notarization, or update behaviour in a shipped ADR.

## Worked Example

Raw request: "Ship a note editor with a web UI; we want file access from the UI and offline sync."

ADR direction: main process owns filesystem, dialogs, tray, and updates; renderer is unprivileged with `sandbox: true`, `contextIsolation: true`, `nodeIntegration: false` and a self-only CSP; five allowlisted channels (`notes:read`, `notes:write`, `notes:list`, `dialog:pickFolder`, `app:version`) each validating a zod schema and the sender frame; workspace folder granted through a dialog, canonicalized and containment-checked in main; offline writes to SQLite with an outbox and a per-note version counter with a user prompt on divergence; platform inventory per OS including notarization and a custom URL scheme parsed only in main; updates owned by main and verified/rolled back per the update integrity audit.

Fixture check: `fixtures/desktop-adr-good.md` passes with exit code 0. `fixtures/desktop-adr-bad.md` fails with `node-in-renderer`, `missing-process-boundary`, `missing-ipc-contract`, `missing-renderer-hardening`, `missing-filesystem-isolation`, `offline-without-conflict-rule`, `missing-platform-integration`, and `placeholder` blockers, exit code 1.

## Output Contract

- Process and privilege table: process, allowed capability, and forbidden capability.
- IPC contract table: channel, payload schema, sender check, and effect.
- Renderer hardening list with each setting and its value.
- Filesystem isolation rule, offline write path with the conflict rule, and the per-platform integration inventory.
- Update ownership statement with a pointer to the manifest-level audit.
- Graded findings (BLOCKER / WARN / INFO) tied to the boundary they violate.

## Verification Before Finishing

- Run `python scripts/audit_desktop_architecture.py fixtures/desktop-adr-good.md --format text --dry-run` and confirm exit code 0.
- Run `python scripts/audit_desktop_architecture.py fixtures/desktop-adr-bad.md --format text --dry-run` and confirm exit code 1 with the blocker list above.
- Confirm every claimed security setting is stated as configured, not inherited by default.
- Confirm `references/desktop-architecture-rubric.md`, `fixtures/trigger-suite.json`, and `fixtures/eval-suite.json` exist before citing them.

## STOP / Escalate Rules

STOP and escalate when:

- The team asks for renderer filesystem access to work around a framework limitation; that is a security decision requiring explicit sign-off, not a design detail.
- A store policy (macOS or Microsoft) forbids the intended integration (custom protocol, auto-launch); the distribution plan changes.
- Signing or notarization credentials are unavailable, which blocks shipping rather than architecture.

Do not use this skill for generic web architecture, infrastructure deployment, or manifest-level updater review.

## Degraded-Mode Fallback

- If only source code is available, derive the process model from configuration and mark every inferred setting `inferred`.
- If the verifier cannot run, apply `references/desktop-architecture-rubric.md` manually and state that the deterministic gate did not execute.
- If platform requirements are unknown, deliver the cross-platform core and list per-platform gaps explicitly.
- After lost session context, re-read the ADR and open findings before continuing.
