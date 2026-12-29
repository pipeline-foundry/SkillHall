#!/usr/bin/env python3
"""audit_information_architecture.py

Deterministic, standard-library-only verifier for information-architecture
plan Markdown. Implements the blocker checks of
references/ia-taxonomy-rubric.md.

Audits a plan target (Markdown file or directory of Markdown files) for:

  * missing content inventory or primary-intent mapping
  * missing taxonomy hierarchy or group label set
  * missing navigation entry points
  * missing deep links or URL / redirect rules
  * missing card sort plan
  * missing tree test plan
  * catch-all top-level group (Misc / Other / General / More / Uncategorized)
  * unsubstantiated measured findability claim
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte order mark

CLI: python audit_information_architecture.py <target.md> [--format {text,json}] [--dry-run]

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
CATCH_ALL_LINE_RE = re.compile(
    r"(?i)^\s*(?:[-*#> ]+)?(?:misc(?:ellaneous)?|other|general|more|uncategorized)\b\s*[:\-\u2014]"
)
UNSUBSTANTIATED_RE = re.compile(
    r"(?i)\b(measured success rate|proven findability|validated success rate|success rate of\s*\d+(?:\.\d+)?\s*%)"
)

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(content inventory|item-to-intent mapping|inventoried items)",
     "missing-content-inventory",
     "no content inventory or item-to-intent mapping"),
    (r"(?i)primary\s+(?:user\s+)?intent",
     "missing-primary-intent-mapping",
     "no primary user intent mapping for inventoried items"),
    (r"(?i)\b(taxonomy|hierarchy)\b",
     "missing-taxonomy-hierarchy",
     "no explicit taxonomy or hierarchy with parent-child relationships"),
    (r"(?i)(group labels?|label set)",
     "missing-label-set",
     "no group label set stated"),
    (r"(?i)(navigation entry points?|entry points?.{0,80}navigation|primary navigation)",
     "missing-navigation-entry-points",
     "no navigation entry points named"),
    (r"(?i)deep[-\s]?links?",
     "missing-deep-links",
     "no deep-link preservation rule"),
    (r"(?i)(url rules?|url schemes?|redirects?|slug scheme|stable aliases?)",
     "missing-url-redirect-rule",
     "no URL rules or redirect / stable-alias rule for renamed items"),
    (r"(?i)card[-\s]?sorts?",
     "missing-card-sort-plan",
     "no card sort validation plan"),
    (r"(?i)tree[-\s]test(?:s|ing)?",
     "missing-tree-test-plan",
     "no tree test validation plan"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def finding_record(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    if has_bom:
        findings.append(finding_record(
            filename, 1, "utf8-bom",
            "file starts with a UTF-8 byte order mark"))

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
        if CATCH_ALL_LINE_RE.search(line):
            findings.append(finding_record(
                filename, lineno, "catch-all-top-level-group",
                "catch-all group (Misc / Other / General / More / Uncategorized) used as a destination"))

    claim = UNSUBSTANTIATED_RE.search(text)
    if claim:
        claim_line = text[:claim.start()].count("\n") + 1
        findings.append(finding_record(
            filename, claim_line, "unsubstantiated-measured-claim",
            f"measured findability claimed without recorded study evidence: '{claim.group(0)}'"))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(finding_record(filename, 1, check, detail))
    return findings


def read_text(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        return raw.decode("utf-8"), has_bom
    except UnicodeDecodeError:
        return None, has_bom


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(finding_record(path, 1, "no-auditable-files",
                                           f"directory contains no Markdown plan files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, has_bom = read_text(full)
            if text is None:
                findings.append(finding_record(full, 1, "unreadable-file",
                                               f"could not read file as UTF-8: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
    else:
        if not os.path.exists(path):
            findings.append(finding_record(path, 1, "target-missing",
                                           f"target does not exist: {path}"))
            return findings, 0
        text, has_bom = read_text(path)
        if text is None:
            findings.append(finding_record(path, 1, "unreadable-file",
                                           f"could not read file as UTF-8: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "INFORMATION ARCHITECTURE AUDIT \u2014 audit_information_architecture.py",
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
        "tool": "audit_information_architecture.py",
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
    parser = argparse.ArgumentParser(prog="audit_information_architecture.py")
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
