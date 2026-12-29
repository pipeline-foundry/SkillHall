#!/usr/bin/env python3
"""audit_combat_feedback.py

Deterministic, standard-library-only verifier for combat-feedback design
Markdown specs. Implements the blocker checks of
references/combat-feedback-rubric.md.

Audits a combat-feedback target (Markdown file or directory of Markdown
files) for:

  * UTF-8 BOM
  * missing attack purpose
  * missing telegraph or fewer than two readable telegraph channels
  * missing numeric timing (seconds or ms)
  * missing universal counterplay or missing skilled answer
  * missing hit feedback (contact moment / stagger cue)
  * missing recovery window or missing whiff/block recovery variant
  * missing difficulty tier
  * missing first-exposure / paper fairness test
  * unresolved placeholders (TBD / TODO / FIXME)

CLI: python audit_combat_feedback.py <target.md> [--format {text,json}] [--dry-run]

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

CHANNEL_RES = [
    re.compile(r"(?i)\b(pose|raises?|raising|coils?|coiling|crouch(?:es|ed|ing)?|torso|turns?|turning|plants?|draws?|fists?)\b"),
    re.compile(r"(?i)\b(audio|sound|chime|tone|whine|grind|scrape|tick|thud|rising|held)\b"),
    re.compile(r"(?i)\b(colour|color|colored|red|pale|glint|ring|line|sightline|dust|flash|bright|thickens?|marker)\b"),
]

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(purpose\s*:|what it tests|combat fantasy)",
     "missing-purpose",
     "no attack purpose (what it tests / rewards) stated"),
    (r"(?i)\btelegraph\b",
     "missing-telegraph",
     "no telegraph specified"),
    (r"\d+(?:\.\d+)?\s*(?:s|ms)\b",
     "missing-timing",
     "no numeric timing in seconds or ms (wind-up, telegraph, or recovery)"),
    (r"(?i)(universal\s+(dodge|block|parry|sidestep|answer|counterplay|move)"
     r"|universal\b[^.\n]{0,60}\b(counterplay|answer)\b"
     r"|(dodge|block|sidestep)\b[^.\n]{0,40}\buniversal\b)",
     "missing-universal-counterplay",
     "no universal counterplay (first-exposure dodge/block/sidestep) named"),
    (r"(?i)(skilled\s+(parry|answer|counterplay|dodge|interrupt|response)"
     r"|(timed|precise)\s+parry|parry\s+(at|the|on)\b|interrupt\s+(during|window))",
     "missing-skilled-counterplay",
     "no skilled answer (timed parry, interrupt, or punish) named"),
    (r"(?i)(hit feedback|stagger|contact moment"
     r"|impact\b[^.\n]{0,40}\b(cue|moment|feedback))",
     "missing-hit-feedback",
     "no hit feedback (contact moment, stagger, or impact cue) specified"),
    (r"(?i)\brecovery\b",
     "missing-recovery-window",
     "no recovery window specified"),
    (r"(?i)\b(whiff|blocked|on block|parried)\b",
     "missing-whiff-block-variant",
     "no whiff/block recovery variant stated"),
    (r"(?i)(difficulty\s*(tier|level)\b|difficulty\s*:"
     r"|(first|easy|mid|medium|hard|high|low)[-\s]+difficulty)",
     "missing-difficulty-tier",
     "no difficulty tier stated"),
    (r"(?i)(first[-\s]exposure|first sight|paper\s+(fairness\s+)?test|test matrix)",
     "missing-first-exposure-test",
     "no first-exposure or paper fairness test specified"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict]:
    findings: List[Dict] = []
    if has_bom:
        findings.append(_finding(
            filename, 1, "utf8-bom",
            "file starts with a UTF-8 BOM; must be UTF-8 without BOM"))

    for lineno, line in enumerate(text.split("\n"), 1):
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

    channels = sum(1 for channel_re in CHANNEL_RES if channel_re.search(text))
    if channels < 2:
        findings.append(_finding(
            filename, 1, "missing-telegraph-channels",
            "fewer than two readable telegraph channels "
            "(pose/motion, audio, color/marker)"))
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
                                     f"directory contains no Markdown combat-feedback files: {path}"))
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
    lines = [
        "COMBAT FEEDBACK AUDIT — audit_combat_feedback.py",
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
        "tool": "audit_combat_feedback.py",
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
    parser = argparse.ArgumentParser(prog="audit_combat_feedback.py")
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
