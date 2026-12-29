#!/usr/bin/env python3
"""audit_mobile_onboarding.py

Deterministic, standard-library-only verifier for mobile onboarding spec
Markdown. Implements the blocker checks of
references/mobile-onboarding-rubric.md.

Audits an onboarding spec target (Markdown file or directory of Markdown
files) for:

  * missing single first value moment
  * missing permission-at-point-of-need timing
  * missing denied-permission path
  * missing optional skip path
  * missing empty state
  * missing error/offline retry state
  * missing completion signal
  * missing offline/resume/interruption scenario
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM

CLI: python audit_mobile_onboarding.py <target.md> [--format {text,json}] [--dry-run]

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

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(first[-\s]?value|early[-\s]value|first[-\s]valuable)",
     "missing-first-value-moment",
     "no single first value moment defined"),
    (r"(?i)(permission[\s\S]{0,160}point[-\s]of[-\s]need|point[-\s]of[-\s]need[\s\S]{0,160}permission|permission[\s\S]{0,120}(only when|when tapping|on tapping|deferred until))",
     "missing-permission-point-of-need",
     "no permission timing at point of need"),
    (r"(?i)((denied|denial|permission.{0,30}off|declined)[\s\S]{0,220}(settings|continue without|skip|fallback|choose from|manual)|settings[\s\S]{0,120}(denied|denial))",
     "missing-denied-permission-path",
     "no denied-permission path (settings fallback or manual alternative)"),
    (r"(?i)\bskip\b",
     "missing-skip-path",
     "no optional skip path to useful content"),
    (r"(?i)empty\s+state",
     "missing-empty-state",
     "no empty state for zero-data first run"),
    (r"(?i)((error|offline|failed|failure)[\s\S]{0,220}retry|retry[\s\S]{0,220}(error|offline|failed|failure))",
     "missing-error-retry-state",
     "no error/offline state with retry and preserved input"),
    (r"(?i)(completion\s+signal|completion\s+is\b|success\s+(is|when|means)|first\s+\w+\s+(saved|created|persisted|backed up))",
     "missing-completion-signal",
     "no explicit completion signal distinct from dismissal"),
    (r"(?i)(offline|airplane|resum\w*|interrupt\w*|kill(ed)?\s+(during|after)|later\s+(settings\s+)?grant|continue offline)",
     "missing-offline-resume-scenario",
     "no offline, interruption, or resume scenario specified"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    if text.startswith("\ufeff"):
        findings.append(_finding(filename, 1, "utf8-bom",
                                 "file starts with a UTF-8 BOM"))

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


def read_text(path: str) -> Optional[str]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown onboarding files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text = read_text(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        text = read_text(path)
        if text is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "MOBILE ONBOARDING AUDIT \u2014 audit_mobile_onboarding.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL \u2014 {len(blockers)} blocker(s)")
    else:
        lines.append("RESULT: PASS \u2014 no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} \u2014 {finding['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_mobile_onboarding.py",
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
    parser = argparse.ArgumentParser(prog="audit_mobile_onboarding.py")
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
