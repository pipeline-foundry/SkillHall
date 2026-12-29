#!/usr/bin/env python3
"""audit_simulation_model.py

Deterministic, standard-library-only verifier for paper simulation-model
Markdown. Implements the blocker checks of
references/simulation-model-rubric.md.

Audits a model target (Markdown file or directory of Markdown files) for:

  * missing state table / state variables
  * missing units or visibility (player-visible vs hidden)
  * missing stocks and flows, sources, or sinks
  * missing bounded local actor rules or actor fallback
  * missing time horizon
  * missing invariants or failure criteria
  * missing paper trace or tuning levers
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM

CLI: python audit_simulation_model.py <target.md> [--format {text,json}] [--dry-run]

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
    (r"(?i)(state\s+table|state\s+variables?)",
     "missing-state-table",
     "no state table or state variables list"),
    (r"(?i)\bunits?\b",
     "missing-state-units",
     "no units stated for state variables"),
    (r"(?i)(\bvisible\b|\bhidden\b|visibility|player-visible)",
     "missing-visibility",
     "no visibility (player-visible vs hidden) stated for state variables"),
    (r"(?i)(stocks?\s*(and|&|/)\s*flows?|stock/flow\s+map)",
     "missing-stocks-flows",
     "no stocks and flows map"),
    (r"(?i)\bsources?\b",
     "missing-sources",
     "no sources named for stocks/flows"),
    (r"(?i)\bsinks?\b",
     "missing-sinks",
     "no sinks named for stocks/flows"),
    (r"(?i)actor\s+(rules?|behavior|behaviour|decisions?)",
     "missing-actor-rules",
     "no actor rules or actor behavior stated"),
    (r"(?i)(bounded|local\s+(state|information|knowledge|stocks?))",
     "missing-bounded-local-actor",
     "actor rules not bounded/local-state only"),
    (r"(?i)\bfallback\b",
     "missing-actor-fallback",
     "no actor fallback action when a rule condition is unmet"),
    (r"(?i)time\s+horizon",
     "missing-time-horizon",
     "no time horizon stated"),
    (r"(?i)\binvariants?\b",
     "missing-invariants",
     "no invariants stated"),
    (r"(?i)failure\s+criteria",
     "missing-failure-criteria",
     "no failure criteria stated"),
    (r"(?i)paper\s+trace",
     "missing-paper-trace",
     "no paper trace worked through"),
    (r"(?i)tuning\s+levers?",
     "missing-tuning-levers",
     "no tuning levers listed"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def make_finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    if has_bom:
        findings.append(make_finding(
            filename, 1, "utf8-bom",
            "file starts with a UTF-8 BOM; must be UTF-8 without BOM"))

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append(make_finding(
                filename, lineno, "placeholder",
                f"unresolved placeholder '{placeholder.group(0)}'"))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(make_finding(filename, 1, check, detail))
    return findings


def read_document(path: str) -> Optional[Tuple[str, bool]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    has_bom = raw.startswith(UTF8_BOM)
    if has_bom:
        raw = raw[len(UTF8_BOM):]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return text, has_bom


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(make_finding(path, 1, "no-auditable-files",
                                         f"directory contains no Markdown model files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            document = read_document(full)
            if document is None:
                findings.append(make_finding(full, 1, "unreadable-file",
                                             f"could not read file as UTF-8: {full}"))
                continue
            text, has_bom = document
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
    else:
        if not os.path.exists(path):
            findings.append(make_finding(path, 1, "target-missing",
                                         f"target does not exist: {path}"))
            return findings, 0
        document = read_document(path)
        if document is None:
            findings.append(make_finding(path, 1, "unreadable-file",
                                         f"could not read file as UTF-8: {path}"))
            return findings, 0
        text, has_bom = document
        files_audited = 1
        findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "SIMULATION MODEL AUDIT \u2014 audit_simulation_model.py",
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
        "tool": "audit_simulation_model.py",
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
    parser = argparse.ArgumentParser(prog="audit_simulation_model.py")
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
