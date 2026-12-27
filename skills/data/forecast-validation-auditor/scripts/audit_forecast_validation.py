#!/usr/bin/env python3
"""audit_forecast_validation.py

Deterministic, standard-library-only verifier for forecast and backtest
validation briefs in Markdown. Implements the blocker checks of
references/forecast-validation-rubric.md.

Audits a target (Markdown file or directory of Markdown files) for:

  * missing point-in-time / leakage guard (as-of data, forecast origin)
  * missing forecast horizon
  * missing backtest window or rolling-origin design
  * missing naive or persistence baseline forecast
  * missing error metric specification (MAE, RMSE, MAPE, sMAPE)
  * missing temporal (out-of-sample) holdout
  * missing prediction interval or quantile uncertainty
  * missing data vintage / revision handling
  * UTF-8 BOM at the start of the file
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_forecast_validation.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. Python 3.10+, no network.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
UTF8_BOM = b"\xef\xbb\xbf"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(point\s*-\s*in\s*-\s*time|as\s*-\s*of|as\s+known|no\s+future|forecast\s+origin)",
     "missing-leakage-guard",
     "no point-in-time/as-of leakage guard or forecast origin statement"),
    (r"(?i)\bhorizon\b",
     "missing-horizon",
     "no forecast horizon stated"),
    (r"(?i)(backtest\s+window|rolling\s*-\s*origin|walk\s*-\s*forward|evaluation\s+window)",
     "missing-backtest-window",
     "no backtest window, rolling-origin, or walk-forward specification"),
    (r"(?i)(naive|persistence\s+forecast|baseline\s+forecast)",
     "missing-naive-baseline",
     "no naive, persistence, or baseline forecast for comparison"),
    (r"(?i)(\bsMAPE\b|\bMAE\b|\bRMSE\b|\bMAPE\b|error\s+metric)",
     "missing-metric-spec",
     "no error metric (MAE, RMSE, MAPE, sMAPE) specified"),
    (r"(?i)(out\s*-\s*of\s*-\s*sample|holdout|temporal\s+split)",
     "missing-temporal-holdout",
     "no out-of-sample temporal holdout or temporal split"),
    (r"(?i)(prediction\s+interval|confidence\s+interval|quantile)",
     "missing-uncertainty-interval",
     "no prediction interval, confidence interval, or quantile uncertainty stated"),
    (r"(?i)(vintage|revision)",
     "missing-vintage-handling",
     "no data vintage or revision handling stated"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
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

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def audit_bytes(raw: bytes, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    if raw.startswith(UTF8_BOM):
        findings.append(_finding(filename, 1, "utf8-bom",
                                 "UTF-8 BOM present; file must be UTF-8 without BOM"))
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        findings.append(_finding(filename, 1, "unreadable-file",
                                 f"could not decode file as UTF-8: {filename}"))
        return findings
    findings.extend(audit_text(text, filename))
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
                                     f"directory contains no Markdown forecast files: {path}"))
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
            files_audited += 1
            findings.extend(audit_bytes(raw, full))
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
        files_audited = 1
        findings.extend(audit_bytes(raw, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "FORECAST VALIDATION AUDIT — audit_forecast_validation.py",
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
        "tool": "audit_forecast_validation.py",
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
    parser = argparse.ArgumentParser(prog="audit_forecast_validation.py")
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
