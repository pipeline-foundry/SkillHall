#!/usr/bin/env python3
"""audit_product_positioning.py

Deterministic, standard-library-only verifier for product positioning
Markdown. Implements the blocker checks of
references/product-positioning-rubric.md.

Audits a positioning target (Markdown file or directory of Markdown files) for:

  * missing positioning statement
  * missing target audience
  * missing core problem
  * missing category
  * missing differentiator
  * missing alternatives (including status quo)
  * missing proof or evidence status
  * missing not-for boundary
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM

CLI: python audit_product_positioning.py <target.md> [--format {text,json}] [--dry-run]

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
UTF8_BOM = b"\xef\xbb\xbf"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)positioning\s+statement",
     "missing-positioning-statement",
     "no positioning statement"),
    (r"(?i)(target\s+audience|primary\s+audience|audience\s*:)",
     "missing-target-audience",
     "no target audience or primary audience named"),
    (r"(?i)(core\s+problem|urgent\s+job|problem\s*:)",
     "missing-core-problem",
     "no core problem or urgent job stated"),
    (r"(?i)\bcategory\b",
     "missing-category",
     "no category named"),
    (r"(?i)differentiator",
     "missing-differentiator",
     "no differentiator named"),
    (r"(?i)(alternatives?\s*:|status\s+quo)",
     "missing-alternatives",
     "no alternatives or status quo comparison named"),
    (r"(?i)(proof|evidence)",
     "missing-proof-or-evidence",
     "no proof point or evidence status stated for differentiators"),
    (r"(?i)(not\s+for\b|non-fit)",
     "missing-not-for-boundary",
     "no not-for boundary stated"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def make_finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    if has_bom:
        findings.append(make_finding(filename, 1, "utf8-bom",
                                     "file starts with a UTF-8 BOM; must be UTF-8 without BOM"))
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append({
                "file": filename,
                "line": lineno,
                "check": "placeholder",
                "detail": "unresolved placeholder '" + placeholder.group(0) + "'",
                "blocker": True,
            })

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(make_finding(filename, 1, check, detail))
    return findings


def read_target(path: str) -> Optional[Tuple[str, bool]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    has_bom = raw.startswith(UTF8_BOM)
    if has_bom:
        raw = raw[len(UTF8_BOM):]
    try:
        return raw.decode("utf-8"), has_bom
    except UnicodeDecodeError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(make_finding(path, 1, "no-auditable-files",
                                         "directory contains no Markdown positioning files: " + path))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            result = read_target(full)
            if result is None:
                findings.append(make_finding(full, 1, "unreadable-file",
                                             "could not read file: " + full))
                continue
            text, has_bom = result
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
    else:
        if not os.path.exists(path):
            findings.append(make_finding(path, 1, "target-missing",
                                         "target does not exist: " + path))
            return findings, 0
        result = read_target(path)
        if result is None:
            findings.append(make_finding(path, 1, "unreadable-file",
                                         "could not read file: " + path))
            return findings, 0
        text, has_bom = result
        files_audited = 1
        findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "PRODUCT POSITIONING AUDIT - audit_product_positioning.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  " + str(number) + ". [" + finding["check"] + "] " + finding["file"] + ":" + str(finding.get("line", 1)) + " - " + finding["detail"]
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_product_positioning.py",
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
    parser = argparse.ArgumentParser(prog="audit_product_positioning.py")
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