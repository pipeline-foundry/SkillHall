#!/usr/bin/env python3
"""audit_game_balance.py

Deterministic, standard-library-only verifier for game-balance briefs.
Implements the blocker checks of references/game-balance-rubric.md.

Audits a balance target (Markdown file or directory of Markdown files) for:

  * win/pick rate defined, and denominator wording present
  * sample size / minimum count stated
  * patch baseline named
  * outlier / distribution handling (median, quantiles, p95)
  * confounders named (skill bracket, matchmaking)
  * segmentation conditions (mode, segment)
  * uncertainty stated (confidence interval)
  * unresolved placeholders (one finding per line)
  * UTF-8 BOM at byte level

CLI: python audit_game_balance.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. The dry-run flag is honoured as a no-op
because the audit never writes. Python 3.10+, stdlib imports only, no network.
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
    (r"(?i)(win.rate|pick.rate)",
     "missing-rate-defined",
     "no win rate or pick rate defined with counts"),
    (r"(?i)denominator",
     "missing-denominator",
     "no denominator wording for the reported rate"),
    (r"(?i)(sample.size|matches.per|minimum.count|n =)",
     "missing-sample-size",
     "no sample size, matches per segment, or minimum count stated"),
    (r"(?i)patch",
     "missing-patch-baseline",
     "no patch baseline named for comparison"),
    (r"(?i)(outlier|quantile|median|distribution|p95)",
     "missing-outlier-distribution",
     "no outlier or distribution handling (median, quantile, p95)"),
    (r"(?i)(confounder|skill.bracket|matchmaking)",
     "missing-confounders",
     "no confounders named (confounder, skill bracket, matchmaking)"),
    (r"(?i)(mode|segment)",
     "missing-segmentation",
     "no segmentation conditions (mode or segment)"),
    (r"(?i)(confidence.interval|uncertainty)",
     "missing-uncertainty",
     "no uncertainty stated (confidence interval or uncertainty)"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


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
                "detail": "unresolved placeholder '" + placeholder.group(0) + "'",
                "blocker": True,
            })

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def audit_bytes(raw: bytes, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    if raw.startswith(UTF8_BOM):
        findings.append(_finding(
            filename, 1, "utf8-bom",
            "file starts with a UTF-8 BOM; save as UTF-8 without BOM"))
        raw = raw[len(UTF8_BOM):]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(_finding(filename, 1, "unreadable-file",
                                 "could not decode file as UTF-8: " + filename))
        return findings
    findings.extend(audit_text(text, filename))
    return findings


def read_bytes(path: str) -> Optional[bytes]:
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
            findings.append(_finding(path, 1, "no-auditable-files",
                                     "directory contains no Markdown balance files: " + path))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            raw = read_bytes(full)
            if raw is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         "could not read file: " + full))
                continue
            files_audited += 1
            findings.extend(audit_bytes(raw, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     "target does not exist: " + path))
            return findings, 0
        raw = read_bytes(path)
        if raw is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     "could not read file: " + path))
            return findings, 0
        files_audited = 1
        findings.extend(audit_bytes(raw, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "GAME BALANCE AUDIT — audit_game_balance.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL — " + str(len(blockers)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS — no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  " + str(number) + ". [" + finding["check"] + "] "
                + finding["file"] + ":" + str(finding.get("line", 1))
                + " — " + finding["detail"]
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_game_balance.py",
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
    parser = argparse.ArgumentParser(prog="audit_game_balance.py")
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