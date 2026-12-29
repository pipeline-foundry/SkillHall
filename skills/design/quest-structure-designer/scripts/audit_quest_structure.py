#!/usr/bin/env python3
"""audit_quest_structure.py

Deterministic, standard-library-only verifier for quest-structure design
Markdown specs. Implements the BLOCKER and WARN checks of
references/quest-structure-rubric.md.

Audits a quest spec (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM and unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * missing premise constraints, primary objective, or completion condition
  * missing prerequisites, state table, entry condition, or exit condition
  * missing optional branch, branch unlock, payoff, or rejoin
  * missing failure state, recovery route, or no-dead-end check
  * missing pacing beats, numeric beat durations, or transition links
  * missing reward link, duplicate-farming check, or assumptions
  * insufficient enumerated pacing beats or state-transition links

WARN advisories (non-blocking): missing numeric target session length,
missing risk-tier link, missing owner for open questions.

CLI: python audit_quest_structure.py <target.md> [--format {text,json}] [--dry-run]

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
BEAT_NUMBER_RE = re.compile(r"(?i)\b(?:beat|stage|step|phase)\s*([1-9])\b")
TRANSITION_LINK_RE = re.compile(r"(?:->|-->|=>|\u2192)")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(premise|player\s+fantasy|constraints?\s*:|target\s+(session\s+)?(duration|length)|mechanics?|forbidden)",
     "missing-premise-constraints",
     "no premise constraints (premise, target duration, content limits, or mechanics)"),
    (r"(?i)(primary\s+objective|main\s+objective|quest\s+goal|objective\s*:)",
     "missing-primary-objective",
     "no primary objective or quest goal stated"),
    (r"(?i)(completion\s+condition|success\s+condition|done\s+when|complete[sd]?\s+when|win\s+condition|observable\s+completion)",
     "missing-completion-condition",
     "no observable completion condition for the primary objective"),
    (r"(?i)(prerequisite|pre-?req|entry\s+lock|required\s+(prior|before)|unlock\s+condition)",
     "missing-prerequisites",
     "no prerequisites or entry locks stated"),
    (r"(?i)(state\s+table|objective\s+table|state\s+transition|state\s+map|quest\s+state)",
     "missing-state-table",
     "no state table or linked state-transition map"),
    (r"(?i)(\bentry\s+condition\b|enters?\s+(?:the\s+)?(?:state|node|stage|branch))",
     "missing-entry-condition",
     "no explicit entry condition for states or branches"),
    (r"(?i)(\bexit\s+condition\b|exits?\s+(?:the\s+)?(?:state|node|stage|branch)|leave[sd]?\s+(?:the\s+)?(?:state|branch))",
     "missing-exit-condition",
     "no explicit exit condition for states or branches"),
    (r"(?i)(optional\s+(branch|path|route)|side\s+(branch|path)|branch\s+option)",
     "missing-optional-branch",
     "no optional branch specified"),
    (r"(?i)(branch\s+unlock|unlock(?:s|ed)?\s+(?:the\s+)?(?:branch|optional)|unlocked\s+by|unlock\s+by|branch\s+trigger)",
     "missing-branch-unlock",
     "no explicit unlock or trigger condition for the optional branch"),
    (r"(?i)(branch\s+payoff|payoff|branch\s+reward|effect\s+on\s+(?:the\s+)?main\s+path|branch\s+consequence)",
     "missing-branch-payoff",
     "no branch payoff or effect on the main path"),
    (r"(?i)(rejoin|re-?join|merges?\s+(?:back\s+)?(?:into|at|with)|returns?\s+to\s+(?:the\s+)?main\s+path|re-?integrat)",
     "missing-branch-rejoin",
     "no rejoin point back to the main path for the optional branch"),
    (r"(?i)(failure\s+state|fail\s+state|failure\s+condition|fail\s+condition|failure\s+case)",
     "missing-failure-state",
     "no explicit failure state or fail condition"),
    (r"(?i)(recovery|retry|alternate\s+approach|fallback|partial\s+progress|restart\s+from)",
     "missing-recovery-route",
     "no recovery route (retry, alternate approach, or partial progress)"),
    (r"(?i)(no\s+dead\s+end|dead[- ]?end\s+check|no\s+soft[- ]?lock|soft[- ]?lock\s+check|never\s+(?:soft[- ]?lock|strand)|remains\s+completable)",
     "missing-no-dead-end",
     "no explicit no-dead-end or soft-lock prevention check"),
    (r"(?i)(pacing|beat\s+list|beat\s+table|paced\s+beat)",
     "missing-pacing-beats",
     "no enumerated pacing beats or stage list"),
    (r"(?i)\b\d+\s*-?\s*(?:min(?:ute)?s?|hrs?|hours?)\b",
     "missing-beat-durations",
     "no numeric time estimates on pacing beats"),
    (r"(?i)(reward\s+link|reward\s+tie|links?\s+rewards?\s+to|rewards?\s+(?:tied|scaled|linked)\s+to|progression|quest\s+reward)",
     "missing-reward-link",
     "no reward link to challenge, risk, or progression"),
    (r"(?i)(duplicate\s+farming|farm(?:ing)?\s+(?:check|risk|loop|guard|exploit)|replay\s+guard|repeatable\s+reward|no\s+(?:duplicate|repeat)\s+reward|one[- ]time\s+reward)",
     "missing-farming-check",
     "no duplicate-farming or repeatable-reward check"),
    (r"(?i)(assumptions?|open\s+questions?|unknowns?)",
     "missing-assumptions",
     "no assumptions or open questions listed"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

ADVISORY_CHECKS: List[Tuple[re.Pattern, str, str]] = [
    (re.compile(r"(?i)(target\s+(?:session\s+)?(?:duration|length)|session\s+length|total\s+(?:duration|time)|quest\s+duration|\b\d+\s*-?\s*min(?:ute)?\s*(?:side\s+)?quest\b)"),
     "warn-no-numeric-target-duration",
     "no target session length stated (e.g. 20-minute quest)"),
    (re.compile(r"(?i)(risk\s+tier|high[- ]risk|low[- ]risk|risk[- ]to[- ]reward|scaled\s+(?:to|by)\s+risk)"),
     "warn-no-risk-tier",
     "no explicit risk-tier link between challenge and reward"),
    (re.compile(r"(?i)(owner\s*:|confirm\s+with|design\s+lead|quest\s+lead|owned\s+by)"),
     "warn-no-owner-for-open-questions",
     "no owner assigned to open questions or assumptions"),
]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": "BLOCKER" if blocker else "WARN",
        "blocker": blocker,
    }


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    if has_bom:
        findings.append(_finding(
            filename, 1, "utf8-bom",
            "file starts with a UTF-8 BOM; must be UTF-8 without BOM"))

    for lineno, line in enumerate(text.split("\n"), 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append(_finding(
                filename, lineno, "placeholder",
                f"unresolved placeholder '{placeholder.group(0)}'"))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))

    beat_numbers = set(BEAT_NUMBER_RE.findall(text))
    if len(beat_numbers) < 3:
        findings.append(_finding(
            filename, 1, "insufficient-beats",
            f"only {len(beat_numbers)} enumerated pacing beat(s); at least 3 are required"))

    link_count = len(TRANSITION_LINK_RE.findall(text))
    if link_count < 2:
        findings.append(_finding(
            filename, 1, "missing-transition-links",
            "state-transition map has fewer than 2 links (->, -->, =>, or arrow)"))

    for pattern, check, detail in ADVISORY_CHECKS:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, blocker=False))
    return findings


def read_file(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    if has_bom:
        raw = raw[3:]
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
                                     f"directory contains no Markdown quest specs: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, has_bom = read_file(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file as UTF-8: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        text, has_bom = read_file(path)
        if text is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file as UTF-8: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    advisories = [f for f in findings if not f.get("blocker")]
    lines = [
        "QUEST STRUCTURE AUDIT - audit_quest_structure.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s), {len(advisories)} advisory(ies)")
    else:
        lines.append(f"RESULT: PASS - no blockers found ({len(advisories)} advisory(ies))")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
        lines.append("")
    if advisories:
        lines.append("Advisories (WARN, non-blocking):")
        for number, finding in enumerate(advisories, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
        lines.append("")
    if not blockers:
        lines.append("No blockers found. PASS.")
        lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    advisories = [f for f in findings if not f.get("blocker")]
    payload = {
        "tool": "audit_quest_structure.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(advisories),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_quest_structure.py")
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
