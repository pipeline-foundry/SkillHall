#!/usr/bin/env python3
"""Deterministic verifier for game save-state audit deliverables.

Stdlib only, zero network. Audits a Markdown save/load design or audit report for
atomic persistence, version headers, migration chains, corruption recovery and
autosave rotation, plus encoding and placeholder hygiene.

Exit codes: 0 = PASS, 1 = blockers found, 2 = usage or I/O error.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"\b(TBD|TODO|FIXME|XXX|PLACEHOLDER)\b")

# (regex, check id, detail) — absence of the pattern is a blocker.
REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(temporary|temp)[-\s]?(file|copy|slot)|\|\.tmp\b",
     "missing-temp-file-write",
     "no temporary-file write step before replacing the live slot"),
    (r"(?i)(atomic\s+(rename|replace|promote|swap)|os\.replace|MoveFileEx|rename)",
     "missing-atomic-replace",
     "no atomic rename/replace promoting the temp file onto the slot"),
    (r"(?i)(fsync|flush|durab)",
     "missing-durability-barrier",
     "no flush/fsync durability barrier before the atomic replace"),
    (r"(?i)(version\s+(header|field|tag)|schema\s+version|save\s+version)",
     "missing-version-header",
     "no version header or schema version recorded in the save container"),
    (r"(?i)(migrat|upcast|upgrade\s+step)",
     "missing-migration-chain",
     "no migration chain described for older save versions"),
    (r"(?i)(ordered|stepwise|step-by-step|v\d+\s*(->|to|=>)\s*v\d+)",
     "missing-ordered-migration",
     "migration order is unstated; steps must be ordered and single-purpose"),
    (r"(?i)(preserv\w*\s+unknown|unknown\s+(field|key)s?\s+(are\s+)?(preserved|kept|retained))",
     "missing-unknown-field-preservation",
     "unknown or modded fields are not preserved across migration"),
    (r"(?i)(checksum|\bcrc\d*\b|sha-?256|hash)",
     "missing-integrity-check",
     "no checksum or hash recorded for the save payload"),
    (r"(?i)(before\s+(mutating|applying|parsing|loading)\s+game\s+state|validate\w*\s+before\s+(apply|mutat|load))",
     "missing-validation-order",
     "load validation order is unstated; verify before mutating game state"),
    (r"(?i)rotat|ring|generation|\bslots?\b",
     "missing-autosave-rotation",
     "no autosave rotation, ring buffer or multi-slot policy"),
    (r"(?i)(last[- ]known[- ]good|known[- ]good|fallback|backup)",
     "missing-last-known-good",
     "no last-known-good fallback when the newest save fails validation"),
    (r"(?i)(quarantine|isolat\w*\s+corrupt|corrupt\w*\s+(file|save))",
     "missing-corruption-quarantine",
     "corrupt saves are not quarantined for diagnosis and rollback"),
    (r"(?i)(round[- ]?trip)",
     "missing-roundtrip-test",
     "no save/load roundtrip test evidence"),
    (r"(?i)(crash|interrupt|power[- ]?loss|kill\s+-9)",
     "missing-crash-test",
     "no crash or interrupted-write test evidence"),
    (r"(?i)(future[- ]version|newer\s+(build|version)|downgrade|unsupported\s+version)",
     "missing-future-version-guard",
     "no guard rejecting saves from a newer build or downgrade path"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def blocker(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    for lineno, line in enumerate(text.split("\n"), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                blocker(filename, lineno, "unresolved-placeholder",
                        f"unresolved placeholder '{hit.group(0)}'")
            )
    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(blocker(filename, 1, check, detail))
    return findings


def read_document(path: str, findings: List[Dict]) -> Optional[str]:
    try:
        raw = open(path, "rb").read()
    except OSError:
        findings.append(blocker(path, 1, "unreadable-file", f"could not read file: {path}"))
        return None
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(blocker(path, 1, "utf8-bom", "file starts with a UTF-8 BOM"))
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(blocker(path, 1, "not-utf8", f"file is not valid UTF-8: {path}"))
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    audited = 0
    if os.path.isdir(path):
        names = sorted(n for n in os.listdir(path) if n.lower().endswith(".md"))
        if not names:
            findings.append(blocker(path, 1, "no-auditable-files",
                                    f"directory contains no Markdown deliverables: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text = read_document(full, findings)
            if text is None:
                continue
            audited += 1
            findings.extend(audit_text(text, full))
        return findings, audited

    if not os.path.exists(path):
        findings.append(blocker(path, 1, "target-missing", f"target does not exist: {path}"))
        return findings, 0
    text = read_document(path, findings)
    if text is None:
        return findings, 0
    return audit_text(text, path), 1


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "SAVE INTEGRITY AUDIT - save_integrity_checker.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
    else:
        lines.append("RESULT: PASS - no blockers found")
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "save_integrity_checker.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": 0,
        "files_audited": audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="save_integrity_checker.py")
    parser.add_argument("target", help="Markdown deliverable or directory of deliverables")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true", help="Read-only check, never writes")
    args = parser.parse_args(argv)

    findings, audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f.get("blocker") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
