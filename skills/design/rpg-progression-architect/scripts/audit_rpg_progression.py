#!/usr/bin/env python3
"""audit_rpg_progression.py

Deterministic, standard-library-only verifier for RPG progression
specification Markdown. Implements the blocker checks of
references/rpg-progression-rubric.md.

Audits a progression target (Markdown file or directory of Markdown files) for:

  * missing build choices with trade-offs or an explicit weakness
  * missing growth/leveling section
  * missing bounded horizon, level cap, or stat range
  * missing abilities and costs against a budget
  * missing loot/quest/economy interplay (sources and sinks)
  * missing softlock safeguard
  * missing power-creep safeguard
  * missing bounded checks or playtest plan
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte-order mark

CLI: python audit_rpg_progression.py <target.md> [--format {text,json}] [--dry-run]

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
    (r"(?i)build\s+(choices|axes)",
     "missing-build-choices",
     "no explicit build choices or build axes section"),
    (r"(?i)(mutually\s+exclusive|explicit\s+weakness|trade[-\s]?offs?)",
     "missing-build-tradeoff",
     "no build trade-off (mutually exclusive choice, explicit weakness, or trade-off)"),
    (r"(?i)(growth\s*/\s*leveling|progression\s+curve)",
     "missing-growth-leveling",
     "no growth/leveling or progression curve section"),
    (r"(?i)(level\s+cap|stat\s+(range|band|cap)|horizon|levels?\s+1\s*-\s*\d+)",
     "missing-bounded-horizon",
     "no bounded horizon, level cap, or stat range"),
    (r"(?i)(abilities\s*/\s*costs|ability\s+costs?|cost\s+budget)",
     "missing-abilities-costs",
     "no abilities/costs section with a cost budget"),
    (r"(?i)(loot\s*/\s*quest\s*/\s*economy|economy\s+(interplay|flows)|currency\s+sinks?)",
     "missing-loot-quest-economy",
     "no loot/quest/economy interplay (sources and sinks)"),
    (r"(?i)softlock",
     "missing-softlock-safeguard",
     "no softlock safeguard (required resource made unobtainable)"),
    (r"(?i)power[-\s]?creep",
     "missing-power-creep-safeguard",
     "no power-creep safeguard bounding relative power"),
    (r"(?i)(bounded\s+checks?|playtest\s+(plan|question|checks?))",
     "missing-bounded-checks",
     "no bounded checks or playtest plan"),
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
            "file starts with a UTF-8 byte-order mark; save as UTF-8 without BOM"))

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


def read_text(path: str) -> Optional[Tuple[str, bool]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    has_bom = raw.startswith(UTF8_BOM)
    try:
        return raw.decode("utf-8-sig"), has_bom
    except UnicodeDecodeError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(make_finding(path, 1, "no-auditable-files",
                                         f"directory contains no Markdown progression files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            result = read_text(full)
            if result is None:
                findings.append(make_finding(full, 1, "unreadable-file",
                                             f"could not read file: {full}"))
                continue
            text, has_bom = result
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
    else:
        if not os.path.exists(path):
            findings.append(make_finding(path, 1, "target-missing",
                                         f"target does not exist: {path}"))
            return findings, 0
        result = read_text(path)
        if result is None:
            findings.append(make_finding(path, 1, "unreadable-file",
                                         f"could not read file: {path}"))
            return findings, 0
        text, has_bom = result
        files_audited = 1
        findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "RPG PROGRESSION AUDIT \u2014 audit_rpg_progression.py",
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
        "tool": "audit_rpg_progression.py",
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
    parser = argparse.ArgumentParser(prog="audit_rpg_progression.py")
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
