#!/usr/bin/env python3
"""audit_review_comments.py

Deterministic, standard-library-only verifier for review-comment deliverables
(severity-labelled pull-request review output). Implements the hard checks of
references/review-comment-rubric.md.

Checks performed on a target (Markdown file or directory of Markdown files):

  * UTF-8 BOM and undecodable bytes
  * unresolved placeholders (TBD / TODO / FIXME)
  * missing severity label on any anchored comment line
  * malformed anchor (missing path or non-positive line number)
  * banned tone tokens (insults, "obviously", sarcasm markers)
  * approval / merge verbs that this skill must never emit
  * severity summary line missing

CLI: python audit_review_comments.py <target> [--format {text,json}] [--dry-run]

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

SEVERITIES = ("BLOCKING", "IMPORTANT", "NIT", "QUESTION", "NEEDS_CONSENSUS")

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme)\b")

ANCHOR_RE = re.compile(r"([A-Za-z0-9_][A-Za-z0-9_./\-]*\.[A-Za-z0-9]{1,6}):(\d+)(?=[\s|`),;])")

SEVERITY_RE = re.compile(r"(?:" + "|".join(SEVERITIES) + r")")

TONE_TOKENS = (
    "obviously",
    "as everyone knows",
    "clearly never",
    "never tested",
    "idiot",
    "stupid",
    "moron",
    "lol",
    "asinine",
)

APPROVAL_TOKENS = (
    "approved",
    "lgtm",
    "merging now",
    "merge the pull request",
    "request changes on the pr",
    "posted to github",
)

SUMMARY_RE = re.compile(r"(?i)severity\s+summary")


def add(findings: List[Dict], filename: str, line: int, check: str, detail: str) -> None:
    """Record a blocker finding."""
    findings.append(
        {
            "file": filename,
            "line": line,
            "check": check,
            "detail": detail,
            "blocker": True,
        }
    )


def audit_text(text: str, filename: str) -> List[Dict]:
    """Audit one review-comment document body and return blocker findings."""
    findings: List[Dict] = []
    lines = text.split("\n")
    anchored = 0

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            add(
                findings,
                filename,
                lineno,
                "placeholder",
                "unresolved placeholder '" + placeholder.group(0) + "'",
            )
        lowered = line.lower()
        for token in TONE_TOKENS:
            if token in lowered:
                add(
                    findings,
                    filename,
                    lineno,
                    "tone",
                    "banned tone token '" + token + "'",
                )
                break
        for token in APPROVAL_TOKENS:
            if token in lowered:
                add(
                    findings,
                    filename,
                    lineno,
                    "approval-action",
                    "review output must never claim approval or merge action ('"
                    + token
                    + "')",
                )
                break

        anchor = ANCHOR_RE.search(line)
        if anchor:
            anchored += 1
            if int(anchor.group(2)) <= 0:
                add(
                    findings,
                    filename,
                    lineno,
                    "bad-anchor",
                    "anchor line number must be positive: " + anchor.group(0),
                )
            if not SEVERITY_RE.search(line):
                add(
                    findings,
                    filename,
                    lineno,
                    "missing-severity",
                    "anchored comment '" + anchor.group(0) + "' has no severity label",
                )

    if anchored == 0:
        add(
            findings,
            filename,
            1,
            "missing-anchor",
            "no 'path/to/file.ext:line' anchored comment found",
        )
    if not SUMMARY_RE.search(text):
        add(
            findings,
            filename,
            1,
            "missing-summary",
            "no severity summary line present",
        )
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    """Return (text, error). Strips a UTF-8 BOM and reports it as an error."""
    try:
        raw = open(path, "rb").read()
    except OSError:
        return None, "could not read file: " + path
    had_bom = raw.startswith(b"\xef\xbb\xbf")
    if had_bom:
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "invalid UTF-8 encoding: " + path
    if had_bom:
        return text, "file contains UTF-8 BOM (must be UTF-8 without BOM)"
    return text, None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    """Audit a file or directory of Markdown review deliverables."""
    findings: List[Dict] = []
    audited = 0
    if os.path.isdir(path):
        names = sorted(n for n in os.listdir(path) if n.lower().endswith(".md"))
        if not names:
            add(
                findings,
                path,
                1,
                "no-auditable-files",
                "directory contains no Markdown review files: " + path,
            )
            return findings, 0
        targets = [os.path.join(path, n) for n in names]
    else:
        if not os.path.exists(path):
            add(findings, path, 1, "target-missing", "target does not exist: " + path)
            return findings, 0
        targets = [path]

    for target in targets:
        text, error = read_text(target)
        if error and text is None:
            add(findings, target, 1, "unreadable-file", error)
            continue
        if error:
            add(findings, target, 1, "utf8-bom", error)
        if text is None:
            continue
        audited += 1
        findings.extend(audit_text(text, target))
    return findings, audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    """Render the human-readable audit report."""
    lines = [
        "REVIEW COMMENT AUDIT - audit_review_comments.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if findings:
        lines.append("RESULT: FAIL - " + str(len(findings)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if findings:
        lines.append("Blockers:")
        for number, finding in enumerate(findings, 1):
            lines.append(
                "  "
                + str(number)
                + ". ["
                + finding["check"]
                + "] "
                + finding["file"]
                + ":"
                + str(finding.get("line", 1))
                + " - "
                + finding["detail"]
            )
    lines.append("")
    return "\n".join(lines)


def render_json(
    findings: List[Dict], target: str, dry_run: bool, audited: int
) -> str:
    """Render the machine-readable audit report."""
    payload = {
        "tool": "audit_review_comments.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if findings else "PASS",
        "blockers": len(findings),
        "files_audited": audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point."""
    parser = argparse.ArgumentParser(prog="audit_review_comments.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
