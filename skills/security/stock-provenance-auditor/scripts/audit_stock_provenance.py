#!/usr/bin/env python3
"""audit_stock_provenance.py

Deterministic, stdlib-only verifier for creative asset provenance manifests.
Implements the BLOCKER and WARN checks of references/stock-provenance-rubric.md:
UTF-8 BOM, unresolved placeholders, missing source provenance, missing license
URL, missing attribution/credit, missing commercial-use proof, and unverified
TIER_A_VERIFIED claims without receipt and license terms.

CLI: python audit_stock_provenance.py <target> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error. Read-only; Python 3.10+, no network.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
SOURCE_URL_RE = re.compile(r"(?i)https?://[^\s\"'<>)]+")
RECEIPT_RE = re.compile(r"(?i)(receipt|invoice|order)\s*(id|number|#)?\s*[:=]\s*[A-Za-z0-9_-]+")
LICENSE_URL_RE = re.compile(
    r"(?i)(?:license|licence|eula|terms)[^\n]{0,80}"
    r"(https?://\S*(?:licen[cs]e|terms|eula|legal|agreement)[^\s\"'<>)]*)"
)
ATTRIBUTION_RE = re.compile(r"(?i)(attribution|credit\s*(line|string|block)?|\bcredit:)")
COMMERCIAL_RE = re.compile(
    r"(?i)(commercial\s*(use|license|rights)|license\s*tier|seat\s*count|print\s*run|"
    r"broadcast\s*rights|redistribution\s*(rights|granted|allowed))"
)
TIER_A_RE = re.compile(r"(?i)\bTIER_A_VERIFIED\b")
TIER_C_RE = re.compile(r"(?i)\bTIER_C_UNKNOWN\b")
SHORT_URL_RE = re.compile(r"(?i)https?://(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl)/")
RESTRICTIVE_RE = re.compile(r"(?i)(editorial[- ]only|personal[- ]use|no\s+commercial)")
AUDITABLE_EXT = (".md", ".json", ".csv", ".txt")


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
        if SHORT_URL_RE.search(line):
            findings.append(finding(filename, lineno, "shortened-source-url",
                                    "shortened URL hides true vendor domain", "WARN"))
        if RESTRICTIVE_RE.search(line) and not COMMERCIAL_RE.search(line):
            findings.append(finding(filename, lineno, "restricted-license-risk",
                                    "editorial-only or personal-use restriction without commercial entitlement", "WARN"))
        if TIER_A_RE.search(line) and not RECEIPT_RE.search(line) and not RECEIPT_RE.search(text):
            findings.append(finding(filename, lineno, "unverified-tier-a",
                                    "TIER_A_VERIFIED claimed without receipt/invoice or order ID"))

    if not SOURCE_URL_RE.search(text):
        findings.append(finding(filename, 1, "missing-source-provenance",
                                "no vendor/source URL establishing asset provenance"))
    if not LICENSE_URL_RE.search(text):
        findings.append(finding(filename, 1, "missing-license-url",
                                "no license URL tied to a license statement"))
    if not ATTRIBUTION_RE.search(text):
        findings.append(finding(filename, 1, "missing-attribution",
                                "no attribution or credit-string evidence"))
    if not COMMERCIAL_RE.search(text):
        findings.append(finding(filename, 1, "missing-commercial-use-proof",
                                "no commercial-use, seat, print-run, or redistribution entitlement proof"))
    if TIER_A_RE.search(text) and not RECEIPT_RE.search(text):
        findings.append(finding(filename, 1, "missing-receipt-id",
                                "TIER_A_VERIFIED asset lacks a receipt/invoice/order ID"))
    if TIER_C_RE.search(text):
        findings.append(finding(filename, 1, "unknown-provenance-asset",
                                "TIER_C_UNKNOWN asset present; replace or escalate before release", "WARN"))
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
                            "directory contains no asset manifest files")], 0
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
    lines = ["STOCK PROVENANCE AUDIT — audit_stock_provenance.py",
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
        "tool": "audit_stock_provenance.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_stock_provenance.py")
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
