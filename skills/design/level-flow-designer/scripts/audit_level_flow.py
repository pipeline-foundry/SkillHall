#!/usr/bin/env python3
"""audit_level_flow.py

Deterministic, standard-library-only verifier for level-flow design Markdown
specs. Implements the BLOCKER checks of references/level-flow-rubric.md.

Audits a level-flow target (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * missing brief constraints, zone-by-zone plan, or fewer than 3 enumerated zones
  * missing landmark, primary verb, critical path, optional path, or rejoin
  * missing linked text route map
  * missing encounter cadence (teach, test, and twist or rest)
  * missing checkpoint, restored retry state, or recovery rationale
  * missing lost-player, bypassed-encounter, or stranded-checkpoint stress test
  * missing assumptions/open questions or paper-playtest checklist

WARN advisories (non-blocking): missing numeric playtime, missing sightline,
missing introduce-before-combine statement.

CLI: python audit_level_flow.py <target.md> [--format {text,json}] [--dry-run]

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
ZONE_NUMBER_RE = re.compile(r"(?i)\bzone\s*([1-5])\b")
ROUTE_LINK_RE = re.compile(r"(?:->|-->|=>|\u2192)")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(brief\s*:|constraints?\s*:|target\s+(playtime|duration)|must[- ]see|forbidden)",
     "missing-brief-constraints",
     "no brief constraints (fantasy, target playtime, must-see beats, or forbidden content)"),
    (r"(?i)(zone[- ]by[- ]zone|zones?\s+table|\bzone\s*1\b)",
     "missing-zone-flow",
     "no zone-by-zone flow plan"),
    (r"(?i)\blandmark\b",
     "missing-landmark",
     "no orientation landmark named"),
    (r"(?i)(\bverb\b|primary\s+(verb|action))",
     "missing-primary-verb",
     "no primary player verb named per zone"),
    (r"(?i)(critical\s+path|main\s+(route|path))",
     "missing-critical-path",
     "no critical path specified"),
    (r"(?i)(optional\s+(path|route|branch|shortcut)|side\s+(path|route))",
     "missing-optional-path",
     "no optional path specified"),
    (r"(?i)(rejoin|re-?join|merges?\s+(back\s+)?(into|at|with)|joins?\s+(back\s+)?(to|at|the))",
     "missing-rejoin",
     "no join or rejoin point for the optional path"),
    (r"(?i)(route\s+map|flow\s+map|path\s+map)",
     "missing-route-map",
     "no text route map showing critical and optional paths"),
    (r"(?i)(cadence|encounter\s+beat|teach,\s*test)",
     "missing-encounter-cadence",
     "no encounter cadence (teach / test / twist / rest) specified"),
    (r"(?i)\bcheckpoint\b",
     "missing-checkpoint",
     "no checkpoint placement specified"),
    (r"(?i)(restore[sd]?|restor(?:e|ing|ation)|reset\s+(state|to))",
     "missing-restore-state",
     "no exact state a retry restores"),
    (r"(?i)(rationale|why\s+(the\s+)?checkpoint|justification)",
     "missing-recovery-rationale",
     "no recovery rationale for checkpoint placement"),
    (r"(?i)(lost\s+player|player\s+(gets\s+)?lost)",
     "missing-lost-player-test",
     "no lost-player stress test"),
    (r"(?i)(bypass(?:ed|ing)?\s+(an?\s+)?encounter|skip(ped|ping)?\s+(an?\s+)?encounter)",
     "missing-bypass-test",
     "no bypassed-encounter stress test"),
    (r"(?i)(checkpoint\s+stranded|stranded\s+(before|at)|stranded\s+checkpoint)",
     "missing-stranded-checkpoint-test",
     "no checkpoint-stranded-before-hazard stress test"),
    (r"(?i)(assumptions?|open\s+questions?)",
     "missing-assumptions",
     "no assumptions or open questions listed"),
    (r"(?i)(paper[- ]?(play)?test|playtest\s+(check|checklist))",
     "missing-paper-playtest",
     "no paper-playtest checklist or stress-test plan"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

CADENCE_RES: Dict[str, re.Pattern] = {
    "teach": re.compile(r"(?i)\bteach(?:es|ing)?\b"),
    "test": re.compile(r"(?i)\btest(?:s|ing)?\b"),
    "twist_or_rest": re.compile(r"(?i)(\btwist\b|\brest\s+(beat|point|area|room|zone)\b|\bsafe\s+(beat|room|zone)\b)"),
}

ADVISORY_CHECKS: List[Tuple[re.Pattern, str, str]] = [
    (re.compile(r"(?i)\b\d+\s*-?\s*(?:min(?:ute)?s?|hrs?|hours?)\b"),
     "warn-no-numeric-playtime",
     "no numeric target playtime (e.g. 12-minute); cadence timing stays relative"),
    (re.compile(r"(?i)(sightline|line[- ]of[- ]sight|visible\s+from)"),
     "warn-no-sightline",
     "no sightline or visible-from orientation cue named"),
    (re.compile(r"(?i)(introduc\w+\s+.{0,60}\b(before|prior\s+to)\b|new\s+idea\s+before|teach\s+before\s+test)"),
     "warn-no-intro-before-combine",
     "no explicit statement that new ideas are introduced before being combined"),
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

    zone_numbers = set(ZONE_NUMBER_RE.findall(text))
    if len(zone_numbers) < 3:
        findings.append(_finding(
            filename, 1, "insufficient-zones",
            f"only {len(zone_numbers)} enumerated zone(s); at least 3 distinct zones are required"))

    if len(ROUTE_LINK_RE.findall(text)) < 2:
        findings.append(_finding(
            filename, 1, "missing-route-links",
            "route map has fewer than 2 path links (->, -->, =>, or arrow)"))

    missing_beats = [name for name, pat in CADENCE_RES.items() if not pat.search(text)]
    if "teach" in missing_beats or "test" in missing_beats or "twist_or_rest" in missing_beats:
        findings.append(_finding(
            filename, 1, "missing-cadence-beats",
            "cadence must name teach, test, and at least one of twist or rest; missing: "
            + ", ".join(missing_beats)))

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
                                     f"directory contains no Markdown level-flow files: {path}"))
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
        "LEVEL FLOW AUDIT — audit_level_flow.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL — {len(blockers)} blocker(s), {len(advisories)} advisory(ies)")
    else:
        lines.append(f"RESULT: PASS — no blockers found ({len(advisories)} advisory(ies))")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} — {finding['detail']}"
            )
        lines.append("")
    if advisories:
        lines.append("Advisories (WARN, non-blocking):")
        for number, finding in enumerate(advisories, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} — {finding['detail']}"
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
        "tool": "audit_level_flow.py",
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
    parser = argparse.ArgumentParser(prog="audit_level_flow.py")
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
