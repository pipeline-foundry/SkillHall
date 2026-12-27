#!/usr/bin/env python3
"""audit_experiment_analysis.py

Deterministic, standard-library-only verifier for experiment
readout Markdown. Implements the blocker checks of
references/experiment-analysis-rubric.md.

Audits an experiment-analysis target (Markdown file or directory of
Markdown files) for:

  * missing SRM / sample-ratio check
  * missing randomization or assignment statement
  * missing predeclared primary metric
  * missing sample-size / power / MDE context
  * missing peeking / sequential testing guard
  * missing multiple-testing correction
  * missing exclusion handling
  * missing confidence interval / uncertainty interval
  * byte-level UTF-8 BOM
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_experiment_analysis.py <target.md> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
PRIMARY_METRIC_RE = re.compile(r"(?i)primary\s+metric")
PREDECLARED_RE = re.compile(r"(?i)(predeclared|pre-registered|pre-specified|preregistered|prespecified)")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(sample[-\s]*ratio|\bSRM\b)",
     "missing-srm-check",
     "no SRM / sample-ratio mismatch check against the planned split"),
    (r"(?i)(randomi|assignment)",
     "missing-randomization-assignment",
     "no randomization or assignment statement"),
    (r"(?i)(sample[-\s]*size|\bpower\b|minimum detectable|\bMDE\b)",
     "missing-sample-size-power",
     "no sample-size, power, or minimum detectable effect (MDE) context"),
    (r"(?i)(peeking|sequential|alpha[-\s]*spending|stopping rule)",
     "missing-peeking-sequential-guard",
     "no peeking / sequential testing guard (fixed horizon or stopping rule with alpha spending)"),
    (r"(?i)(multiple[-\s]*testing|Bonferroni|Holm|\bFDR\b|false discovery)",
     "missing-multiple-testing-correction",
     "no multiple-testing correction (Bonferroni, Holm, or FDR false discovery control)"),
    (r"(?i)exclusion",
     "missing-exclusion-handling",
     "no exclusion handling or intention-to-treat population statement"),
    (r"(?i)(confidence interval|uncertainty interval)",
     "missing-uncertainty-interval",
     "no confidence interval or uncertainty interval (p-value alone is not sufficient)"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    if has_bom:
        findings.append(_finding(
            filename, 1, "utf8-bom",
            "file starts with a UTF-8 BOM; rewrite as UTF-8 without BOM"))

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append({
                "file": filename,
                "line": lineno,
                "check": "placeholder",
                "detail": f"unresolved placeholder '{placeholder.group(0)}'",
                "blocker": True,
            })

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))

    if not (PRIMARY_METRIC_RE.search(text) and PREDECLARED_RE.search(text)):
        findings.append(_finding(
            filename, 1, "missing-predeclared-primary-metric",
            "no predeclared primary metric (primary metric plus predeclared / pre-registered / pre-specified wording required)"))
    return findings


def read_bytes(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def audit_bytes(data: bytes, filename: str) -> Optional[List[Dict]]:
    has_bom = data.startswith(b"\xef\xbb\xbf")
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None
    return audit_text(text, filename, has_bom=has_bom)


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown readout files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            data = read_bytes(full)
            if data is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file: {full}"))
                continue
            file_findings = audit_bytes(data, full)
            if file_findings is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file as UTF-8: {full}"))
                continue
            files_audited += 1
            findings.extend(file_findings)
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        data = read_bytes(path)
        if data is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file: {path}"))
            return findings, 0
        file_findings = audit_bytes(data, path)
        if file_findings is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file as UTF-8: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(file_findings)
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "EXPERIMENT ANALYSIS AUDIT - audit_experiment_analysis.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s)")
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_experiment_analysis.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": 0,
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_experiment_analysis.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f.get("blocker") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())