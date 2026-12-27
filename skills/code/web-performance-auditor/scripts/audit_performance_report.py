#!/usr/bin/env python3
"""audit_performance_report.py

Deterministic, standard-library-only verifier for a web performance
deliverable report. Implements the blocker checks of
references/web-performance-audit-rubric.md.

Audits a report target (Markdown file or directory of Markdown files) for:

  * missing field (real user) evidence statement
  * missing lab trace or waterfall evidence statement
  * missing percentile or population statistic
  * missing device class / segment definition
  * LCP, INP, or CLS named without a numeric budget
  * missing prioritised remediation list
  * missing before/after verification plan
  * unsupported guarantee claims
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM or undecodable input

CLI: python audit_performance_report.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is a no-op because the audit
never writes. Python 3.10+, stdlib imports only, no network.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?")
GUARANTEE_RE = re.compile(r"(?i)\b(guarantee|guaranteed|guarantees)\b")
BOM_BYTES = b"\xef\xbb\xbf"

CORE_METRICS: Tuple[str, ...] = ("lcp", "inp", "cls")
OPTIONAL_METRICS: Tuple[str, ...] = ("ttfb",)

SECTION_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)\bfield\b|\brum\b|\breal user\b",
     "missing-field-evidence",
     "no field (real user / RUM) evidence statement"),
    (r"(?i)\blab\b|\btrace\b|\bwaterfall\b",
     "missing-lab-evidence",
     "no lab trace, waterfall, or lab-run evidence statement"),
    (r"(?i)\bp50\b|\bp75\b|\bp95\b|\bpercentile\b|\bmedian\b",
     "missing-percentile",
     "no percentile or population statistic named"),
    (r"(?i)\bmobile\b|\bdesktop\b|\btablet\b|\bdevice class\b",
     "missing-device-segment",
     "no device class or segment definition"),
    (r"(?i)\bprioriti[sz]",
     "missing-prioritization",
     "no prioritised remediation ordering"),
    (r"(?i)\bremediat|\bfix(es)?\b",
     "missing-remediation",
     "no remediation items proposed"),
    (r"(?i)\bre-?measure|\bverif(y|ication)\b|\bregression\b",
     "missing-verification-plan",
     "no before/after verification or regression plan"),
]
SECTION_RES = [(re.compile(p), check, detail) for p, check, detail in SECTION_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "blocker": blocker,
        "severity": "BLOCKER" if blocker else "INFO",
    }


def _metric_budget_findings(lines: List[str], filename: str) -> List[Dict]:
    findings: List[Dict] = []
    for metric in CORE_METRICS + OPTIONAL_METRICS:
        pattern = re.compile(r"(?i)\b" + metric + r"\b")
        hits = [index for index, line in enumerate(lines) if pattern.search(line)]
        required = metric in CORE_METRICS
        if not hits:
            if required:
                findings.append(
                    _finding(filename, 1, "missing-metric-" + metric,
                             "metric " + metric.upper() + " is not defined in the report")
                )
            continue
        for index in hits:
            window = " ".join(lines[max(0, index - 1): index + 2])
            if NUMBER_RE.search(window):
                continue
            if required:
                findings.append(
                    _finding(filename, index + 1, "unbudgeted-metric-" + metric,
                             "metric " + metric.upper() + " named without a numeric budget")
                )
            else:
                findings.append(
                    _finding(filename, index + 1, "unbudgeted-metric-" + metric,
                             "optional metric " + metric.upper() + " named without a number",
                             blocker=False)
                )
            break
    return findings


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(
                _finding(filename, lineno, "placeholder",
                         "unresolved placeholder '" + placeholder.group(0) + "'")
            )
        claim = GUARANTEE_RE.search(line)
        if claim:
            findings.append(
                _finding(filename, lineno, "unsupported-guarantee-claim",
                         "guarantee claim '" + claim.group(0) + "' without re-measurement")
            )

    for pattern, check, detail in SECTION_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))

    findings.extend(_metric_budget_findings(lines, filename))
    return findings


def read_text(path: Path) -> Optional[str]:
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    if raw.startswith(BOM_BYTES):
        raw = raw[len(BOM_BYTES):]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def audit_path(target: Path) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0

    if not target.exists():
        findings.append(_finding(str(target), 1, "target-missing",
                                 "target does not exist: " + str(target)))
        return findings, 0

    if target.is_dir():
        names = sorted(
            item for item in target.iterdir()
            if item.is_file() and item.suffix.lower() == ".md"
        )
        if not names:
            findings.append(_finding(str(target), 1, "no-auditable-files",
                                     "directory contains no Markdown report files"))
            return findings, 0
        candidates = names
    else:
        candidates = [target]

    for item in candidates:
        raw = None
        try:
            raw = item.read_bytes()
        except OSError:
            findings.append(_finding(str(item), 1, "unreadable-file",
                                     "could not read file: " + str(item)))
            continue
        if raw.startswith(BOM_BYTES):
            findings.append(_finding(str(item), 1, "utf8-bom",
                                     "file starts with a UTF-8 BOM; must be BOM-free"))
        text = read_text(item)
        if text is None:
            findings.append(_finding(str(item), 1, "unreadable-file",
                                     "file is not valid UTF-8: " + str(item)))
            continue
        files_audited += 1
        findings.extend(audit_text(text, str(item)))

    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    advisories = [f for f in findings if not f.get("blocker")]
    lines = [
        "WEB PERFORMANCE REPORT AUDIT - audit_performance_report.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  " + str(number) + ". [" + finding["check"] + "] "
                + finding["file"] + ":" + str(finding.get("line", 1))
                + " - " + finding["detail"]
            )
    if advisories:
        lines.append("")
        lines.append("Advisories:")
        for number, finding in enumerate(advisories, 1):
            lines.append(
                "  " + str(number) + ". [" + finding["check"] + "] "
                + finding["file"] + ":" + str(finding.get("line", 1))
                + " - " + finding["detail"]
            )
    if not blockers:
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_performance_report.py",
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
    parser = argparse.ArgumentParser(prog="audit_performance_report.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(Path(args.target))
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f.get("blocker") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())