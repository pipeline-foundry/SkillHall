#!/usr/bin/env python3
"""audit_desktop_architecture.py

Deterministic, standard-library-only verifier for desktop application
architecture decision records. Implements the blocker checks of
references/desktop-architecture-rubric.md.

Audits an architecture decision record (Markdown or JSON) for:
  * missing process or privilege boundary model
  * missing IPC channel contract (allowlist, validation, sender check)
  * missing filesystem isolation statement
  * missing offline and sync behaviour
  * missing platform integration inventory
  * missing security posture for the renderer (sandbox, CSP, node integration)
  * exposing a general-purpose IPC bridge or Node in the renderer
  * missing update/rollback ownership boundary
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_desktop_architecture.py <adr.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: renderer compromise escalating to full filesystem access,
unvalidated IPC messages crossing the trust boundary, and offline edits that
silently overwrite newer server state.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED: List[Tuple[str, str, str]] = [
    (r"""(?i)(main\s+process|renderer|privileged\s+process|utility\s+process|process\s+boundary|process\s+model)""", "missing-process-boundary", "no process or privilege boundary model"),
    (r"""(?i)(ipc|invoke|channel\s+(allow-?list|contract)|preload|contextBridge|message\s+contract)""", "missing-ipc-contract", "no IPC channel contract"),
    (r"""(?i)(filesystem\s+(isolation|access|scope)|path\s+(allow-?list|validation)|dialog\s+(for\s+)?file|user-selected\s+(file|folder))""", "missing-filesystem-isolation", "no filesystem isolation statement"),
    (r"""(?i)(offline|sync|queue\s+while\s+offline|conflict\s+resolution|reconnect)""", "missing-offline-strategy", "no offline or sync behaviour"),
    (r"""(?i)(menu\s+bar|system\s+tray|dock|notariz|code\s+sign|auto-?launch|deep\s+link|custom\s+protocol|platform\s+integration)""", "missing-platform-integration", "no platform integration inventory"),
    (r"""(?i)(csp|content[- ]security[- ]policy|sandbox\s*[:=]\s*true|contextIsolation|nodeIntegration\s*[:=]\s*false|renderer\s+hardening)""", "missing-renderer-hardening", "no renderer security posture (CSP, sandbox, context isolation)"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(nodeIntegration\s*[:=]\s*true|enableRemoteModule\s*[:=]\s*true)""", "node-in-renderer", "Node integration enabled in the renderer"),
    (r"""(?i)(ipcRenderer\s+forwarded\s+wholesale|expose\s+the\s+entire\s+ipc|generic\s+ipc\s+bridge|send\s+any\s+channel)""", "generic-ipc-bridge", "general-purpose IPC bridge exposed to the renderer"),
    (r"""(?i)(disable\s+(the\s+)?(sandbox|csp)|turn\s+off\s+(the\s+)?sandbox)""", "sandbox-disabled", "sandbox or CSP disabled"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


VALIDATION_RE = re.compile(r"(?i)(schema\s+validat|zod|ajv|validate\s+(the\s+)?(payload|arguments|params)|sender\s+(check|frame)|origin\s+check)")
IPC_CHANNEL_RE = re.compile(r"(?i)(channels?\s+(allow-?list|names?)|allowlist\s+of\s+channels|invoke\(\s*[\x27\"][a-z0-9:.\-]+|\\b[a-z]+:[a-z]+\\b)")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if re.search(r"(?i)(ipc|contextBridge|invoke)", text) and not VALIDATION_RE.search(text):
        findings.append(
            _finding(
                "ipc-payload-unvalidated",
                "IPC is used with no schema validation or sender-origin check on the main-process side",
                filename,
            )
        )

    if re.search(r"(?i)(ipc|invoke|contextBridge)", text) and not IPC_CHANNEL_RE.search(text):
        findings.append(
            _finding(
                "ipc-channels-unnamed",
                "IPC is described without naming the channels or the allowlist that constrains them",
                filename,
            )
        )

    if re.search(r"(?i)(offline|sync)", text) and not re.search(r"(?i)(conflict|merge|last[- ]write|version\s+vector|crdt|server\s+wins|user\s+is\s+prompted)", text):
        findings.append(
            _finding(
                "offline-without-conflict-rule",
                "offline edits are supported but no conflict resolution rule is stated",
                filename,
            )
        )

    if re.search(r"(?i)(auto[- ]?updat|update\s+(channel|feed))", text) and not re.search(r"(?i)(sign|verif|rollback|roll\s+back|staged)", text):
        findings.append(
            _finding(
                "update-path-unprotected",
                "auto-update is referenced with no signature verification or rollback statement",
                filename,
            )
        )

    return findings



def _finding(check: str, detail: str, path: str = "$") -> Dict[str, Any]:
    return {"check": check, "path": path, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    for lineno, line in enumerate(text.splitlines(), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                {
                    "check": "placeholder",
                    "path": filename + ":" + str(lineno),
                    "detail": "unresolved placeholder '" + hit.group(0) + "'",
                    "blocker": True,
                }
            )

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(check, detail, filename))

    for pattern, check, detail in FORBIDDEN_RES:
        match = pattern.search(text)
        if match:
            findings.append(_finding(check, detail + " (matched: '" + match.group(0)[:60] + "')", filename))

    findings.extend(domain_checks(text, filename))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file: " + path
    bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8-sig" if bom else "utf-8")
    except UnicodeDecodeError as exc:
        return None, "invalid UTF-8: " + str(exc)
    return text, ("bom" if bom else None)


def audit_target(path: str) -> Tuple[List[Dict[str, Any]], int]:
    findings: List[Dict[str, Any]] = []
    files_audited = 0

    if not os.path.exists(path):
        findings.append(_finding("target-missing", "target does not exist: " + path, path))
        return findings, 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith((".md", ".json", ".yaml", ".yml")))
        if not names:
            findings.append(_finding("no-auditable-files", "directory contains no auditable spec files", path))
            return findings, 0
        targets = [os.path.join(path, name) for name in names]
    else:
        targets = [path]

    for full in targets:
        text, status = read_text(full)
        if text is None:
            findings.append(_finding("unreadable-file", str(status), full))
            continue
        files_audited += 1
        if status == "bom":
            findings.append(_finding("utf8-bom", "file starts with a UTF-8 byte-order mark", full))
        findings.extend(audit_text(text, full))

    return findings, files_audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = ["DESKTOP ARCHITECTURE AUDIT - audit_desktop_architecture.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + item["check"] + "] " + item["path"] + " - " + item["detail"])
    else:
        lines.append("RESULT: PASS - no blockers found")
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_desktop_architecture.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_desktop_architecture.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_target(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
