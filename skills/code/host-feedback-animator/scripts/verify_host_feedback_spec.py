#!/usr/bin/env python3
"""verify_host_feedback_spec.py

Deterministic, standard-library-only verifier for host-feedback motion specs.
Implements the blocker checks of references/host-feedback-motion-rubric.md.

Blockers (fail-closed, exit 1):
  * UTF-8 BOM or non-UTF-8 bytes
  * unresolved placeholders (TBD / TODO / FIXME)
  * missing cue-trigger section
  * missing timing / duration budget section
  * missing reduced-motion fallback section
  * missing interruption / cancel path section
  * unreadable target, or a directory holding no Markdown

Advisories (reported only, never change the exit code):
  * no parseable ms/s duration
  * no named easing
  * zero-length or negative cue duration

CLI: python verify_host_feedback_spec.py <target> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS (no blockers), 1 = FAIL (blockers), 2 = usage error.
Read-only: never mutates the target; --dry-run is a no-op with CLI parity.
Python 3.10+, stdlib imports only, no network.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme)\b")

REQUIRED_SECTIONS: List[Tuple[str, str, str]] = [
    (
        "missing-cue-trigger",
        r"(?i)(cue\s*trigger|trigger\s*condition|triggers?\b)",
        "no cue trigger naming the host event or node signature that starts the animation",
    ),
    (
        "missing-timing-budget",
        r"(?i)(timing\s*budget|duration\s*budget|duration|timing)",
        "no timing or duration budget (entrance, exit, stagger, host timeout)",
    ),
    (
        "missing-reduced-motion-fallback",
        r"(?i)(prefers-reduced-motion|reduced[- ]motion)",
        "no reduced-motion fallback (instant, non-animated end state)",
    ),
    (
        "missing-interruption-cancel",
        r"(?i)(interruption|cancel|abort)",
        "no interruption or cancel path (dismissal, navigation, teardown)",
    ),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for check, pattern, detail in REQUIRED_SECTIONS]

DURATION_RE = re.compile(r"(?<![-\w])(\d+(?:\.\d+)?)\s*(ms|s)\b")
EASING_RE = re.compile(r"(?i)(cubic-bezier\(|linear\(|ease-in|ease-out|ease-in-out|\bease\b)")
ZERO_DURATION_RE = re.compile(r"(?i)(?:^|[^\d.])0\s?ms\b|-\d+(?:\.\d+)?\s?ms\b")


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool) -> Dict[str, object]:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "blocker": blocker,
    }


def audit_text(text: str, filename: str) -> List[Dict[str, object]]:
    findings: List[Dict[str, object]] = []

    for lineno, line in enumerate(text.split("\n"), 1):
        match = PLACEHOLDER_RE.search(line)
        if match:
            findings.append(
                _finding(filename, lineno, "placeholder", f"unresolved placeholder '{match.group(0)}'", True)
            )

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, True))

    if not DURATION_RE.search(text):
        findings.append(_finding(filename, 1, "no-parseable-duration", "no duration in ms or s units", False))
    if not EASING_RE.search(text):
        findings.append(_finding(filename, 1, "no-named-easing", "no named easing curve", False))
    for lineno, line in enumerate(text.split("\n"), 1):
        if ZERO_DURATION_RE.search(line):
            findings.append(_finding(filename, lineno, "degenerate-duration", "zero-length or negative duration", False))

    return findings


def read_text(path: Path) -> Tuple[Optional[str], Optional[str]]:
    try:
        raw = path.read_bytes()
    except OSError:
        return None, f"could not read file: {path}"
    if raw.startswith(b"\xef\xbb\xbf"):
        return None, f"UTF-8 BOM detected; rewrite as UTF-8 without BOM: {path}"
    try:
        return raw.decode("utf-8"), None
    except UnicodeDecodeError as exc:
        return None, f"invalid UTF-8: {exc}"


def audit_path(target: Path) -> Tuple[List[Dict[str, object]], int]:
    findings: List[Dict[str, object]] = []
    audited = 0

    if target.is_dir():
        names = sorted(item for item in target.iterdir() if item.is_file() and item.suffix.lower() == ".md")
        if not names:
            findings.append(_finding(str(target), 1, "no-auditable-files", "directory holds no Markdown spec", True))
            return findings, 0
        targets = names
    elif target.is_file():
        targets = [target]
    else:
        findings.append(_finding(str(target), 1, "target-missing", f"target does not exist: {target}", True))
        return findings, 0

    for path in targets:
        text, error = read_text(path)
        if text is None:
            findings.append(_finding(str(path), 1, "unreadable-or-bom", str(error), True))
            continue
        audited += 1
        findings.extend(audit_text(text, str(path)))

    return findings, audited


def render_text(findings: List[Dict[str, object]], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisories = [f for f in findings if not f["blocker"]]
    lines = [
        "HOST FEEDBACK MOTION SPEC AUDIT - verify_host_feedback_spec.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
        f"RESULT: {'FAIL' if blockers else 'PASS'} - {len(blockers)} blocker(s), {len(advisories)} adverse finding(s)",
        "",
    ]
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}"
            )
        lines.append("")
    if advisories:
        lines.append("Advisories (do not change the exit code):")
        for number, finding in enumerate(advisories, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}"
            )
        lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, object]], target: str, dry_run: bool, audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    payload = {
        "tool": "verify_host_feedback_spec.py",
        "target": str(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="verify_host_feedback_spec.py")
    parser.add_argument("target", help="Markdown motion-spec file or directory of Markdown specs")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true", help="Read-only check mode (no-op; audit never writes)")
    args = parser.parse_args(argv)

    findings, audited = audit_path(Path(args.target))
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
