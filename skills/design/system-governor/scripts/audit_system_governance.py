#!/usr/bin/env python3
"""audit_system_governance.py

Deterministic, standard-library-only verifier for design system governance
specifications. Implements the BLOCKER/WARN checks of
references/system-governance-rubric.md.

Audits a governance target (Markdown file or directory of Markdown files) for:

  * missing component/token inventory or named owner
  * incomplete lifecycle states or missing entry/exit criteria
  * missing variant axes or acceptance of unsupported combinations
  * incomplete per-item documentation requirements
  * missing proposal/impact-review/release-note change process
  * missing concrete deprecation window
  * incomplete migration checks (consumer search, hard-coded values,
    visual and accessibility review)
  * exceptions without an owner or concrete expiry
  * UTF-8 BOM and unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_system_governance.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, no network.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

BOM_CHAR = "\ufeff"
PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
DURATION_OR_DATE_RE = re.compile(
    r"\b\d+\s*(?:days?|weeks?|months?|sprints?)\b|\b20\d{2}-\d{2}-\d{2}\b"
)
LIFECYCLE_STATES = ("proposed", "beta", "stable", "deprecated", "removed")

# Single-pattern BLOCKER checks: (compiled regex, check id, detail)
REQUIRED_CHECKS: List[Tuple[re.Pattern, str, str]] = [
    (
        re.compile(r"(?i)(component\s+and\s+token\s+inventory|inventory\s+of\s+components\s+and\s+tokens|lifecycle\s+matrix)"),
        "missing-inventory",
        "no component and token inventory or lifecycle matrix",
    ),
    (
        re.compile(r"(?i)(named\s+owner|assigned\s+owner|owner\s*:|owner\s+per\s+(?:component|token|item)|each\s+(?:component|token)\s+has\s+an?\s+owner)"),
        "missing-owner",
        "no named owner assigned per component or token",
    ),
    (
        re.compile(r"(?i)(entry\s+criteria|exit\s+criteria|entry\s+and\s+exit\s+criteria)"),
        "missing-entry-exit-criteria",
        "no entry and exit criteria for lifecycle transitions",
    ),
    (
        re.compile(r"(?i)(variant\s+axes|supported\s+variants?|variant\s+matrix)"),
        "missing-variant-axes",
        "no supported variant axes or allowed combination matrix",
    ),
    (
        re.compile(
            r"(?i)(?:reject|prohibit|forbid|disallow|do\s+not\s+allow)[^\n]{0,120}"
            r"(?:unsupported|one-off|bespoke|arbitrary|combination|variant)"
            r"|(?:unsupported|one-off|bespoke|arbitrary|combination)[^\n]{0,120}"
            r"(?:reject|prohibit|forbid|disallow)"
        ),
        "missing-unsupported-rejection",
        "no explicit rejection of unsupported combinations or one-off variants",
    ),
    (
        re.compile(r"(?i)(proposal|change\s+request).{0,120}(impact\s+review|review)"),
        "missing-change-process",
        "no proposal and impact-review change process",
    ),
    (
        re.compile(r"(?im)^.*deprecation\s+window.*$"),
        "missing-deprecation-window",
        "no deprecation window stated",
    ),
    (
        re.compile(r"(?i)(consumer\s+search|search\s+for\s+deprecated\s+names?|consumer\s+inventory)"),
        "missing-consumer-search",
        "no consumer search for deprecated names",
    ),
    (
        re.compile(r"(?i)(hard[- ]?coded\s+(?:values?|spacing|colors?|px|tokens?)|scan\s+for\s+hard[- ]?coded)"),
        "missing-hardcoded-value-check",
        "no check for hard-coded literal values",
    ),
    (
        re.compile(r"(?i)(release\s+note|changelog|version\s+note)"),
        "missing-release-note",
        "no release note or changelog requirement",
    ),
]

# Multi-element BLOCKER checks: (check id, detail prefix, [(label, pattern), ...])
REQUIRED_GROUPS: List[Tuple[str, str, List[Tuple[str, re.Pattern]]]] = [
    (
        "missing-documentation-requirements",
        "missing required documentation elements",
        [
            ("purpose", re.compile(r"(?i)\bpurpose\b|\btoken\s+intent\b")),
            ("anatomy or props", re.compile(r"(?i)\banatomy\b|\bprops\b|\btoken\s+intent\b")),
            ("states", re.compile(r"(?i)\bstates\b")),
            ("do/don't guidance", re.compile(r"(?i)do\s*[/&]\s*don't|do\s+and\s+don't|dos?\s+and\s+don'ts?" )),
            ("accessibility behavior", re.compile(r"(?i)\baccessibility\b|\bkeyboard\b|\bscreen[- ]reader\b")),
            ("changelog", re.compile(r"(?i)\bchangelog\b")),
        ],
    ),
    (
        "missing-migration-review",
        "missing migration review elements",
        [
            ("visual review", re.compile(r"(?i)visual\s+(?:review|regression|check|inspection)|review\s+visual")),
            ("accessibility review", re.compile(r"(?i)(?:accessibility|a11y)\s+(?:review|check)|(?:keyboard|screen[- ]reader)\s+(?:review|check)")),
        ],
    ),
]


def _finding(filename: str, line: int, check: str, severity: str, detail: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "severity": severity,
        "detail": detail,
        "blocker": severity == "BLOCKER",
    }


def _find_line(text: str, pattern: re.Pattern) -> int:
    match = pattern.search(text)
    if match is None:
        return 1
    return text.count("\n", 0, match.start()) + 1


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    if BOM_CHAR in text:
        findings.append(
            _finding(filename, 1, "utf8-bom", "BLOCKER", "UTF-8 BOM present; file must be UTF-8 without BOM")
        )

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append(
                _finding(
                    filename,
                    lineno,
                    "placeholder",
                    "BLOCKER",
                    f"unresolved placeholder '{placeholder.group(0)}'",
                )
            )

    states_found = {
        state for state in LIFECYCLE_STATES if re.search(r"(?i)\b" + state + r"\b", text)
    }
    if len(states_found) < 4:
        findings.append(
            _finding(
                filename,
                1,
                "missing-lifecycle-states",
                "BLOCKER",
                f"lifecycle states incomplete; found {sorted(states_found)}, expected at least 4 of {list(LIFECYCLE_STATES)}",
            )
        )

    for pattern, check, detail in REQUIRED_CHECKS:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, "BLOCKER", detail))

    # A deprecation window must include a concrete duration or date.
    dep_lines = [line for line in lines if re.search(r"(?i)deprecation\s+window", line)]
    if dep_lines and not any(DURATION_OR_DATE_RE.search(line) for line in dep_lines):
        findings.append(
            _finding(
                filename,
                1,
                "deprecation-window-not-concrete",
                "BLOCKER",
                "deprecation window lacks a concrete duration (e.g. 90 days) or date",
            )
        )

    for check, prefix, items in REQUIRED_GROUPS:
        missing = [label for label, pattern in items if not pattern.search(text)]
        if missing:
            findings.append(
                _finding(filename, 1, check, "BLOCKER", f"{prefix}: {', '.join(missing)}")
            )

    # Exceptions must carry both an owner and a concrete expiry.
    exception_lines = [
        (lineno, line)
        for lineno, line in enumerate(lines, 1)
        if re.search(r"(?i)\bexceptions?\b", line)
    ]
    if exception_lines:
        if not any(re.search(r"(?i)\bowner\b", line) for _, line in exception_lines):
            findings.append(
                _finding(filename, 1, "missing-exception-owner", "BLOCKER", "exception has no named owner")
            )
        if not any(
            re.search(r"(?i)(expir|expires|expiration)", line) and DURATION_OR_DATE_RE.search(line)
            for _, line in exception_lines
        ):
            findings.append(
                _finding(
                    filename,
                    1,
                    "missing-exception-expiry",
                    "BLOCKER",
                    "exception lacks a concrete expiry date or duration",
                )
            )

    # Non-blocking severity classes from the rubric.
    if re.search(r"(?i)(adoption\s+unknown|usage\s+unknown|telemetry\s+unavailable|no\s+telemetry)", text):
        if not re.search(r"(?i)\bprovisional\b", text):
            findings.append(
                _finding(
                    filename,
                    1,
                    "unverified-adoption-not-marked-provisional",
                    "WARN",
                    "adoption unknown but migration completeness is not marked provisional",
                )
            )

    if not re.search(r"(?i)(only\s+after|until|do\s+not\s+remove|never\s+remove|must\s+remain)", text):
        findings.append(
            _finding(
                filename,
                1,
                "removal-gate-unstated",
                "WARN",
                "no conditional removal gate (e.g. clean consumer search before removal)",
            )
        )

    if not re.search(r"(?i)\b(sample|sampled|representative\s+usage|consumer\s+notes?)\b", text):
        findings.append(
            _finding(
                filename,
                1,
                "no-sampled-consumer-evidence",
                "INFO",
                "no sampled repositories or consumer notes named as adoption evidence",
            )
        )

    return findings


def read_text(path: str) -> Optional[str]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError):
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(
                _finding(path, 1, "no-auditable-files", "BLOCKER", f"directory contains no Markdown specs: {path}")
            )
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text = read_text(full)
            if text is None:
                findings.append(
                    _finding(full, 1, "unreadable-file", "BLOCKER", f"could not read UTF-8 file: {full}")
                )
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing", "BLOCKER", f"target does not exist: {path}"))
            return findings, 0
        text = read_text(path)
        if text is None:
            findings.append(
                _finding(path, 1, "unreadable-file", "BLOCKER", f"could not read UTF-8 file: {path}")
            )
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    infos = [f for f in findings if f["severity"] == "INFO"]
    lines = [
        "DESIGN SYSTEM GOVERNANCE AUDIT — audit_system_governance.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        f"Files audited: {files_audited}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL — {len(blockers)} blocker(s)")
    else:
        lines.append("RESULT: PASS — no blockers found")
    lines.append(f"Blockers: {len(blockers)} | Warnings: {len(warnings)} | Info: {len(infos)}")
    lines.append("")
    for severity, group in (("Blockers", blockers), ("Warnings", warnings), ("Info", infos)):
        if not group:
            continue
        lines.append(f"{severity}:")
        for number, finding in enumerate(group, 1):
            lines.append(
                f"  {number}. [{severity}][{finding['check']}] {finding['file']}:{finding['line']} — {finding['detail']}"
            )
        lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = sum(1 for f in findings if f["severity"] == "BLOCKER")
    warnings = sum(1 for f in findings if f["severity"] == "WARN")
    infos = sum(1 for f in findings if f["severity"] == "INFO")
    payload = {
        "tool": "audit_system_governance.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": blockers,
        "warnings": warnings,
        "info": infos,
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_system_governance.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run, files_audited))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
