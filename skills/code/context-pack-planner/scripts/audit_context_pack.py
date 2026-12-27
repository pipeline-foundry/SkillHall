#!/usr/bin/env python3
"""audit_context_pack.py

Deterministic, standard-library-only verifier for context-pack plans that
select source files and excerpts under a hard token budget. Implements the
blocker checks of references/context-pack-rubric.md.

Audits a context pack manifest (Markdown or JSON) for:
  * missing declared hard token budget
  * missing per-file excerpt or line-range selection
  * missing token estimate per selected item
  * missing budget arithmetic summing to the declared total
  * missing exclusion or deferral list
  * missing reading-order or tier assignment
  * missing re-anchoring pins (content hash or line anchors)
  * a budget total that exceeds the declared hard cap
  * a full-file load where an excerpt was required
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_context_pack.py <manifest.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: silent budget overflow that truncates the one file that
mattered, unbounded reads of an entire repository, and lost anchors after
context compaction.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED: List[Tuple[str, str, str]] = [
    (r"""(?i)(hard\s+(cap|budget|ceiling|limit)|budget\s*[:=]\s*[\d,]+|token\s+budget\s*(of|=|is)?\s*[\d,]+)""", "missing-hard-budget", "no declared hard token budget"),
    (r"""(?i)(lines?\s+\d+\s*[-\u2013]\s*\d+|excerpt|line\s+range|symbol\s+[A-Za-z_]+)""", "missing-excerpt-selection", "no per-file excerpt or line-range selection"),
    (r"""(?i)(~?\s*[\d,]+\s*(estimated\s+)?tokens?)""", "missing-token-estimate", "no token estimate per selected item"),
    (r"""(?i)(total|budget\s+arithmetic|sum\s*[:=]|=+\s*[\d,]+)""", "missing-budget-arithmetic", "no budget arithmetic summing the selections"),
    (r"""(?i)(exclu(ded|sion)|deferred|not\s+(selected|included)|skip(ed)?\b)""", "missing-exclusion-list", "no exclusion or deferral list"),
    (r"""(?i)(\bT0\b|\bT1\b|\bT2\b|reading\s+order|load\s+order|priority\s+tier)""", "missing-reading-order", "no reading order or priority tier assignment"),
    (r"""(?i)(sha|blob\s+sha|content\s+hash|checksum|re-?anchor|anchor|hash\s+pin)""", "missing-reanchoring-pins", "no content hash or line anchors for re-anchoring after compaction"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(load\s+the\s+(entire|whole)\s+(repo|repository|codebase|tree))""", "whole-repo-load", "loading the whole repository defeats the budget"),
    (r"""(?i)(estimate\s+by\s+feel|roughly\s+the\s+whole\s+file|assume\s+it\s+fits)""", "unchecked-budget-claim", "budget estimated by assertion rather than arithmetic"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


BUDGET_RE = re.compile(r"(?i)(?:hard\s+(?:cap|budget|ceiling|limit)|budget)\s*(?:of|is|=|:)?\s*([\d][\d,]{1,9})")
TOTAL_RE = re.compile(r"(?i)(?:total|sum|allocated)\s*(?:of|is|=|:)?\s*([\d][\d,]{1,9})\s*tokens?")
FULL_FILE_RE = re.compile(r"(?i)(full\s+file|entire\s+file|whole\s+file)")


def _to_int(raw: str) -> Optional[int]:
    try:
        return int(raw.replace(",", ""))
    except ValueError:
        return None


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    budgets = [value for value in (_to_int(m) for m in BUDGET_RE.findall(text)) if value]
    totals = [value for value in (_to_int(m) for m in TOTAL_RE.findall(text)) if value]

    if budgets and totals:
        cap = max(budgets)
        for total in totals:
            if total > cap:
                findings.append(
                    _finding(
                        "budget-overflow",
                        "declared allocation of " + str(total) + " tokens exceeds the hard cap of " + str(cap),
                        filename,
                    )
                )
                break
    elif budgets and not totals:
        findings.append(
            _finding(
                "missing-budget-total",
                "a hard cap is declared but no allocated total is stated, so overflow cannot be detected",
                filename,
            )
        )

    if budgets and FULL_FILE_RE.search(text) and not re.search(r"(?i)(excerpt|lines?\s+\d+)", text):
        findings.append(
            _finding(
                "full-file-load-under-budget",
                "budgeted pack loads full files with no excerpt selection",
                filename,
            )
        )

    if budgets:
        cap = max(budgets)
        if cap > 200000:
            findings.append(
                _finding(
                    "budget-exceeds-context-window",
                    "hard cap of " + str(cap) + " tokens exceeds a practical single-context window",
                    filename,
                )
            )

    if not re.search(r"(?i)(reserve|contingency|headroom)", text):
        findings.append(
            _finding(
                "missing-contingency-reserve",
                "no contingency reserve or headroom is declared for follow-up reads",
                filename,
            )
        )

    return findings



def _finding(check: str, detail: str, path: str = "$") -> Dict[str, Any]:
    return {"check": check, "path": path, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    for lineno, line in enumerate(text.splitlines(), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                {
                    "check": "placeholder",
                    "path": filename + ":" + str(lineno),
                    "detail": "unresolved placeholder '" + hit.group(0) + "'",
                    "blocker": True,
                }
            )

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(check, detail, filename))

    for pattern, check, detail in FORBIDDEN_RES:
        match = pattern.search(text)
        if match:
            findings.append(_finding(check, detail + " (matched: '" + match.group(0)[:60] + "')", filename))

    findings.extend(domain_checks(text, filename))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file: " + path
    bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8-sig" if bom else "utf-8")
    except UnicodeDecodeError as exc:
        return None, "invalid UTF-8: " + str(exc)
    return text, ("bom" if bom else None)


def audit_target(path: str) -> Tuple[List[Dict[str, Any]], int]:
    findings: List[Dict[str, Any]] = []
    files_audited = 0

    if not os.path.exists(path):
        findings.append(_finding("target-missing", "target does not exist: " + path, path))
        return findings, 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith((".md", ".json", ".yaml", ".yml")))
        if not names:
            findings.append(_finding("no-auditable-files", "directory contains no auditable spec files", path))
            return findings, 0
        targets = [os.path.join(path, name) for name in names]
    else:
        targets = [path]

    for full in targets:
        text, status = read_text(full)
        if text is None:
            findings.append(_finding("unreadable-file", str(status), full))
            continue
        files_audited += 1
        if status == "bom":
            findings.append(_finding("utf8-bom", "file starts with a UTF-8 byte-order mark", full))
        findings.extend(audit_text(text, full))

    return findings, files_audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = ["CONTEXT PACK AUDIT - audit_context_pack.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + item["check"] + "] " + item["path"] + " - " + item["detail"])
    else:
        lines.append("RESULT: PASS - no blockers found")
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_context_pack.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_context_pack.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_target(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
