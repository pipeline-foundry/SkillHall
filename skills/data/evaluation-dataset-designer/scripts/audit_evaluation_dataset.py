#!/usr/bin/env python3
"""audit_evaluation_dataset.py

Deterministic, standard-library-only verifier for evaluation dataset
Markdown designs. Implements the blocker checks of
references/evaluation-dataset-rubric.md.

Audits a dataset target (Markdown file or directory of Markdown files) for:

  * missing isolated holdout / held-out test split
  * missing stratification or representative sampling
  * missing oracle / expected answer / gold label
  * missing ambiguity handling or adjudication
  * missing provenance / source recording
  * missing leakage / contamination / near-duplicate dedup guard
  * missing split accounting (train/validation/test counts)
  * UTF-8 BOM (checked at byte level)
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * duplicate case identifiers

CLI: python audit_evaluation_dataset.py <target.md> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(holdout|held[-\s]out|test\s+split)",
     "missing-holdout-isolation",
     "no isolated holdout, held-out, or test split"),
    (r"(?i)(stratifi|representative\s+sampling)",
     "missing-stratification",
     "no stratification or representative sampling plan"),
    (r"(?i)(oracle|expected\s+answer|gold\s+label)",
     "missing-oracle-expected-answer",
     "no oracle, expected answer, or gold label"),
    (r"(?i)(ambiguity|adjudicat|ambiguous)",
     "missing-ambiguity-handling",
     "no ambiguity handling or adjudication"),
    (r"(?i)(provenance|source)",
     "missing-provenance",
     "no provenance or source recording"),
    (r"(?i)(leakage|contamination|near[-\s]duplicate|dedup)",
     "missing-leakage-guard",
     "no leakage, contamination, or near-duplicate dedup guard"),
    (r"(?i)train[^\n]{0,80}\d[^\n]{0,120}(validation|test)[^\n]{0,80}\d",
     "missing-split-accounting",
     "no split accounting with train and validation/test counts or proportions"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

CASE_ID_RES = [
    re.compile(r"(?i)\bcase\s*[-:#]?\s*([A-Za-z]{1,10}-\d[A-Za-z0-9_-]*)\b"),
    re.compile(r"(?i)\bid\s*[:=]\s*([A-Za-z][A-Za-z0-9_-]*\d[A-Za-z0-9_-]*|\d[A-Za-z0-9_-]*)\b"),
    re.compile(r"\b([A-Z]{2,}-\d{2,})\b"),
]

UTF8_BOM = b"\xef\xbb\xbf"


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    if has_bom:
        findings.append(_finding(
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

    seen_ids: Dict[str, int] = {}
    for lineno, line in enumerate(lines, 1):
        ids_on_line: Dict[str, None] = {}
        for pattern in CASE_ID_RES:
            for match in pattern.finditer(line):
                ids_on_line[match.group(1).upper()] = None
        for identifier in ids_on_line:
            if identifier in seen_ids:
                findings.append(_finding(
                    filename, lineno, "duplicate-case-id",
                    f"duplicate case identifier '{identifier}' "
                    f"(first seen on line {seen_ids[identifier]})"))
            else:
                seen_ids[identifier] = lineno

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_bytes_text(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    has_bom = raw.startswith(UTF8_BOM)
    if has_bom:
        raw = raw[len(UTF8_BOM):]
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
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown dataset files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, has_bom = read_bytes_text(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        text, has_bom = read_bytes_text(path)
        if text is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "EVALUATION DATASET AUDIT - audit_evaluation_dataset.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s)")
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_evaluation_dataset.py",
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
    parser = argparse.ArgumentParser(prog="audit_evaluation_dataset.py")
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
