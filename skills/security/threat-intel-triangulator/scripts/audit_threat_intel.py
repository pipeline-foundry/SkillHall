#!/usr/bin/env python3
"""audit_threat_intel.py

Deterministic, stdlib-only verifier for threat-intelligence triangulation
reports. Implements the BLOCKER and WARN checks of
references/threat-intel-rubric.md: UTF-8 BOM, unresolved placeholders,
single-source uncorroborated claims, missing confidence/TLP rating, missing
IOC first-seen/last-seen timestamps, and stale IOCs older than 90 days
relative to the report date in the same document.

CLI: python audit_threat_intel.py <target> [--format {text,json}] [--dry-run]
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
URL_RE = re.compile(r"https?://([A-Za-z0-9.-]+)")
DATE_RE = re.compile(r"(?i)(?:report[- ]date|published|as[- ]of)\s*[:=]\s*(\d{4}-\d{2}-\d{2})")
FIRST_SEEN_RE = re.compile(r"(?i)first[- ]seen\s*[:=]\s*(\d{4}-\d{2}-\d{2})")
LAST_SEEN_RE = re.compile(r"(?i)last[- ]seen\s*[:=]\s*(\d{4}-\d{2}-\d{2})")
IOC_RE = re.compile(
    r"(?i)(?:\b[a-f0-9]{64}\b|\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}"
    r"(?:25[0-5]|2[0-4]\d|1?\d?\d)\b|\b(?:[a-z0-9-]+\.)+(?:com|net|org|io|ru|cn)\b)"
)
CONFIDENCE_RE = re.compile(
    r"(?i)(high|moderate|low)\s+confidence|\bSUPPORTED_CONSENSUS\b|"
    r"\bSINGLE_SOURCE_CLAIM\b|\bCONTESTED\b"
)
TLP_RE = re.compile(r"(?i)\bTLP\s*[:=]\s*(CLEAR|WHITE|GREEN|AMBER|RED)\b")
CORROBORATION_RE = re.compile(
    r"(?i)(independent|corroborat|second\s+source|two\s+(?:independent\s+)?sources|"
    r"first[- ]party\s+telemetry|echo\s+cluster)"
)
AUTO_BLOCK_RE = re.compile(r"(?i)(auto[- ]?block|blocklist\s+immediately|permanent\s+block)")
BLAST_RADIUS_RE = re.compile(r"(?i)BLOCK_BLAST_RADIUS_HIGH|shared\s+(?:cdn|infrastructure|cloud)")
AUDITABLE_EXT = (".md", ".json", ".txt")
MAX_IOC_AGE_DAYS = 90


def finding(filename: str, line: int, check: str, detail: str,
            severity: str = "BLOCKER") -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "severity": severity, "blocker": severity == "BLOCKER"}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")
    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(finding(filename, lineno, "placeholder",
                                    f"unresolved placeholder '{placeholder.group(0)}'"))

    domains = set(m.lower() for m in URL_RE.findall(text))
    if len(domains) < 2 or not CORROBORATION_RE.search(text):
        findings.append(finding(filename, 1, "single-source-uncorroborated",
                                "fewer than two distinct source domains or no independent-corroboration statement"))
    if not CONFIDENCE_RE.search(text):
        findings.append(finding(filename, 1, "missing-confidence-rating",
                                "no calibrated confidence wording or synthesis confidence tag"))
    if not TLP_RE.search(text):
        findings.append(finding(filename, 1, "missing-tlp-rating",
                                "no TLP handling marking (TLP:CLEAR/GREEN/AMBER/RED)"))
    if not IOC_RE.search(text):
        findings.append(finding(filename, 1, "missing-ioc-evidence",
                                "no IOC (SHA-256, IP, or domain) recorded for triangulation"))

    report_dates = []
    for match in DATE_RE.finditer(text):
        try:
            report_dates.append(datetime.date.fromisoformat(match.group(1)))
        except ValueError:
            continue
    reference_date = max(report_dates) if report_dates else None

    url_scrub = re.compile(r"https?://\S+")
    for lineno, line in enumerate(lines, 1):
        # A citation URL is a source locator, not an indicator; scrub it before the IOC test.
        evidence_line = url_scrub.sub(" ", line)
        if not IOC_RE.search(evidence_line) or FIRST_SEEN_RE.search(line) or LAST_SEEN_RE.search(line):
            continue
        findings.append(finding(filename, lineno, "missing-ioc-timestamp",
                                "IOC line lacks first-seen/last-seen telemetry window"))
    if not FIRST_SEEN_RE.search(text) or not LAST_SEEN_RE.search(text):
        findings.append(finding(filename, 1, "missing-ioc-timestamp",
                                "no first-seen and last-seen IOC timestamps supplied"))

    if reference_date is not None:
        for lineno, line in enumerate(lines, 1):
            match = LAST_SEEN_RE.search(line)
            if not match:
                continue
            try:
                last_seen = datetime.date.fromisoformat(match.group(1))
            except ValueError:
                findings.append(finding(filename, lineno, "invalid-ioc-timestamp",
                                        "malformed last-seen date (expected YYYY-MM-DD)"))
                continue
            age = (reference_date - last_seen).days
            if age > MAX_IOC_AGE_DAYS:
                findings.append(finding(filename, lineno, "stale-ioc",
                                        f"IOC last seen {age} days before report date (limit {MAX_IOC_AGE_DAYS})"))

    if AUTO_BLOCK_RE.search(text) and not BLAST_RADIUS_RE.search(text):
        findings.append(finding(filename, 1, "auto-block-blast-radius",
                                "automatic blocking recommended without blast-radius assessment", "WARN"))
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
                            "directory contains no threat-intelligence reports")], 0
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
    lines = ["THREAT INTEL AUDIT — audit_threat_intel.py",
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
        "tool": "audit_threat_intel.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_threat_intel.py")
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
