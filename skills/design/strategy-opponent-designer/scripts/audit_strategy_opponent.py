#!/usr/bin/env python3
"""audit_strategy_opponent.py

Deterministic, standard-library-only verifier for paper strategy-opponent
specifications (Markdown). Implements the blocker checks of
references/strategy-opponent-rubric.md.

Audits an opponent target (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM at the start of the file
  * missing strategic goal or win condition
  * missing bounded action set or action budget
  * missing decision inputs / information fairness model
  * missing priority rules, policy table, or decision policy
  * missing fallback action when no rule fires
  * missing counterplay map
  * missing difficulty levers or difficulty tier
  * missing scenario tests (opening, midgame, losing)
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_strategy_opponent.py <target.md> [--format {text,json}] [--dry-run]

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
    (r"(?i)(strategic\s+goal|opponent\s+goal|win\s+condition)",
     "missing-strategic-goal",
     "no strategic goal or win condition stated"),
    (r"(?i)(bounded\s+actions?|action\s+budget)",
     "missing-bounded-actions",
     "no bounded action set or action budget stated"),
    (r"(?i)(decision\s+inputs|information\s+fairness|visible\s+state)",
     "missing-information-model",
     "no decision inputs or information fairness model (visible vs hidden state)"),
    (r"(?i)(priority\s+rules|policy\s+table|decision\s+policy)",
     "missing-policy-rules",
     "no priority rules, policy table, or decision policy"),
    (r"(?i)\bfallback\b",
     "missing-fallback",
     "no fallback action when no rule fires"),
    (r"(?i)counterplay",
     "missing-counterplay",
     "no counterplay mapped for the opponent policy"),
    (r"(?i)(difficulty\s+levers?|difficulty\s+tier)",
     "missing-difficulty-levers",
     "no difficulty levers or difficulty tier defined without cheating resources"),
    (r"(?i)(scenario\s+tests?|opening\s+and\s+midgame|midgame\s+and\s+losing)",
     "missing-scenario-tests",
     "no scenario tests (opening, midgame, losing) defined"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def make_finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_bytes(data: bytes, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    if data.startswith(UTF8_BOM):
        findings.append(make_finding(
            filename, 1, "utf8-bom",
            "file starts with a UTF-8 BOM; must be UTF-8 without BOM"))
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        findings.append(make_finding(
            filename, 1, "unreadable-file",
            f"could not decode file as UTF-8: {filename}"))
        return findings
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
            findings.append(make_finding(filename, 1, check, detail))
    return findings


def read_file_bytes(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(make_finding(
                path, 1, "no-auditable-files",
                f"directory contains no Markdown opponent spec files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            data = read_file_bytes(full)
            if data is None:
                findings.append(make_finding(
                    full, 1, "unreadable-file",
                    f"could not read file: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_bytes(data, full))
    else:
        if not os.path.exists(path):
            findings.append(make_finding(
                path, 1, "target-missing",
                f"target does not exist: {path}"))
            return findings, 0
        data = read_file_bytes(path)
        if data is None:
            findings.append(make_finding(
                path, 1, "unreadable-file",
                f"could not read file: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_bytes(data, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "STRATEGY OPPONENT AUDIT - audit_strategy_opponent.py",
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
        "tool": "audit_strategy_opponent.py",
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
    parser = argparse.ArgumentParser(prog="audit_strategy_opponent.py")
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
