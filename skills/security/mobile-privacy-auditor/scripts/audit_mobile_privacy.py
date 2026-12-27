#!/usr/bin/env python3
"""audit_mobile_privacy.py

Deterministic, standard-library-only verifier for mobile privacy review reports in Markdown.
Implements the blocker checks of references/mobile-privacy-rubric.md.

Audits a target (Markdown, JSON, YAML, or text file, or a directory of them) for:

  * missing SDK inventory
  * missing consent timing / tracking permission
  * missing tracking disclosure
  * missing data minimization
  * missing permission-purpose mapping
  * missing user controls
  * missing data-flow inventory
  * forbidden claim that consent is not required
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte order mark

CLI: python audit_mobile_privacy.py <target> [--format {text,json}] [--dry-run]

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
AUDIT_SUFFIXES = (".md", ".json", ".yaml", ".yml", ".txt")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(SDK\s+inventory|third-party\s+SDKs?\b)",
     "missing-sdk-inventory",
     "no SDK inventory of third-party SDKs with versions and purposes"),
    (r"(?i)(consent\s+(?:timing|flow|gating|before)|tracking\s+permission|App\s+Tracking\s+Transparency|\bATT\b)",
     "missing-consent-timing",
     "no consent timing or tracking permission step described"),
    (r"(?i)(tracking\s+disclosure|privacy\s+label|data\s+safety|disclosed\s+in\s+(?:the\s+)?(?:privacy\s+label|data\s+safety))",
     "missing-tracking-disclosure",
     "no tracking disclosure mapped to privacy labels or data-safety responses"),
    (r"(?i)data\s+minimi[sz]ation",
     "missing-data-minimization",
     "no data-minimization statement per permission or data type"),
    (r"(?i)(permission[^\n]{0,80}purpose|purpose[^\n]{0,80}permission)",
     "missing-permission-purpose",
     "no permission-to-purpose mapping stated"),
    (r"(?i)(user\s+controls?|opt-out|account\s+deletion|consent\s+withdrawal)",
     "missing-user-controls",
     "no user controls (opt-out, withdrawal, deletion) mapped to data flows"),
    (r"(?i)(data-flow\s+inventory|data\s+flow\s+inventory|telemetry\s+inventory)",
     "missing-data-flow-inventory",
     "no data-flow or telemetry inventory with types, purposes, and sharing"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

FORBIDDEN_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(no\s+consent\s+(?:is\s+)?(?:needed|required|necessary)|collect\s+before\s+consent|consent\s+not\s+required)",
     "consent-not-required-claim",
     "collecting before consent, or claiming consent is not required, is a blocker"),
]
FORBIDDEN_RES = [(re.compile(p), check, detail) for p, check, detail in FORBIDDEN_CHECKS]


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

    for pattern, check, detail in FORBIDDEN_RES:
        for match in pattern.finditer(text):
            line_no = text.count("\n", 0, match.start()) + 1
            findings.append(_finding(filename, line_no, check, detail))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file"
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "invalid UTF-8"
    if has_bom:
        text = text.lstrip("\ufeff")
    return text, ("utf8-bom" if has_bom else None)


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(AUDIT_SUFFIXES))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no auditable files: {path}"))
            return findings, 0
        candidates = [os.path.join(path, name) for name in names]
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        candidates = [path]
    for full in candidates:
        if not os.path.isfile(full):
            continue
        text, error = read_text(full)
        if text is None:
            findings.append(_finding(full, 1, "unreadable-file",
                                     error or f"could not read file: {full}"))
            continue
        files_audited += 1
        if error == "utf8-bom":
            findings.append(_finding(full, 1, "utf8-bom",
                                     "file contains a UTF-8 byte order mark; save as UTF-8 without BOM"))
        findings.extend(audit_text(text, full))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "MOBILE PRIVACY AUDIT — audit_mobile_privacy.py",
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
        "tool": "audit_mobile_privacy.py",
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
    parser = argparse.ArgumentParser(prog="audit_mobile_privacy.py")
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
