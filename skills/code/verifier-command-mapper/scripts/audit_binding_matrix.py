#!/usr/bin/env python3
"""Deterministic auditor for a Verification Binding Matrix deliverable.

Checks a Markdown matrix that binds abstract verification obligations to concrete
local commands. Zero network, Python 3.10+ stdlib only, read-only by design.

Exit codes:
    0 = PASS (no BLOCKER findings)
    1 = FAIL (one or more BLOCKER findings, fail-closed)
    2 = usage or I/O error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Sequence

EVIDENCE_CLASSES = {
    "MAPPED",
    "PARTIAL_SUBSTITUTE",
    "UNMAPPED",
    "BLOCKED_MISSING_TOOLING",
    "BLOCKED_MISSING_PREREQ",
    "DESTRUCTIVE_EXCLUDED",
    "WATCH",
}

BLOCKED_CLASSES = {"BLOCKED_MISSING_TOOLING", "BLOCKED_MISSING_PREREQ"}

PLACEHOLDER_PATTERNS = [
    (r"<[a-z][a-z0-9 _-]*>", "angle-bracket placeholder"),
    (r"\bTBD\b", "TBD placeholder"),
    (r"\bTODO\b", "TODO placeholder"),
    (r"\bFIXME\b", "FIXME placeholder"),
    (r"\?\?\?", "unresolved question marks"),
]

DESTRUCTIVE_PATTERNS = [
    (r"\bmake\s+deploy\b", "deploy target"),
    (r"\bmake\s+reset-db\b", "database reset target"),
    (r"\bdocker\s+compose\s+down\b", "container teardown"),
    (r"\bdrop\s+(database|table)\b", "SQL statement"),
    (r"\bgit\s+reset\s+--hard\b", "hard reset"),
    (r"\bgit\s+clean\s+-[a-z]*f", "forced clean"),
    (r"\brm\s+-rf\b", "recursive delete"),
    (r"\bdeploy\.sh\b", "deploy script (path form)"),
    (r"\./\.deploy\.sh\b", "deploy script"),
]

INTERACTIVE_PATTERNS = [
    (r"--watch\b", "watch flag"),
    (r"--ui\b", "interactive UI flag"),
    (r"\bnodemon\b", "dev reloader"),
    (r"\bnpm\s+start\b", "long-running server"),
]

SECRET_PATTERNS = [
    (r"(?i)password\s*[=:]\s*[^\s|,;`]{4,}", "inlined password value"),
    (r"(?i)api[_-]?key\s*[=:]\s*[^\s|,;`]{8,}", "inlined api key"),
    (r"(?i)secret\s*[=:]\s*[^\s|,;`]{6,}", "inlined secret value"),
    (r"(?i)token\s*[=:]\s*[^\s|,;`]{8,}", "inlined token"),
]

EVIDENCE_HINTS = re.compile(
    r"(?i)(package\.json|pyproject\.toml|Cargo\.toml|Makefile|justfile|go\.mod|pom\.xml|"
    r"build\.gradle|tox\.ini|noxfile|\.github/workflows|requirements|\.ya?ml|CI line|"
    r"script\s+[`'\"]?)|line\s+\d+"
)

EXIT_HINT = re.compile(r"(?i)(exit\s*(code\s*)?0|exit\s*code|expected\s*exit|non-?zero\s*=|fails\s*with)")

CWD_HINT = re.compile(r"(?i)(cwd|working[- ]dir(ectory)?|repo root|\./|packages/|src/|workspace)")

ABS_PATH = re.compile(r"(?<![\w/])(?:[A-Za-z]:\\|/home/|/Users/|/var/|/opt/)")

MATRIX_HEADING = re.compile(r"(?im)^#{1,4}\s*.*(verification\s+binding\s+matrix|binding\s+matrix)")
ROW_ID = re.compile(r"\b(O\d+|[A-Z]{2,}-\d+)\b")


@dataclass
class Finding:
    severity: str
    code: str
    message: str


def has_bom(raw: bytes) -> bool:
    return raw.startswith(b"\xef\xbb\xbf")


def read_target(path: Path) -> Optional[str]:
    try:
        raw = path.read_bytes()
    except OSError as exc:
        print(f"ERROR: cannot read {path}: {exc}", file=sys.stderr)
        return None
    if has_bom(raw):
        print(f"ERROR: {path} starts with a UTF-8 BOM; must be UTF-8 without BOM", file=sys.stderr)
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"ERROR: {path} is not valid UTF-8: {exc}", file=sys.stderr)
        return None


def split_rows(text: str) -> List[str]:
    rows: List[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        if re.fullmatch(r"\|?[\s:|-]+\|?", stripped):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if not cells or not any(cells):
            continue
        headerish = " ".join(cells).lower()
        if "obligation" in headerish and ("command" in headerish or "status" in headerish):
            continue
        rows.append(" | ".join(cells))
    return rows


def classify(row: str) -> str:
    upper = row.upper()
    for klass in EVIDENCE_CLASSES:
        if re.search(r"(?<![A-Z_])" + re.escape(klass) + r"(?![A-Z_])", upper):
            return klass
    return ""


def audit(text: str, name: str) -> List[Finding]:
    findings: List[Finding] = []

    for pat, label in PLACEHOLDER_PATTERNS:
        for m in re.finditer(pat, text):
            findings.append(Finding("BLOCKER", "PLACEHOLDER", f"{name}: {label} at {m.group(0)!r}"))

    if not MATRIX_HEADING.search(text):
        findings.append(
            Finding("BLOCKER", "NO_MATRIX", f"{name}: no 'Verification Binding Matrix' heading found")
        )

    rows = split_rows(text)
    if not rows:
        findings.append(Finding("BLOCKER", "EMPTY_MATRIX", f"{name}: matrix contains no obligation rows"))
        return findings

    seen_ids = set()
    for row in rows:
        label = row[:80]
        klass = classify(row)

        if not klass:
            findings.append(
                Finding("BLOCKER", "NO_STATUS", f"{name}: row lacks an evidence class: {label}")
            )
        elif klass == "UNMAPPED" and not EVIDENCE_HINTS.search(row):
            findings.append(
                Finding(
                    "BLOCKER",
                    "UNMAPPED_NO_CANDIDATES",
                    f"{name}: UNMAPPED row does not list candidate sources checked: {label}",
                )
            )

        for rid in ROW_ID.findall(row):
            if rid in seen_ids:
                findings.append(Finding("WARN", "DUP_ID", f"{name}: duplicate obligation id {rid}"))
            seen_ids.add(rid)

        if klass in ("MAPPED", "PARTIAL_SUBSTITUTE", "WATCH"):
            if not EVIDENCE_HINTS.search(row):
                findings.append(
                    Finding("BLOCKER", "NO_PROVENANCE", f"{name}: mapped row cites no project source: {label}")
                )
            if not EXIT_HINT.search(row):
                findings.append(
                    Finding("BLOCKER", "NO_EXIT", f"{name}: mapped row has no expect exit contract: {label}")
                )
            if not CWD_HINT.search(row):
                findings.append(
                    Finding("WARN", "NO_CWD", f"{name}: mapped row has no working directory: {label}")
                )
            if ABS_PATH.search(row):
                findings.append(
                    Finding("WARN", "ABS_PATH", f"{name}: absolute machine path in row: {label}")
                )

        for pat, dlabel in DESTRUCTIVE_PATTERNS:
            if re.search(pat, row, re.IGNORECASE) and klass != "DESTRUCTIVE_EXCLUDED":
                findings.append(
                    Finding(
                        "BLOCKER",
                        "DESTRUCTIVE_MAPPED",
                        f"{name}: destructive {dlabel} used as verification: {label}",
                    )
                )

        for pat, ilabel in INTERACTIVE_PATTERNS:
            if re.search(pat, row, re.IGNORECASE) and klass != "WATCH":
                findings.append(
                    Finding(
                        "BLOCKER",
                        "INTERACTIVE_AS_CHECK",
                        f"{name}: {ilabel} presented as a terminating check: {label}",
                    )
                )

        for pat, slabel in SECRET_PATTERNS:
            if re.search(pat, row):
                findings.append(Finding("BLOCKER", "SECRET_INLINE", f"{name}: {slabel}: {label}"))

        if re.search(r"\.\.\.$", row) or re.search(r"\.\.\.\s*\|", row):
            findings.append(Finding("BLOCKER", "PLACEHOLDER", f"{name}: trailing ellipsis in command: {label}"))

    lowered = text.lower()
    if not re.search(r"(?i)fast[- ]to[- ]slow|execution order|run order", text):
        findings.append(Finding("WARN", "NO_ORDER", f"{name}: no fast-to-slow execution order given"))
    if not re.search(r"(?i)\[(un)?verified-local-run\]", text):
        findings.append(Finding("WARN", "NO_RUN_TAG", f"{name}: no local-run evidence tag"))
    blocked = any(classify(row) in BLOCKED_CLASSES for row in rows)
    if blocked and not re.search(r"(?i)(prerequisite|missing tooling|missing prereq)", text):
        findings.append(
            Finding("WARN", "NO_PREREQ_SECTION", f"{name}: blocked rows present but no prerequisite section")
        )
    if "unmapped" in lowered and not re.search(r"(?i)partial[_ ]substitute", text):
        findings.append(
            Finding("INFO", "NO_SUBSTITUTE", f"{name}: UNMAPPED rows without a labelled partial substitute")
        )

    return findings


def render(findings: List[Finding], target: str, fmt: str) -> int:
    blockers = [f for f in findings if f.severity == "BLOCKER"]
    warnings = [f for f in findings if f.severity == "WARN"]
    status = "PASS" if not blockers else "FAIL"
    if fmt == "json":
        payload = {
            "target": target,
            "status": status,
            "blocker_count": len(blockers),
            "warning_count": len(warnings),
            "findings": [{"severity": f.severity, "code": f.code, "message": f.message} for f in findings],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(f"STATUS: {status} (blockers={len(blockers)}, warnings={len(warnings)})")
        for f in findings:
            print(f"  [{f.severity}] {f.code}: {f.message}")
    return 0 if status == "PASS" else 1


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a Verification Binding Matrix deliverable.")
    parser.add_argument("target", help="Path to the Markdown matrix deliverable")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--dry-run", action="store_true", help="Report only; never modify input")
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.is_file():
        print(f"ERROR: file not found: {target}", file=sys.stderr)
        return 2
    text = read_target(target)
    if text is None:
        return 2

    findings = audit(text, target.name)
    if args.dry_run:
        print("[dry-run] read-only audit; input untouched")
    return render(findings, str(target), args.format)


if __name__ == "__main__":
    sys.exit(main())
