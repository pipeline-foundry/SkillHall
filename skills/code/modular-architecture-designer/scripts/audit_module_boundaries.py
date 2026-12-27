#!/usr/bin/env python3
"""Deterministic verifier for a modular architecture diagnosis or design.

Stdlib only, no network, read-only. Exit 0 = PASS, 1 = FAIL (fail-closed).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BOM_BYTES = b"\xef\xbb\xbf"
PLACEHOLDER_RE = re.compile(r"\b(?:TBD|TODO|FIXME|XXX)\b")
CYCLE_RE = re.compile(r"(?i)(<->|\bcircular (?:dependenc|import)|\bcycle\b)")
LEAKY_RE = re.compile(
    r"(?i)(leaky abstraction|\braw (?:db |database )?row\b|\bsql string|\borm entit|exposes? internal)"
)

RULES = (
    (
        "missing-module-map",
        "BLOCKER",
        "require",
        re.compile(r"(?i)\bmodules?\b"),
        "No module decomposition stated; boundaries are unidentifiable.",
    ),
    (
        "missing-public-api",
        "BLOCKER",
        "require",
        re.compile(r"(?i)public\s+(api|interface|surface)"),
        "No public API per module; consumers have no stable contract.",
    ),
    (
        "missing-dependency-direction",
        "BLOCKER",
        "require",
        re.compile(r"(?i)(dependency\s+direction|depends?\s+on|forbidden\s+edge)"),
        "Dependency direction not stated for the modules under review.",
    ),
    (
        "circular-dependency",
        "BLOCKER",
        "forbid",
        CYCLE_RE,
        "Circular dependency present; neither module is testable in isolation.",
    ),
    (
        "leaky-abstraction",
        "BLOCKER",
        "forbid",
        LEAKY_RE,
        "Public API leaks internal storage or implementation detail.",
    ),
    (
        "missing-testability",
        "WARN",
        "require",
        re.compile(r"(?i)test(able|ed)\b|isolat"),
        "No testability statement; isolation cannot be judged.",
    ),
    (
        "missing-migration-plan",
        "WARN",
        "require",
        re.compile(r"(?i)migrat|rollback"),
        "No migration path or rollback for the proposed boundary change.",
    ),
    (
        "missing-ownership",
        "WARN",
        "require",
        re.compile(r"(?i)owner|ownership|team"),
        "No ownership mapping; boundaries may drift without accountability.",
    ),
    (
        "unresolved-placeholder",
        "BLOCKER",
        "forbid",
        PLACEHOLDER_RE,
        "Unresolved TBD/TODO/FIXME/XXX placeholder inside the diagnosis.",
    ),
)


def classify(text: str):
    findings = []
    for rule_id, severity, mode, pattern, message in RULES:
        hit = pattern.search(text) is not None
        if (mode == "require" and not hit) or (mode == "forbid" and hit):
            findings.append({"id": rule_id, "severity": severity, "message": message})
    return findings


def load_target(target: Path):
    try:
        raw = target.read_bytes()
    except OSError as exc:
        return None, [{"id": "unreadable-target", "severity": "BLOCKER", "message": f"Cannot read target: {exc}"}]
    if raw.startswith(BOM_BYTES):
        return None, [{"id": "utf8-bom", "severity": "BLOCKER", "message": "Target file starts with a UTF-8 BOM."}]
    try:
        return raw.decode("utf-8"), None
    except UnicodeDecodeError as exc:
        return None, [{"id": "invalid-utf8", "severity": "BLOCKER", "message": f"Target is not valid UTF-8: {exc}"}]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Audit a modular architecture design or diagnosis document.")
    parser.add_argument("target", help="Path to the architecture design markdown file")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--dry-run", action="store_true", help="Read-only check mode (default behavior)")
    args = parser.parse_args(argv)

    target = Path(args.target)
    text, errors = load_target(target)
    findings = errors if errors is not None else classify(text)
    blockers = [item for item in findings if item["severity"] == "BLOCKER"]
    warnings = [item for item in findings if item["severity"] == "WARN"]
    result = "FAIL" if blockers else "PASS"

    if args.format == "json":
        print(
            json.dumps(
                {
                    "result": result,
                    "target": str(target),
                    "blockers": len(blockers),
                    "warnings": len(warnings),
                    "findings": findings,
                },
                indent=2,
            )
        )
    else:
        print(f"RESULT: {result}")
        print(f"target: {target}")
        print(f"blockers: {len(blockers)}  warnings: {len(warnings)}")
        for item in findings:
            print(f"  [{item['severity']}] {item['id']}: {item['message']}")
    return 0 if result == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())