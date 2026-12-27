#!/usr/bin/env python3
"""audit_module_design.py

Deterministic, standard-library-only verifier for an individual module design
specification (Markdown). Implements the blocker checks of
references/module-design-rubric.md.

Audits a target spec (a Markdown file or a directory of Markdown files) for:

  * missing single responsibility
  * missing public API surface
  * missing public/internal boundary statement
  * missing state ownership and mutation rules
  * missing error contract
  * missing dependency injection statement
  * missing public-API test plan
  * leaked internal structure exposed through the public API
  * undocumented shared or global state coupling
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte order mark

CLI: python audit_module_design.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
2 = usage error. Read-only: never mutates the target. --dry-run is honoured as
a no-op because the audit never writes. Python 3.10+, stdlib imports only.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(single\s+responsibility|responsibility|responsible\s+for|single\s+purpose)",
     "missing-responsibility",
     "no single-sentence responsibility statement"),
    (r"(?i)(public\s+api|exported\s+(functions?|types?)|\binterface\b)",
     "missing-public-api",
     "no public API surface with inputs, outputs, errors, and invariants"),
    (r"(?i)(internal|private|encapsulat|implementation\s+detail)",
     "missing-internal-boundary",
     "no statement separating the public API from internal structure"),
    (r"(?i)(state\s+ownership|owns?\s+(the\s+)?state|mutation\s+boundar|mutat\w*\s+(state|only|is))",
     "missing-state-ownership",
     "no state ownership or mutation boundary statement"),
    (r"(?i)(\berrors?\b|\bexceptions?\b|\braise)",
     "missing-error-contract",
     "no error contract enumerating failure paths"),
    (r"(?i)(inject|injected|injection|test\s+doubles?)",
     "missing-dependency-injection",
     "no statement that dependencies are injected rather than constructed internally"),
    (r"(?i)(test\s+plan|unit\s+tests?|contract\s+tests?|\btests?\s+assert)",
     "missing-test-plan",
     "no test plan for the public API"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

LEAK_PATTERNS: List[Tuple[str, str, str]] = [
    (r"(?i)exposes?\s+(its\s+|the\s+)?internal",
     "leaked-internal-structure",
     "public API exposes an internal structure directly"),
    (r"(?i)returns?\s+(the\s+)?(internal|raw)\s+(cache|connection|map|dictionary|handle)",
     "leaked-internal-structure",
     "public API returns a raw internal handle"),
    (r"(?i)\bglobal\s+state\b",
     "undocumented-shared-state",
     "module depends on global or shared state without documented ownership"),
]
LEAK_RES = [(re.compile(p), check, detail) for p, check, detail in LEAK_PATTERNS]

# A negated clause ("no reads of global state", "never touches global state") documents the
# absence of coupling and must not be reported as a violation.
NEGATION_RE = re.compile(r"(?i)\b(no|not|never|none|without|neither)\b")

ADVISORY_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(invariant)", "missing-invariants", "no invariants stated for the public API"),
    (r"(?i)(edge\s+cases?|invalid\s+inputs?)", "missing-edge-cases", "no documented edge cases or invalid inputs"),
    (r"(?i)(refactor|migration\s+step|reversible)", "missing-refactor-plan", "no reversible refactor or migration plan"),
]
ADVISORY_RES = [(re.compile(p), check, detail) for p, check, detail in ADVISORY_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": blocker}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    for lineno, line in enumerate(text.split("\n"), 1):
        match = PLACEHOLDER_RE.search(line)
        if match:
            findings.append(_finding(filename, lineno, "placeholder",
                                     f"unresolved placeholder '{match.group(0)}'", True))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, True))

    for pattern, check, detail in LEAK_RES:
        for lineno, line in enumerate(text.split("\n"), 1):
            if not pattern.search(line):
                continue
            if NEGATION_RE.search(line):
                continue
            findings.append(_finding(filename, lineno, check, detail, True))
            break

    for pattern, check, detail in ADVISORY_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, False))
    return findings


def audit_path(target: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    path = Path(target)

    if path.is_dir():
        names = sorted(p for p in path.iterdir() if p.is_file() and p.suffix.lower() == ".md")
        if not names:
            findings.append(_finding(target, 1, "no-auditable-files",
                                     f"directory contains no Markdown spec files: {target}", True))
            return findings, 0
        for item in names:
            raw = item.read_bytes()
            if raw.startswith(b"\xef\xbb\xbf"):
                findings.append(_finding(str(item), 1, "utf8-bom",
                                         "specification begins with a UTF-8 byte order mark", True))
                raw = raw[3:]
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:
                findings.append(_finding(str(item), 1, "invalid-utf8",
                                         "specification is not valid UTF-8", True))
                continue
            files_audited += 1
            findings.extend(audit_text(text, str(item)))
        return findings, files_audited

    if not path.exists():
        findings.append(_finding(target, 1, "target-missing",
                                 f"target does not exist: {target}", True))
        return findings, 0

    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(_finding(target, 1, "utf8-bom",
                                 "specification begins with a UTF-8 byte order mark", True))
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(_finding(target, 1, "invalid-utf8",
                                 "specification is not valid UTF-8", True))
        return findings, 0
    files_audited = 1
    findings.extend(audit_text(text, target))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisories = [f for f in findings if not f["blocker"]]
    lines = [
        "MODULE DESIGN AUDIT - audit_module_design.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s), {len(advisories)} advisory item(s)")
    else:
        lines.append(f"RESULT: PASS - no blockers found ({len(advisories)} advisory item(s))")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}"
            )
    if advisories:
        lines.append("")
        lines.append("Advisories:")
        for number, finding in enumerate(advisories, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}"
            )
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    payload = {
        "tool": "audit_module_design.py",
        "target": str(Path(target).resolve()),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_module_design.py")
    parser.add_argument("target", help="module design specification (Markdown file or directory)")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
