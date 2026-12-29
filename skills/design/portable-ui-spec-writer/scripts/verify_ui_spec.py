#!/usr/bin/env python3
"""verify_ui_spec.py

Deterministic, standard-library-only verifier for portable UI specification
Markdown. Implements the BLOCKER checks of references/ui-spec-rubric.md.

Audits a spec target (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * missing breakpoint baseline
  * missing spacing/sizing tokens (px and rem)
  * missing typography tokens (font-size, line-height, font-weight)
  * missing rem conversion basis (1rem = 16px or equivalent root statement)
  * missing interactive state matrix coverage
  * missing focus-ring definition (color/thickness/offset terms)
  * missing accessibility semantics and contrast targets
  * missing responsive reflow rules
  * missing overflow/truncation rules
  * missing localization/RTL rules
  * missing color roles with concrete hex values
  * prohibited framework component code blocks

CLI: python verify_ui_spec.py <target.md> [--format {text,json}] [--dry-run]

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
CODE_FENCE_RE = re.compile(
    r"^[ \t]*```[ \t]*(tsx|jsx|typescript|ts|javascript|js|vue|svelte|swift|swiftui|kotlin|java|dart)\b",
    re.MULTILINE,
)

# (check id, detail, required regex patterns all of which must match)
DOMAIN_CHECKS: List[Tuple[str, str, List[str]]] = [
    (
        "missing-breakpoint-baseline",
        "no reference artboard/viewport baseline with breakpoint values in px",
        [r"(?i)\b(breakpoint|artboard|viewport|reference\s+width)\b", r"\b\d+(?:\.\d+)?\s*px\b"],
    ),
    (
        "missing-spacing-tokens",
        "no explicit spacing/sizing tokens in both px and rem",
        [
            r"(?i)\b(spacing|space\s+scale|padding|gap|radius)\b",
            r"\b\d+(?:\.\d+)?\s*px\b",
            r"\b\d+(?:\.\d+)?\s*rem\b",
        ],
    ),
    (
        "missing-typography-tokens",
        "no typography tokens covering font-size, line-height, and font-weight",
        [r"(?i)\b(font-size|font\s+size|typography)\b", r"(?i)\bline-height\b", r"(?i)\bfont-weight\b"],
    ),
    (
        "missing-rem-basis",
        "no explicit rem conversion basis (for example 1rem = 16px or root base 16px)",
        [r"(?i)(1\s*rem\s*=\s*16\s*px|16\s*px[^.\n]{0,25}root|root[^.\n]{0,25}16\s*px)"],
    ),
    (
        "missing-interactive-states",
        "interactive state matrix does not cover default, hover, focus-visible, active/pressed, disabled, loading, error, and selected",
        [
            r"(?i)(state\s+matrix|interactive\s+state)",
            r"(?i)\bdefault\b",
            r"(?i)\bhover\b",
            r"(?i)focus",
            r"(?i)\bactive\b",
            r"(?i)\bdisabled\b",
            r"(?i)\bloading\b",
            r"(?i)\berror\b",
            r"(?i)\bselected\b",
        ],
    ),
    (
        "missing-focus-ring",
        "no focus ring definition with color/thickness/offset terms",
        [
            r"(?i)focus\s+ring",
            r"(?i)(thickness|ring\s+width|focus[^.\n]{0,20}width)",
            r"(?i)\boffset\b",
        ],
    ),
    (
        "missing-accessibility-semantics",
        "no accessibility semantics covering role/aria, accessible name, keyboard behavior, and 4.5:1 / 3:1 contrast targets",
        [
            r"(?i)(\brole\b|aria-[a-z]+)",
            r"(?i)(accessible\s+name|aria-label)",
            r"(?i)(keyboard|\btab\b|\benter\b)",
            r"4\.5\s*:\s*1",
            r"3\s*:\s*1",
        ],
    ),
    (
        "missing-responsive-reflow",
        "no responsive reflow/stacking rules with px breakpoint thresholds",
        [r"(?i)(reflow|stack|responsive)", r"(?i)(\b\d+\s*px\s+breakpoint|max-width|min-width|<\s*\d+\s*px)"],
    ),
    (
        "missing-overflow-truncation",
        "no overflow or truncation rules (line-clamp, ellipsis, wrap, or overflow-wrap)",
        [r"(?i)(truncat\w*|line-clamp|ellipsis|overflow-wrap|text-overflow)"],
    ),
    (
        "missing-localization-rules",
        "no localization, translation expansion, or RTL rules",
        [r"(?i)(rtl|locali[sz]ation|translation|i18n|30\s*%)"],
    ),
    (
        "missing-color-roles",
        "no color roles with concrete hex values",
        [r"(?i)\b(background|color\s+role|surface)\b", r"#[0-9a-fA-F]{3,6}\b"],
    ),
]
COMPILED_CHECKS = [
    (check, detail, [re.compile(pattern) for pattern in patterns])
    for check, detail, patterns in DOMAIN_CHECKS
]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "blocker": True,
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(
                _finding(
                    filename,
                    lineno,
                    "placeholder",
                    f"unresolved placeholder '{placeholder.group(0)}'",
                )
            )

    if CODE_FENCE_RE.search(text):
        findings.append(
            _finding(
                filename,
                1,
                "prohibited-implementation-code",
                "framework component code block found; deliver vendor-neutral spec tables instead",
            )
        )

    for check, detail, patterns in COMPILED_CHECKS:
        if not all(pattern.search(text) for pattern in patterns):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_text(path: str, findings: List[Dict]) -> Optional[str]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        findings.append(_finding(path, 1, "unreadable-file", f"could not read file: {path}"))
        return None
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(_finding(path, 1, "utf8-bom", "file contains UTF-8 BOM; must be UTF-8 without BOM"))
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(_finding(path, 1, "unreadable-file", f"file is not valid UTF-8: {path}"))
        return None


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
            text = read_text(full, findings)
            if text is None:
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing", f"target does not exist: {path}"))
            return findings, 0
        text = read_text(path, findings)
        if text is None:
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "PORTABLE UI SPEC AUDIT — verify_ui_spec.py",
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
        "tool": "verify_ui_spec.py",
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
    parser = argparse.ArgumentParser(prog="verify_ui_spec.py")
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
