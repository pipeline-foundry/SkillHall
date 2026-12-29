#!/usr/bin/env python3
"""audit_usability_triangulation.py

Deterministic, standard-library-only verifier for usability evidence
triangulation ledger Markdown. Implements the blocker checks of
references/usability-triangulation-rubric.md.

Audits a ledger target (Markdown file or directory of Markdown files) for:

  * missing scope and context normalization per evidence stream
  * missing contradiction matrix
  * missing divergence classification tag
  * missing ranked hypothesis ledger
  * missing falsifier for competing hypotheses
  * missing next diagnostic actions
  * missing [UNRESOLVED] markers for missing denominators or open gaps
  * missing evidence locators (E1, E2, ...) tracing claims to artifacts
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM contamination

CLI: python audit_usability_triangulation.py <target.md> [--format {text,json}] [--dry-run]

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
    (r"(?i)(scope\s*(?:&|and)\s*context\s+normalization|scope\s+normalization)",
     "missing-scope-normalization",
     "no scope and context normalization (population, device, version, window, n per evidence stream)"),
    (r"(?i)contradiction\s+matrix",
     "missing-contradiction-matrix",
     "no contradiction matrix pairing same-step claims across streams"),
    (r"(?i)\b(POPULATION_MISMATCH|ENVIRONMENT_ARTIFACT|DEFINITION_MISMATCH|TIME_PERIOD_MISMATCH|SIGNAL_NOISE|VOLUME_BIAS|TELEMETRY_INTEGRITY_FAILURE)\b",
     "missing-divergence-classification",
     "no divergence classification tag (POPULATION_MISMATCH, ENVIRONMENT_ARTIFACT, DEFINITION_MISMATCH, TIME_PERIOD_MISMATCH, SIGNAL_NOISE, VOLUME_BIAS, or TELEMETRY_INTEGRITY_FAILURE)"),
    (r"(?i)ranked\s+hypothesis\s+ledger",
     "missing-ranked-hypothesis-ledger",
     "no ranked hypothesis ledger (mechanism hypotheses ranked by evidence convergence and impact)"),
    (r"(?i)falsif",
     "missing-falsifier",
     "no falsifier stated for competing hypotheses (observation that would falsify each)"),
    (r"(?i)next\s+diagnostic\s+actions?",
     "missing-next-diagnostic-actions",
     "no next diagnostic actions with exact splits, replay filters, or task scripts"),
    (r"\[UNRESOLVED\]",
     "missing-unresolved-marker",
     "no [UNRESOLVED] marker for missing denominators or open evidence gaps"),
    (r"\bE\d+\b",
     "missing-evidence-locators",
     "no evidence locators (E1, E2, ...) tracing claims to supplied artifacts"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def finding(filename: str, line: int, check: str, detail: str) -> Dict:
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
            findings.append(finding(filename, 1, check, detail))
    return findings


def read_target(path: str) -> Optional[Tuple[str, bool]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    has_bom = raw.startswith(UTF8_BOM)
    body = raw[len(UTF8_BOM):] if has_bom else raw
    try:
        return body.decode("utf-8"), has_bom
    except UnicodeDecodeError:
        return None


def audit_file(path: str) -> List[Dict]:
    result = read_target(path)
    if result is None:
        return [finding(path, 1, "unreadable-file",
                        f"could not read file as UTF-8: {path}")]
    text, has_bom = result
    findings: List[Dict] = []
    if has_bom:
        findings.append(finding(path, 1, "utf8-bom",
                                f"file contains a UTF-8 byte order mark: {path}"))
    findings.extend(audit_text(text, path))
    return findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(finding(path, 1, "no-auditable-files",
                                    f"directory contains no Markdown ledger files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            file_findings = audit_file(full)
            if not any(item["check"] == "unreadable-file" for item in file_findings):
                files_audited += 1
            findings.extend(file_findings)
    else:
        if not os.path.exists(path):
            findings.append(finding(path, 1, "target-missing",
                                    f"target does not exist: {path}"))
            return findings, 0
        findings.extend(audit_file(path))
        if not any(item["check"] == "unreadable-file" for item in findings):
            files_audited = 1
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = [
        "USABILITY TRIANGULATION AUDIT — audit_usability_triangulation.py",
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
        for number, item in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{item['check']}] {item['file']}:{item.get('line', 1)} — {item['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_usability_triangulation.py",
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
    parser = argparse.ArgumentParser(prog="audit_usability_triangulation.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())