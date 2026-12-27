#!/usr/bin/env python3
"""audit_model_monitoring.py

Deterministic, standard-library-only verifier for deployed-model
monitoring-plan Markdown. Implements the blocker checks of
references/model-monitoring-rubric.md.

Audits a monitoring target (Markdown file or directory of Markdown files) for:

  * missing baseline / reference distribution
  * missing drift threshold (input, prediction, and label drift distinguished)
  * missing alert owner / on-call
  * missing latency / data-freshness SLA
  * missing delayed-label handling (provisional vs finalized cohorts)
  * missing slice coverage / minimum support
  * missing runbook / rollback / response procedure
  * prediction-derived accuracy claims
  * UTF-8 BOM and unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_model_monitoring.py <target.md> [--format {text,json}] [--dry-run]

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
PREDICTION_ACCURACY_RE = re.compile(
    r"(?i)\b(accuracy|precision|recall)\b[^.\n]{0,60}"
    r"\b(computed\s+from\s+predictions|from\s+predictions\s+alone|prediction-derived)\b"
)
UTF8_BOM = b"\xef\xbb\xbf"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(baseline\s+distribution|reference\s+window|reference\s+population)",
     "missing-baseline-distribution",
     "no baseline distribution, reference window, or reference population named"),
    (r"(?i)(drift\s+threshold|psi\s+threshold|drift\s+alert)",
     "missing-drift-threshold",
     "no drift threshold, PSI threshold, or drift alert defined"),
    (r"(?i)(alert\s+owner|on-call|\bowner\b)",
     "missing-alert-owner",
     "no alert owner or on-call named"),
    (r"(?i)(freshness|latency\s+sla|data-freshness|update\s+cadence\s+sla)",
     "missing-latency-freshness-sla",
     "no freshness or latency SLA (data-freshness / update cadence SLA) stated"),
    (r"(?i)(delayed\s+label|label\s+delay|finalized)",
     "missing-delayed-label-handling",
     "no delayed-label handling (provisional vs finalized cohorts) stated"),
    (r"(?i)(minimum\s+support|\bslice)",
     "missing-slice-minimum-support",
     "no slice coverage or minimum support stated"),
    (r"(?i)(runbook|rollback|response\s+procedure)",
     "missing-runbook-response",
     "no runbook, rollback, or response procedure stated"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    if has_bom:
        findings.append(_finding(filename, 1, "utf8-bom",
                                 "file starts with a UTF-8 byte order mark"))
    lines = text.split("\n")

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
        if PREDICTION_ACCURACY_RE.search(line):
            findings.append(_finding(
                filename, lineno, "prediction-derived-accuracy",
                "accuracy, precision, or recall claimed from predictions before labels arrive"))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_bytes(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown monitoring files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            raw = read_bytes(full)
            if raw is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file: {full}"))
                continue
            has_bom = raw.startswith(UTF8_BOM)
            try:
                text = raw.decode("utf-8-sig" if has_bom else "utf-8")
            except UnicodeDecodeError:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file as UTF-8: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        raw = read_bytes(path)
        if raw is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file: {path}"))
            return findings, 0
        has_bom = raw.startswith(UTF8_BOM)
        try:
            text = raw.decode("utf-8-sig" if has_bom else "utf-8")
        except UnicodeDecodeError:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file as UTF-8: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "MODEL MONITORING AUDIT — audit_model_monitoring.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL — {len(blockers)} blocker(s)")
    else:
        lines.append("RESULT: PASS — no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} — {finding['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_model_monitoring.py",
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
    parser = argparse.ArgumentParser(prog="audit_model_monitoring.py")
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