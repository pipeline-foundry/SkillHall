#!/usr/bin/env python3
"""audit_ui_architecture.py

Deterministic, standard-library-only verifier for UI architecture deliverable
specs. Implements the blocker checks of references/ui-architecture-rubric.md.

Audits a target (Markdown file or directory of Markdown files) for:

  * missing primary hierarchy / above-the-fold statement
  * missing design token contract (role -> light / dark / usage rule)
  * missing numeric viewport targets
  * overflow discussed without a containment rule
  * unresolved page-level horizontal overflow
  * ad-hoc color values outside a token role row
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte-order mark on the target

CLI: python audit_ui_architecture.py <target.md> [--format {text,json}] [--dry-run]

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

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
TOKEN_NAME_RE = re.compile(r"--[a-z][a-z0-9-]*")
VIEWPORT_RE = re.compile(r"\b\d{3,4}\s?px\b")
HIERARCHY_RE = re.compile(r"(?i)(above\s+the\s+fold|initial\s+viewport)")
OVERFLOW_RE = re.compile(r"(?i)overflow")
CONTAIN_RE = re.compile(r"(?i)(contain|wrapper|wrap|clip|scroll)")
PAGE_OVERFLOW_RE = re.compile(r"(?i)page[- ]level\s+(horizontal\s+)?overflow")
EVIDENCE_RE = re.compile(r"(?i)(verification\s+evidence|verification\s+check)")
PILL_RE = re.compile(r"(?i)\bpills?\b")
CHROME_HEIGHT_RE = re.compile(r"(?i)(?:sticky|persistent)[^|]{0,80}?(\d{2,4})\s?px")
MIN_TOKENS = 3
MIN_VIEWPORTS = 2
CHROME_BUDGET_PX = 120


def _finding(filename: str, line: int, check: str, detail: str, severity: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": severity,
        "blocker": severity == "BLOCKER",
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(_finding(filename, lineno, "placeholder",
                                     "unresolved placeholder '" + hit.group(0) + "'", "BLOCKER"))
        for hex_value in HEX_RE.findall(line):
            if not TOKEN_NAME_RE.search(line):
                findings.append(_finding(filename, lineno, "ad-hoc-color",
                                         "color " + hex_value + " used outside a token role row", "BLOCKER"))

    if not HIERARCHY_RE.search(text):
        findings.append(_finding(filename, 1, "missing-primary-hierarchy",
                                 "no above-the-fold or initial-viewport statement", "BLOCKER"))

    tokens = sorted(set(TOKEN_NAME_RE.findall(text)))
    if len(tokens) < MIN_TOKENS:
        findings.append(_finding(filename, 1, "missing-token-contract",
                                 "fewer than " + str(MIN_TOKENS) + " token roles declared (found " + str(len(tokens)) + ")",
                                 "BLOCKER"))

    viewports = sorted(set(VIEWPORT_RE.findall(text)))
    if len(viewports) < MIN_VIEWPORTS:
        findings.append(_finding(filename, 1, "missing-viewport-targets",
                                 "fewer than " + str(MIN_VIEWPORTS) + " numeric viewport targets (found "
                                 + str(len(viewports)) + ")", "BLOCKER"))

    if OVERFLOW_RE.search(text) and not CONTAIN_RE.search(text):
        findings.append(_finding(filename, 1, "missing-overflow-containment",
                                 "overflow discussed without a containment or scroll-wrapper rule", "BLOCKER"))

    for lineno, line in enumerate(lines, 1):
        if PAGE_OVERFLOW_RE.search(line) and not CONTAIN_RE.search(line):
            findings.append(_finding(filename, lineno, "uncontained-page-overflow",
                                     "page-level horizontal overflow left unresolved", "BLOCKER"))

    if not EVIDENCE_RE.search(text):
        findings.append(_finding(filename, 1, "missing-verification-evidence",
                                 "no verification evidence section", "WARN"))

    pill_lines = [n for n, ln in enumerate(lines, 1) if PILL_RE.search(ln)]
    if len(pill_lines) >= 3:
        findings.append(_finding(filename, pill_lines[0], "pill-soup-density",
                                 "pill badges referenced on " + str(len(pill_lines)) + " lines without grouping",
                                 "WARN"))

    for lineno, line in enumerate(lines, 1):
        hit = CHROME_HEIGHT_RE.search(line)
        if hit and int(hit.group(1)) >= CHROME_BUDGET_PX:
            findings.append(_finding(filename, lineno, "chrome-height-budget",
                                     "persistent chrome " + hit.group(1) + "px exceeds the "
                                     + str(CHROME_BUDGET_PX) + "px budget", "WARN"))
    return findings


def read_text(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    bom = raw.startswith(b"\xef\xbb\xbf")
    if bom:
        raw = raw[3:]
    try:
        return raw.decode("utf-8"), bom
    except UnicodeDecodeError:
        return None, bom


def audit_file(path: str) -> List[Dict]:
    findings: List[Dict] = []
    text, bom = read_text(path)
    if bom:
        findings.append(_finding(path, 1, "utf8-bom",
                                 "target carries a UTF-8 byte-order mark", "BLOCKER"))
    if text is None:
        findings.append(_finding(path, 1, "unreadable-file",
                                 "could not read target as UTF-8: " + path, "BLOCKER"))
        return findings
    findings.extend(audit_text(text, path))
    return findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    if os.path.isdir(path):
        names = sorted(n for n in os.listdir(path) if n.lower().endswith(".md"))
        if not names:
            return [_finding(path, 1, "no-auditable-files",
                             "directory contains no Markdown spec files: " + path, "BLOCKER")], 0
        findings: List[Dict] = []
        audited = 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            audited += 1
            findings.extend(audit_file(full))
        return findings, audited

    if not os.path.exists(path):
        return [_finding(path, 1, "target-missing", "target does not exist: " + path, "BLOCKER")], 0
    return audit_file(path), 1


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisory = [f for f in findings if not f["blocker"]]
    lines = [
        "UI ARCHITECTURE AUDIT - audit_ui_architecture.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
        "RESULT: " + ("FAIL" if blockers else "PASS") + " - blockers=" + str(len(blockers))
        + " advisories=" + str(len(advisory)),
        "",
    ]
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + finding["check"] + "] " + finding["file"] + ":"
                         + str(finding["line"]) + " - " + finding["detail"])
    if advisory:
        lines.append("Advisories:")
        for number, finding in enumerate(advisory, 1):
            lines.append("  " + str(number) + ". [" + finding["check"] + "] " + finding["file"] + ":"
                         + str(finding["line"]) + " - " + finding["detail"])
    if not findings:
        lines.append("No findings. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    payload = {
        "tool": "audit_ui_architecture.py",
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
    parser = argparse.ArgumentParser(prog="audit_ui_architecture.py")
    parser.add_argument("target")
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
