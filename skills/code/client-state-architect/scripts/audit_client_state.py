#!/usr/bin/env python3
"""audit_client_state.py

Deterministic, standard-library-only verifier for client state ownership
and async ordering contracts. Implements the blocker checks of
references/client-state-rubric.md.

Audits a client-state design (Markdown or JSON) for:
  * missing state ownership map (client, server, URL, derived)
  * missing derived-state or single-source-of-truth rule
  * missing request ordering or stale-response rule
  * missing invalidation rule after mutation
  * missing reset rule on logout or tenant switch
  * missing error and loading state definition
  * missing navigation lifecycle rule (unmount, back navigation)
  * duplicated server data held in two stores
  * optimistic updates with no rollback path
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_client_state.py <spec.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: last-write-wins races between overlapping requests, stale
cached rows rendered after a filter change, cross-tenant data bleed after an
account switch, and optimistic UI that never reverts on failure.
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
    (r"""(?i)(server\s+state|remote\s+state|fetched\s+data|api\s+state)""", "missing-server-state-ownership", "no ownership statement for server state"),
    (r"""(?i)(client\s+state|ui\s+state|local\s+state|ephemeral\s+state)""", "missing-client-state-ownership", "no ownership statement for client or UI state"),
    (r"""(?i)(url\s+state|query\s+param|search\s+param|route\s+param|\bdeep[- ]link)""", "missing-url-state", "no statement of which state lives in the URL"),
    (r"""(?i)(derived\s+state|single\s+source\s+of\s+truth|computed\s+from|no\s+duplicat)""", "missing-derived-state-rule", "no derived-state or single-source-of-truth rule"),
    (r"""(?i)(race|stale\s+response|out[- ]of[- ]order|abort\s+controller|request\s+id|sequence\s+number|latest[- ]wins)""", "missing-ordering-rule", "no rule for overlapping requests or stale responses"),
    (r"""(?i)(invalidat\w*|refetch|revalidate|cache\s+bust)""", "missing-invalidation", "no cache invalidation rule after mutation"),
    (r"""(?i)(logout|sign[- ]out|tenant\s+(switch|change)|account\s+switch|\breset\s+(the\s+)?(store|cache))""", "missing-reset-rule", "no reset rule for logout or tenant switch"),
    (r"""(?i)(optimistic|pessimistic|loading\s+state|pending\s+state|error\s+state)""", "missing-async-ui-states", "no definition of optimistic, loading, or error presentation"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(copy\s+(the\s+)?server\s+data\s+into\s+(a\s+)?(client|global)\s+store|mirror\s+the\s+server\s+response\s+in\s+two\s+stores)""", "duplicated-server-data", "server data duplicated into a second store"),
    (r"""(?i)(assume\s+requests\s+(always\s+)?(return\s+)?in\s+order|responses\s+arrive\s+in\s+order)""", "assumed-request-order", "response ordering assumed by construction"),
    (r"""(?i)(no\s+rollback|never\s+revert|leave\s+the\s+optimistic\s+value)""", "optimistic-without-rollback", "optimistic update with no rollback path"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


OWNERSHIP_TABLE_RE = re.compile(r"(?m)^\s*\|.*(state|owner|source).*\|")
TENANT_RE = re.compile(r"(?i)(tenant|account|organization|workspace)")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if not OWNERSHIP_TABLE_RE.search(text):
        findings.append(
            _finding(
                "missing-ownership-table",
                "no state ownership table; a prose paragraph cannot be diffed, so drift goes unnoticed",
                filename,
            )
        )

    if re.search(r"(?i)optimistic", text) and not re.search(r"(?i)(rollback|revert|on\s+error|on\s+failure)", text):
        findings.append(
            _finding(
                "optimistic-without-revert",
                "optimistic update described with no revert-on-failure path",
                filename,
            )
        )

    if TENANT_RE.search(text) and not re.search(r"(?i)(clear|purge|drop|evict|reset)\w*\s+(the\s+)?(entire\s+)?(query\s+)?(cache|store|state|data)", text):
        findings.append(
            _finding(
                "tenant-switch-cache-not-cleared",
                "multi-tenant design never says the cache or store is cleared on a tenant switch",
                filename,
            )
        )

    if re.search(r"(?i)(url|query\s+param|search\s+param)", text) and not re.search(r"(?i)(back\s+button|browser\s+history|history\.push|replaceState|deep[- ]link|back\s+navigation)", text):
        findings.append(
            _finding(
                "url-state-without-history-rule",
                "URL state is used but no browser history or back-navigation behaviour is stated",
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
    lines = ["CLIENT STATE CONTRACT AUDIT - audit_client_state.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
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
        "tool": "audit_client_state.py",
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
    parser = argparse.ArgumentParser(prog="audit_client_state.py")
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
