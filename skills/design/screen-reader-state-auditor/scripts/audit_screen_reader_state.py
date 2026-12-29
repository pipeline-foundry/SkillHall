#!/usr/bin/env python3
"""audit_screen_reader_state.py

Deterministic, standard-library-only verifier for screen-reader state audit
deliverables (Markdown). Implements the blocker checks of
references/screen-reader-state-rubric.md.

Audits an audit target (Markdown file or directory of Markdown files) for:

  * missing dynamic state inventory
  * missing live-region semantics, persistence, aria-atomic, or politeness policy
  * missing assertive reservation for urgent errors
  * missing flooding, streaming-noise, or repeat re-announcement controls
  * missing dialog focus restoration, removal focus recovery, or focus-steal rule
  * missing aria-busy or loading status announcement
  * missing finding taxonomy, remediation plan, audit receipt, or transition status
  * missing manual screen-reader check or runtime [UNRESOLVED] honesty
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM in the target file

CLI: python audit_screen_reader_state.py <target.md> [--format {text,json}] [--dry-run]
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

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(dynamic\s+state\s+inventory|state\s+inventory|transition\s+inventory|transition\s+table)",
     "missing-dynamic-state-inventory",
     "no dynamic state inventory of async transitions"),
    (r"(?i)(aria-live|role\s*=\s*[\"']?(status|alert)|role\s+(status|alert))",
     "missing-live-region-semantics",
     "no live-region semantics (aria-live or role=status/alert)"),
    (r"(?is)(persistent|pre-?existing).{0,180}(live\s+region|status\s+region)|(live\s+region|status\s+region).{0,180}(persistent|pre-?existing)",
     "missing-persistent-live-region",
     "no persistent live region present before content injection"),
    (r"(?i)aria-atomic",
     "missing-aria-atomic",
     "no aria-atomic specification for the live region"),
    (r"(?i)\bpolite\b",
     "missing-polite-announcement",
     "no polite announcement policy for routine updates"),
    (r"(?is)assertive.{0,180}(urgent|blocking|critical|error)|(urgent|blocking|critical|error).{0,180}assertive",
     "missing-assertive-reservation",
     "assertive announcements not reserved for urgent or blocking errors"),
    (r"(?i)(flood|debounce|throttl|milestone)",
     "missing-flooding-control",
     "no announcement flooding, debounce, throttle, or milestone control"),
    (r"(?is)(stream|chunk).{0,200}(debounce|milestone|completion|throttl|not\s+every)|(debounce|milestone|completion|throttl).{0,200}(stream|chunk)",
     "missing-streaming-noise-control",
     "no streaming/chunk noise control (debounce or milestone-only announcements)"),
    (r"(?is)(re-?announce|reannounce).{0,180}(clear|reset|identical|repeat|same)|(clear|reset|identical|repeat|same).{0,180}(re-?announce|reannounce)",
     "missing-repeat-reannounce",
     "no clear/reset strategy so repeated identical messages re-announce"),
    (r"(?is)(dialog|modal).{0,220}(focus\s+(is\s+)?(restored|returned)|restore\s+focus|return\s+focus)|(restore\s+focus|return\s+focus).{0,220}(dialog|modal)",
     "missing-dialog-focus-restore",
     "no dialog focus restoration to the invoking control"),
    (r"(?is)(remov|delet|re-?render).{0,220}focus.{0,220}(neighbor|container|next|previous|sibling|adjacent|fallback)|focus.{0,220}(neighbor|container|next|previous|sibling|adjacent).{0,220}(remov|delet)",
     "missing-removal-focus-recovery",
     "no focus recovery target after a focused element is removed"),
    (r"(?is)(FOCUS_STOLEN|steal\w*\s+focus|does\s+not\s+steal|do\s+not\s+steal|not\s+steal\s+focus)",
     "missing-focus-steal-rule",
     "no rule preventing async updates from stealing focus"),
    (r"(?i)aria-busy",
     "missing-aria-busy",
     "no aria-busy handling for long-running operations"),
    (r"(?is)(loading|busy|long[- ]running|progress).{0,220}(status|announc|live\s+region)|(status|announc|live\s+region).{0,220}(loading|busy|progress)",
     "missing-loading-status",
     "no loading/busy status announcement"),
    (r"(?i)\b(MISSING_LIVE_REGION|INSERTED_WITH_TEXT|WRONG_POLITENESS|ANNOUNCEMENT_FLOODING|REPEAT_NOT_REANNOUNCED|STREAM_NOISE|FOCUS_LOST_TO_BODY|FOCUS_NOT_RESTORED|FOCUS_STOLEN|BUSY_NOT_ANNOUNCED)\b",
     "missing-finding-taxonomy",
     "no finding codes from the rubric taxonomy"),
    (r"(?i)remediation",
     "missing-remediation-plan",
     "no remediation plan for findings"),
    (r"(?i)(audit\s+receipt|receipt)",
     "missing-audit-receipt",
     "no audit receipt"),
    (r"(?i)\b(PASS|FAIL|UNRESOLVED)\b",
     "missing-transition-status",
     "no PASS / FAIL / [UNRESOLVED] transition status"),
    (r"(?is)(manual|spot\s+check).{0,120}(screen[- ]reader)|screen[- ]reader.{0,120}(manual|spot\s+check)",
     "missing-manual-screen-reader-check",
     "no manual screen-reader spot check request"),
    (r"(?is)(runtime|timing).{0,180}(UNRESOLVED|unverified)|UNRESOLVED.{0,180}(runtime|timing)",
     "missing-runtime-unresolved",
     "runtime announcement timing not marked [UNRESOLVED] or unverified"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    for lineno, line in enumerate(text.split("\n"), 1):
        match = PLACEHOLDER_RE.search(line)
        if match:
            findings.append(_finding(filename, lineno, "placeholder",
                                     f"unresolved placeholder '{match.group(0)}'"))
    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_text(path: str) -> Tuple[Optional[str], bool]:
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


def audit_file(path: str) -> List[Dict]:
    text, has_bom = read_text(path)
    findings: List[Dict] = []
    if has_bom:
        findings.append(_finding(path, 1, "utf8-bom",
                                 "file contains a UTF-8 BOM; must be UTF-8 without BOM"))
    if text is None:
        findings.append(_finding(path, 1, "unreadable-file",
                                 f"could not read UTF-8 file: {path}"))
        return findings
    findings.extend(audit_text(text, path))
    return findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown audit files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            files_audited += 1
            findings.extend(audit_file(full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_file(path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "SCREEN READER STATE AUDIT — audit_screen_reader_state.py",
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
        "tool": "audit_screen_reader_state.py",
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
    parser = argparse.ArgumentParser(prog="audit_screen_reader_state.py")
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
