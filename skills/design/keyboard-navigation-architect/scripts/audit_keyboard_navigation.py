#!/usr/bin/env python3
"""audit_keyboard_navigation.py

Deterministic, standard-library-only verifier for keyboard-navigation
specification Markdown. Implements the blocker checks of
references/keyboard-navigation-rubric.md.

Audits a navigation spec target (Markdown file or directory of Markdown
files) for:

  * missing explicit tab order
  * missing roving tabindex / roving focus / active-descendant model
  * missing arrow-key model for composite widgets
  * missing scoped shortcut table
  * missing editable-field suppression rule
  * missing dialog focus trap
  * missing focus restoration to the trigger / nearest logical target
  * missing dynamic-focus rule (split, merge, delete, async, virtualized)
  * missing keyboard-only test matrix
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM encoding defect

CLI: python audit_keyboard_navigation.py <target.md> [--format {text,json}] [--dry-run]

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
    (r"(?i)tab\s+order",
     "missing-tab-order",
     "no explicit tab order per region"),
    (r"(?i)(roving\s+tabindex|roving\s+focus|active\s*-\s*descendant)",
     "missing-roving-focus",
     "no roving tabindex / roving focus / active-descendant model for composite widgets"),
    (r"(?i)arrow\s*-?\s*keys?",
     "missing-arrow-key-model",
     "no arrow-key model for composite widgets"),
    (r"(?i)(shortcut\s+scopes?|scoped\s+shortcuts?)",
     "missing-shortcut-scopes",
     "no scoped shortcut table (a scope per shortcut)"),
    (r"(?i)((suppress\w*|ignor\w*|do\s+not\s+fire)[^.\n]{0,80}(editable|typing|text\s+field|input)"
     r"|(editable|typing|text\s+field)[^.\n]{0,80}(suppress\w*|ignor\w*))",
     "missing-editable-suppression",
     "no editable-field suppression rule for shortcuts"),
    (r"(?i)(dialog[^.\n]{0,80}focus\s+trap|focus\s+trap[^.\n]{0,80}dialog)",
     "missing-dialog-focus-trap",
     "no dialog focus trap specified"),
    (r"(?i)(restor\w+\s+focus|focus\s+restoration|restore[^.\n]{0,60}(trigger\w*|focus))",
     "missing-focus-restoration",
     "no focus restoration to the trigger or nearest logical target on close"),
    (r"(?i)((split|merge|delete|async|virtualiz\w+)[^.\n]{0,120}focus"
     r"|focus[^.\n]{0,120}(split|merge|delete|async|virtualiz\w+))",
     "missing-dynamic-focus",
     "no focus movement rule for dynamic changes (split, merge, delete, async, virtualized)"),
    (r"(?i)(test\s+matrix|verification\s+matrix)",
     "missing-test-matrix",
     "no keyboard-only test/verification matrix"),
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
                "detail": "unresolved placeholder '{}'".format(placeholder.group(0)),
                "blocker": True,
            })

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_target(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    has_bom = raw.startswith(UTF8_BOM)
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None, has_bom
    return text, has_bom


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     "directory contains no Markdown specification files: {}".format(path)))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, has_bom = read_target(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         "could not read file as UTF-8: {}".format(full)))
                continue
            files_audited += 1
            if has_bom:
                findings.append(_finding(full, 1, "utf8-bom",
                                         "file starts with a UTF-8 BOM; save as UTF-8 without BOM"))
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     "target does not exist: {}".format(path)))
            return findings, 0
        text, has_bom = read_target(path)
        if text is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     "could not read file as UTF-8: {}".format(path)))
            return findings, 0
        files_audited = 1
        if has_bom:
            findings.append(_finding(path, 1, "utf8-bom",
                                     "file starts with a UTF-8 BOM; save as UTF-8 without BOM"))
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "KEYBOARD NAVIGATION AUDIT - audit_keyboard_navigation.py",
        "Target: {}".format(target),
        "Dry run: {}".format(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL - {} blocker(s)".format(len(blockers)))
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  {}. [{}] {}:{} - {}".format(
                    number, finding["check"], finding["file"], finding.get("line", 1), finding["detail"]
                )
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_keyboard_navigation.py",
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
    parser = argparse.ArgumentParser(prog="audit_keyboard_navigation.py")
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