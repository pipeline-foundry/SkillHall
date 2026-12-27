#!/usr/bin/env python3
"""audit_threat_model.py

Deterministic, stdlib-only verifier for bounded architecture threat models.
Implements the BLOCKER and WARN checks of references/threat-model-rubric.md:
UTF-8 BOM, unresolved placeholders, missing asset inventory, missing trust
boundaries, missing STRIDE/misuse-case threats, missing mitigations, and
missing residual risk.

CLI: python audit_threat_model.py <target> [--format {text,json}] [--dry-run]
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
ASSETS_RE = re.compile(r"(?i)\b(asset\s+inventory|assets|data\s+class(?:ification|es))\b")
BOUNDARY_RE = re.compile(r"(?i)\btrust\s+boundar(?:y|ies)\b")
DATA_FLOW_RE = re.compile(r"(?i)\bdata\s+flows?\b")
STRIDE_RE = re.compile(
    r"(?i)\bSTRIDE\b|\b(spoofing|tampering|repudiation|information\s+disclosure|"
    r"denial\s+of\s+service|elevation\s+of\s+privilege)\b"
)
MISUSE_RE = re.compile(r"(?i)\bmisuse\s+cases?\b|\bthreat\s+(?:catalog|entry|entries|register|scenario)s?\b")
MITIGATION_RE = re.compile(r"(?i)\b(mitigations?|countermeasures?|security\s+controls?)\b")
RESIDUAL_RE = re.compile(r"(?i)\bresidual\s+risks?\b")
TEST_EVIDENCE_RE = re.compile(r"(?i)\b(test\s+evidence|verification\s+steps?|negative\s+tests?)\b")
SCOPE_RE = re.compile(r"(?i)\b(in[- ]scope|out[- ]of[- ]scope|bounded\s+scope)\b")
AUDITABLE_EXT = (".md", ".json", ".txt")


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

    checks = [
        (ASSETS_RE, "missing-assets", "no asset inventory or data classification"),
        (BOUNDARY_RE, "missing-trust-boundaries", "no trust boundaries identified"),
        (STRIDE_RE, "missing-stride-threats", "no STRIDE or threat-category misuse cases"),
        (MISUSE_RE, "missing-misuse-cases", "no misuse cases or threat entries"),
        (MITIGATION_RE, "missing-mitigations", "no mitigations or security controls mapped to threats"),
        (RESIDUAL_RE, "missing-residual-risk", "no residual-risk statement with owner or acceptance"),
    ]
    for pattern, check, detail in checks:
        if not pattern.search(text):
            findings.append(finding(filename, 1, check, detail))
    if not DATA_FLOW_RE.search(text):
        findings.append(finding(filename, 1, "missing-data-flows",
                                "no data flows described across boundaries", "WARN"))
    if not TEST_EVIDENCE_RE.search(text):
        findings.append(finding(filename, 1, "missing-test-evidence",
                                "no concrete test evidence or verification steps", "WARN"))
    if not SCOPE_RE.search(text):
        findings.append(finding(filename, 1, "unbounded-scope",
                                "no bounded scope or explicit exclusions", "WARN"))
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
                            "directory contains no threat-model files")], 0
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
    lines = ["THREAT MODEL AUDIT — audit_threat_model.py",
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
        "tool": "audit_threat_model.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_threat_model.py")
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
