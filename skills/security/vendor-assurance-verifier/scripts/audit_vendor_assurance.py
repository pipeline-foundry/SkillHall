#!/usr/bin/env python3
"""audit_vendor_assurance.py

Deterministic, stdlib-only verifier for vendor assurance verification packets.
Implements the BLOCKER and WARN checks of references/vendor-assurance-rubric.md:
UTF-8 BOM, unresolved placeholders, missing SOC 2 / ISO 27001 scope, missing
expiry date, missing subprocessor list, missing breach notification SLA, and
stale coverage without a bridge letter.

CLI: python audit_vendor_assurance.py <target> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error. Read-only; Python 3.10+, no network.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
ATTESTATION_RE = re.compile(r"(?i)\b(SOC\s*2\s*(?:Type\s*[IV]+)?|ISO\s*/?\s*IEC\s*27001|ISO\s*27001)\b")
SCOPE_RE = re.compile(r"(?i)\bscope\b[^\n]*(?:service|product|system|platform|environment)|"
                      r"\b(?:service|product|system|platform)\b[^\n]*\bscope\b")
EXPIRY_RE = re.compile(
    r"(?i)(?:expir(?:y|es|ation)|valid\s+until|period\s+end|certificate\s+end)\s*[:=]\s*(\d{4}-\d{2}-\d{2})"
)
REPORT_DATE_RE = re.compile(r"(?i)(?:report[- ]date|as[- ]of|assessment[- ]date)\s*[:=]\s*(\d{4}-\d{2}-\d{2})")
SUBPROCESSOR_RE = re.compile(r"(?i)\bsubprocessors?\b")
BREACH_SLA_RE = re.compile(
    r"(?i)\bbreach\b[^\n]*(?:\b(?:\d+|[a-z]+)\s*(?:hours?|days?)\b|\bSLA\b)|"
    r"\b(?:\d+|[a-z]+)\s*(?:hours?|days?)\b[^\n]*\bbreach\b"
)
BRIDGE_RE = re.compile(r"(?i)\bbridge\s+letter\b")
AUDITABLE_EXT = (".md", ".json", ".txt")
MAX_STALE_DAYS = 365


def finding(filename: str, line: int, check: str, detail: str,
            severity: str = "BLOCKER") -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "severity": severity, "blocker": severity == "BLOCKER"}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    for lineno, line in enumerate(text.split("\n"), 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(finding(filename, lineno, "placeholder",
                                    f"unresolved placeholder '{placeholder.group(0)}'"))

    if not ATTESTATION_RE.search(text):
        findings.append(finding(filename, 1, "missing-soc2-iso",
                                "no named SOC 2 or ISO 27001 attestation/certificate"))
    if not SCOPE_RE.search(text):
        findings.append(finding(filename, 1, "missing-assurance-scope",
                                "no explicit system/service scope tied to the attestation"))
    expiry_matches = list(EXPIRY_RE.finditer(text))
    if not expiry_matches:
        findings.append(finding(filename, 1, "missing-expiry-date",
                                "no certificate expiry or SOC 2 period-end date"))
    if not SUBPROCESSOR_RE.search(text):
        findings.append(finding(filename, 1, "missing-subprocessor-list",
                                "no subprocessor list or explicit no-subprocessor statement"))
    if not BREACH_SLA_RE.search(text):
        findings.append(finding(filename, 1, "missing-breach-sla",
                                "no breach notification SLA in hours/days"))

    report_dates = []
    for match in REPORT_DATE_RE.finditer(text):
        try:
            report_dates.append(datetime.date.fromisoformat(match.group(1)))
        except ValueError:
            continue
    reference_date = max(report_dates) if report_dates else None
    if expiry_matches and reference_date is None:
        findings.append(finding(filename, 1, "missing-report-date",
                                "assurance period end is stated but no report/as-of date to judge freshness"))
    for match in expiry_matches:
        try:
            expiry = datetime.date.fromisoformat(match.group(1))
        except ValueError:
            findings.append(finding(filename, 1, "invalid-expiry-date",
                                    "malformed expiry date (expected YYYY-MM-DD)"))
            continue
        if reference_date is not None and (reference_date - expiry).days > MAX_STALE_DAYS:
            if not BRIDGE_RE.search(text):
                findings.append(finding(filename, 1, "stale-coverage",
                                        "expiry/period end exceeds 12 months before report date with no bridge letter"))
    return findings


def read_text(path: str) -> Optional[Tuple[bytes, str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        return raw, raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    if os.path.isdir(path):
        files = [os.path.join(path, name) for name in sorted(os.listdir(path))
                 if name.lower().endswith(AUDITABLE_EXT) and os.path.isfile(os.path.join(path, name))]
        if not files:
            return [finding(path, 1, "no-auditable-files",
                            "directory contains no assurance verification files")], 0
    else:
        if not os.path.exists(path):
            return [finding(path, 1, "target-missing", f"target does not exist: {path}")], 0
        files = [path]

    count = 0
    for full in files:
        payload = read_text(full)
        if payload is None:
            findings.append(finding(full, 1, "unreadable-file", f"could not read UTF-8 file: {full}"))
            continue
        count += 1
        raw, text = payload
        if raw.startswith(b"\xef\xbb\xbf"):
            findings.append(finding(full, 1, "utf8-bom", "file starts with UTF-8 BOM (EF BB BF)"))
        findings.extend(audit_text(text, full))
    return findings, count


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisories = [f for f in findings if not f["blocker"]]
    lines = ["VENDOR ASSURANCE AUDIT — audit_vendor_assurance.py",
             f"Target: {target}", f"Dry run: {dry_run}", ""]
    lines.append(f"RESULT: FAIL — {len(blockers)} blocker(s)" if blockers
                 else "RESULT: PASS — no blockers found")
    lines.append("")
    for label, items in (("Blockers", blockers), ("Advisories", advisories)):
        if items:
            lines.append(f"{label}:")
            for n, item in enumerate(items, 1):
                lines.append(f"  {n}. [{item['check']}] {item['file']}:{item['line']} — {item['detail']}")
            lines.append("")
    if not blockers:
        lines.append("No blockers found. PASS.")
    return "\n".join(lines) + "\n"


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    return json.dumps({
        "tool": "audit_vendor_assurance.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_vendor_assurance.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    findings, count = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, count))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
