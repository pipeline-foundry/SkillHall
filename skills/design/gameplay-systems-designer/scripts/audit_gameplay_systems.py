#!/usr/bin/env python3
"""audit_gameplay_systems.py

Deterministic, standard-library-only verifier for gameplay system design
specifications (Markdown or directory of Markdown files). Implements the
blocker checks of references/gameplay-systems-rubric.md.

Audits a deliverable for:
  * required brief inputs (genre, duration, hard constraint, success question)
  * repeatable core loop with loop period and exit condition
  * player verbs mapped to decisions
  * meaningful decisions with explicit trade-offs (>= 2)
  * state transitions with observable feedback (>= 3 table rows)
  * feedback/progression cues
  * smallest playable prototype slice
  * observable playtest success criteria (>= 2)
  * verifier verdict line (PASS / STOP / DEGRADED) and degraded honesty
  * UTF-8 without BOM and unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_gameplay_systems.py <target.md> [--format {text,json}] [--dry-run]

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
HEADING_RE = re.compile(r"^(#{1,4})\s+(.+?)\s*#*\s*$")
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+\S")
TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}")
VERDICT_RE = re.compile(r"(?im)^\s*Verifier:\s*(PASS|STOP|DEGRADED)\b")
BOM = b"\xef\xbb\xbf"


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": "BLOCKER" if blocker else "WARN",
        "blocker": blocker,
    }


def parse_sections(text: str) -> Tuple[Dict[str, str], Dict[str, int]]:
    """Return heading-key -> body text and heading-key -> 1-based line number."""
    sections: Dict[str, List[str]] = {}
    lines_by_heading: Dict[str, int] = {}
    current: Optional[str] = None
    for lineno, line in enumerate(text.split("\n"), 1):
        match = HEADING_RE.match(line)
        if match:
            key = re.sub(r"\s+", " ", match.group(2).strip().lower())
            current = key
            sections.setdefault(key, [])
            lines_by_heading.setdefault(key, lineno)
            continue
        if current is not None:
            sections[current].append(line)
    return {k: "\n".join(v) for k, v in sections.items()}, lines_by_heading


def find_section(
    sections: Dict[str, str],
    lines_by_heading: Dict[str, int],
    aliases: Tuple[str, ...],
) -> Tuple[Optional[str], Optional[str], int]:
    """Find the first heading containing any alias. Returns (heading, body, line)."""
    for heading, body in sections.items():
        for alias in aliases:
            if alias in heading:
                return heading, body, lines_by_heading.get(heading, 1)
    return None, None, 1


def count_items(body: str) -> int:
    count = 0
    for line in body.split("\n"):
        if TABLE_SEP_RE.match(line):
            continue
        if LIST_ITEM_RE.match(line) or TABLE_ROW_RE.match(line):
            count += 1
    return count


def has_table_rows(body: str, minimum: int = 3) -> bool:
    rows = [
        line
        for line in body.split("\n")
        if TABLE_ROW_RE.match(line) and not TABLE_SEP_RE.match(line)
    ]
    return len(rows) >= minimum


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append(
                _finding(
                    filename,
                    lineno,
                    "placeholder",
                    f"unresolved placeholder '{placeholder.group(0)}'",
                )
            )

    sections, heading_lines = parse_sections(text)

    def require_section(key: str, aliases: Tuple[str, ...], detail: str) -> Tuple[Optional[str], Optional[str]]:
        heading, body, line = find_section(sections, heading_lines, aliases)
        if heading is None:
            findings.append(_finding(filename, 1, f"missing-{key}", detail))
            return None, None
        if not body or not body.strip():
            findings.append(_finding(filename, line, f"empty-{key}", f"section '{heading}' has no content"))
            return heading, ""
        return heading, body

    # 1. Brief: genre, target duration, hard constraint, success question.
    _h, brief_body = require_section(
        "brief",
        ("brief",),
        "no explicit Brief section with supplied inputs",
    )
    if brief_body is not None:
        if not re.search(r"(?i)\b(action|platformer|strategy|simulation|puzzle|shooter|tactics|turn-based|roguelike|genre)\b", brief_body):
            findings.append(_finding(filename, 1, "brief-missing-genre", "Brief does not state a genre context"))
        if not re.search(r"(?i)(duration|minute|second|hour|turn|\b\d+\s*(?:m|s|min|sec)\b)", brief_body):
            findings.append(_finding(filename, 1, "brief-missing-duration", "Brief does not state a target session or loop duration"))
        if not re.search(r"(?i)\bconstraint\b", brief_body):
            findings.append(_finding(filename, 1, "brief-missing-constraint", "Brief does not state at least one hard constraint"))
        if not re.search(r"(?i)(success\s+question|playtest\s+question)", brief_body):
            findings.append(_finding(filename, 1, "brief-missing-success-question", "Brief does not state a playtest success question"))

    # 2. Core loop: repeatable cycle, period, exit condition.
    _h, loop_body = require_section(
        "core-loop",
        ("core loop", "gameplay loop"),
        "no explicit Core loop section",
    )
    if loop_body is not None:
        if not re.search(r"(?i)\bperiod\b", loop_body) or not re.search(r"(?i)\bexit\b", loop_body):
            findings.append(
                _finding(filename, 1, "core-loop-missing-period-exit", "Core loop must state its loop period and exit condition")
            )
        if not re.search(r"(?i)(->|\u2192|then|repeat)", loop_body):
            findings.append(
                _finding(filename, 1, "core-loop-not-cyclic", "Core loop does not show a repeatable cycle")
            )

    # 3. Player verbs: at least two verbs each with purpose/decision mapping.
    _h, verbs_body = require_section(
        "player-verbs",
        ("player verbs", "verbs"),
        "no explicit Player verbs section",
    )
    if verbs_body is not None and count_items(verbs_body) < 2:
        findings.append(
            _finding(filename, 1, "player-verbs-too-few", "Player verbs section lists fewer than two verbs")
        )

    # 4. Decisions: meaningful trade-offs, dominance check, at least two.
    _h, decisions_body = require_section(
        "decisions",
        ("decisions", "decision points"),
        "no explicit Decisions section",
    )
    if decisions_body is not None:
        if count_items(decisions_body) < 2:
            findings.append(
                _finding(filename, 1, "decisions-too-few", "Decisions section lists fewer than two meaningful decisions")
            )
        if not re.search(r"(?i)(versus|\bvs\.?\b|trade-?off|risk|reward|safer|riskier|dominant|dominance)", decisions_body):
            findings.append(
                _finding(filename, 1, "decisions-missing-tradeoff", "Decisions must state an explicit trade-off or dominance check")
            )

    # 5. State transitions: before/trigger/after/feedback table with at least three rows.
    _h, states_body = require_section(
        "state-transitions",
        ("state transitions", "state transition"),
        "no explicit State transitions section",
    )
    if states_body is not None:
        if not has_table_rows(states_body, 3):
            findings.append(
                _finding(
                    filename,
                    1,
                    "state-transitions-missing-table",
                    "State transitions must be a table with at least three transition rows",
                )
            )
        if not re.search(r"(?i)(feedback|tone|flash|sound|visual|cue|marker|prompt|summary|shown)", states_body):
            findings.append(
                _finding(
                    filename,
                    1,
                    "state-transitions-missing-feedback",
                    "State transitions do not specify observable feedback per transition",
                )
            )

    # 6. Feedback/progression.
    _h, feedback_body = require_section(
        "feedback-progression",
        ("feedback", "progression"),
        "no explicit Feedback/progression section",
    )
    if feedback_body is not None:
        if not re.search(r"(?i)(feedback|tone|flash|ring|marker|visual|audio|cue|prompt)", feedback_body):
            findings.append(
                _finding(filename, 1, "feedback-missing-cues", "Feedback section has no observable feedback cues")
            )
        if not re.search(r"(?i)(progression|mastery|upgrade|unlock|synergy|growth|learn)", feedback_body):
            findings.append(
                _finding(filename, 1, "feedback-missing-progression", "Feedback section does not describe progression or mastery")
            )

    # 7. Prototype slice: smallest playable scene.
    _h, proto_body = require_section(
        "prototype-slice",
        ("prototype slice", "prototype"),
        "no explicit Prototype slice section",
    )
    if proto_body is not None:
        if not re.search(r"(?i)(scene|room|slice|encounter|level|arena|stage|counter|map)", proto_body):
            findings.append(
                _finding(
                    filename,
                    1,
                    "prototype-slice-incomplete",
                    "Prototype slice must define the smallest playable scene or scope",
                )
            )

    # 8. Playtest success criteria: observable, at least two.
    _h, playtest_body = require_section(
        "playtest-criteria",
        ("playtest success criteria", "playtest criteria", "success criteria"),
        "no explicit Playtest success criteria section",
    )
    if playtest_body is not None:
        if count_items(playtest_body) < 2:
            findings.append(
                _finding(filename, 1, "playtest-criteria-too-few", "Provide at least two playtest success criteria")
            )
        if not re.search(r"(?i)(players?|observe|attempt|explain|choose|recover|reposition|revise|state\s+why|trade-?off)", playtest_body):
            findings.append(
                _finding(
                    filename,
                    1,
                    "playtest-criteria-not-observable",
                    "Playtest criteria are not stated as observable player signals",
                )
            )
        if re.search(r"(?i)(engagement|\bdau\b|retention\s+rate|virality|fun\s+score)", playtest_body) and not re.search(
            r"(?i)(players?|observe|attempt|explain|choose|recover|reposition|revise)", playtest_body
        ):
            findings.append(
                _finding(
                    filename,
                    1,
                    "playtest-vanity-metric",
                    "Playtest criteria rely on vanity metrics instead of observable player behavior",
                    blocker=False,
                )
            )

    # 9. Verifier verdict and degraded honesty.
    verdict_match = VERDICT_RE.search(text)
    if verdict_match is None:
        findings.append(
            _finding(filename, 1, "missing-verifier-verdict", "missing 'Verifier: PASS|STOP|DEGRADED' line")
        )
    else:
        verdict = verdict_match.group(1).upper()
        if verdict == "STOP":
            findings.append(
                _finding(filename, 1, "incomplete-stop-verdict", "deliverable declares STOP; resolve missing inputs before shipping")
            )
        elif verdict == "DEGRADED" and "[unmeasured]" not in text:
            findings.append(
                _finding(
                    filename,
                    1,
                    "degraded-missing-unmeasured-marker",
                    "DEGRADED deliverables must tag unmeasured outcomes with [unmeasured]",
                )
            )

    # Advisories (non-blocking).
    _h, risks_body, risks_line = find_section(sections, heading_lines, ("risks", "open questions"))
    if risks_body is None:
        findings.append(
            _finding(filename, 1, "missing-risks-section", "add Risks and Open questions sections", blocker=False)
        )
    return findings


def audit_file(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    if not os.path.isfile(path):
        findings.append(_finding(path, 1, "target-missing", f"target does not exist: {path}"))
        return findings, 0
    try:
        raw = open(path, "rb").read()
    except OSError:
        findings.append(_finding(path, 1, "unreadable-file", f"could not read file: {path}"))
        return findings, 0
    if raw.startswith(BOM):
        findings.append(_finding(path, 1, "utf8-bom", "file contains a UTF-8 BOM; must be UTF-8 without BOM"))
        raw = raw[len(BOM):]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(_finding(path, 1, "invalid-utf8", f"invalid UTF-8 encoding: {exc}"))
        return findings, 0
    if "\ufeff" in text:
        findings.append(_finding(path, 1, "hidden-bom-char", "hidden U+FEFF character found inside file body"))
    findings.extend(audit_text(text, path))
    return findings, 1


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(
                _finding(path, 1, "no-auditable-files", f"directory contains no Markdown spec files: {path}")
            )
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            file_findings, count = audit_file(full)
            findings.extend(file_findings)
            files_audited += count
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing", f"target does not exist: {path}"))
            return findings, 0
        findings, files_audited = audit_file(path)
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    warnings = [f for f in findings if not f.get("blocker")]
    lines = [
        "GAMEPLAY SYSTEMS AUDIT — audit_gameplay_systems.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL — {len(blockers)} blocker(s), {len(warnings)} warning(s)")
    else:
        lines.append(f"RESULT: PASS — no blockers found ({len(warnings)} warning(s))")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} — {finding['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    if warnings:
        lines.append("")
        lines.append("Warnings:")
        for number, finding in enumerate(warnings, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} — {finding['detail']}"
            )
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_gameplay_systems.py",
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
    parser = argparse.ArgumentParser(prog="audit_gameplay_systems.py")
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
