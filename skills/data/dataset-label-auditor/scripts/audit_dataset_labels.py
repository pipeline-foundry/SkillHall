#!/usr/bin/env python3
"""audit_dataset_labels.py

Deterministic, standard-library-only verifier for Dataset Label artifacts.
Implements the blocker checks of references/dataset-label-rubric.md.

Audits a target (Markdown, JSON, CSV, or YAML file, or a directory of such
files) for:

  * missing-label-schema
  * missing-provenance
  * missing-agreement
  * missing-distribution
  * missing-split-integrity
  * missing-unknown-handling
  * split-leakage-claimed
  * silent-relabel-claimed
  * placeholder (unresolved TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * utf-8-bom (UTF-8 BOM present)

CLI: python audit_dataset_labels.py <target> [--format {text,json}] [--dry-run]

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
BOM = b"\xef\xbb\xbf"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(label\s+(schema|definitions?)|class\s+definitions?)", "missing-label-schema", "no verified label schema or class definitions stated"),
    (r"(?i)(annotator|provenance|adjudicat)", "missing-provenance", "no annotator provenance or adjudication stated"),
    (r"(?i)(agreement|disagreement|inter[-\s]?annotator)", "missing-agreement", "no inter-annotator agreement/disagreement quantified"),
    (r"(?i)(class\s+(distribution|balance|imbalance)|label\s+distribution|distribution)", "missing-distribution", "no class distribution or imbalance statement"),
    (r"(?i)(split|leakage)", "missing-split-integrity", "no train/validation/test split or leakage check stated"),
    (r"(?i)(\bother\b|\babstain\b|unknown\s+label)", "missing-unknown-handling", "no other/abstain/unknown-label handling stated"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

# Conditional blockers: (trigger, guard, check, detail). A blocker fires when
# the trigger pattern matches and the guard pattern is absent (or guard None).
CONDITIONAL_CHECKS: List[Tuple[str, Optional[str], str, str]] = [
    (r"(?i)(share\s+the\s+same\s+(rows?|records?)|train\s+and\s+test\s+share|same\s+(rows?|records?)\s+(in|across)\s+(train|test))", None, "split-leakage-claimed", "train and test appear to share the same rows (label leakage)"),
    (r"(?i)(deleted\s+(disputed|disagreement)|majority\s+vote.{0,50}(delet|replaced\s+labels?|fixed\s+labels?))", None, "silent-relabel-claimed", "disputed labels silently relabeled or deleted instead of preserved for adjudication"),
]
CONDITIONAL_RES = [
    (re.compile(t), re.compile(g) if g else None, check, detail)
    for t, g, check, detail in CONDITIONAL_CHECKS
]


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

    for trigger, guard, check, detail in CONDITIONAL_RES:
        if trigger.search(text) and (guard is None or not guard.search(text)):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_artifact(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    bom = raw.startswith(BOM)
    if bom:
        raw = raw[len(BOM):]
    try:
        return raw.decode("utf-8"), bom
    except UnicodeDecodeError:
        return None, bom


AUDIT_EXTENSIONS = (".md", ".json", ".csv", ".yaml", ".yml", ".txt")


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(
            name for name in os.listdir(path)
            if name.lower().endswith(AUDIT_EXTENSIONS)
            and os.path.isfile(os.path.join(path, name))
        )
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no auditable files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            text, bom = read_artifact(full)
            if bom:
                findings.append(_finding(full, 1, "utf-8-bom",
                                         f"file contains a UTF-8 BOM: {full}"))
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
        text, bom = read_artifact(path)
        if bom:
            findings.append(_finding(path, 1, "utf-8-bom",
                                     f"file contains a UTF-8 BOM: {path}"))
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
        "DATASET LABEL AUDIT — audit_dataset_labels.py",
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
        "tool": "audit_dataset_labels.py",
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
    parser = argparse.ArgumentParser(prog="audit_dataset_labels.py")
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
