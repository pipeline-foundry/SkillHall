#!/usr/bin/env python3
"""audit_cascade_spec.py

Deterministic, standard-library-only verifier for model fallback cascade specs.
Implements the BLOCKER checks of references/cascade-design-rubric.md.

Audits a cascade spec (Markdown file or directory of Markdown files) for:

  * missing task contract (schema or acceptance check)
  * missing error classification (retryable / escalation-worthy / terminal)
  * missing cascade steps (primary and fallback)
  * missing validation gate before acceptance or escalation
  * missing numeric maximum-attempts cap per model
  * missing cascade depth or total-attempt cap
  * missing circuit breaker for repeated provider errors
  * missing per-request cost ceiling and currency figure
  * missing monotonic escalation order / no-return rule
  * missing worked failure simulation
  * missing terminal degradation behavior
  * missing SAFE / AT_RISK / [UNRESOLVED] status tag
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM in the audited file

CLI: python audit_cascade_spec.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error. Read-only: never mutates the target. Python 3.10+,
stdlib imports only, no network.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

BOM_MARKER = b"\xef\xbb\xbf"
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, str, List[str]]] = [
    (
        "missing-task-contract",
        "no task contract naming an output schema or acceptance check",
        [r"(?i)(task\s+contract|output\s+schema|acceptance\s+check)"],
    ),
    (
        "missing-error-classification",
        "errors not classified as retryable, escalation-worthy, and terminal",
        [r"(?i)retryable", r"(?i)escalation[- ]worthy", r"(?i)\bterminal\b"],
    ),
    (
        "missing-cascade-steps",
        "no primary step plus fallback step inventory",
        [
            r"(?im)(primary|step\s*1|^\|\s*1\s*\|)",
            r"(?im)(fallback|step\s*2|secondary|^\|\s*2\s*\|)",
        ],
    ),
    (
        "missing-validation-gate",
        "no validation gate between model output and acceptance or escalation",
        [r"(?i)(validation\s+gate|schema\s+(?:validation|gate))"],
    ),
    (
        "missing-retry-cap",
        "no maximum-attempts cap per model",
        [r"(?i)(max(?:imum)?\s+attempts|attempts?\s+(?:cap|limit|budget))"],
    ),
    (
        "missing-numeric-attempts",
        "attempt cap stated without a numeric value",
        [r"(?i)(max(?:imum)?\s+attempts\s*[:=]?\s*\d|attempts?\s+(?:cap|limit|budget)\s*[:=]?\s*\d)"],
    ),
    (
        "missing-depth-cap",
        "no total cascade attempt or depth cap",
        [r"(?i)(cascade\s+(?:depth|cap|length)|total\s+(?:cascade\s+)?attempts)"],
    ),
    (
        "missing-circuit-breaker",
        "no circuit breaker for repeated provider errors",
        [r"(?i)circuit\s+breaker"],
    ),
    (
        "missing-cost-ceiling",
        "no per-request cost ceiling for worst-case spend",
        [r"(?i)(cost\s+ceiling|budget\s+ceiling|per-request\s+ceiling|worst-case\s+cost)"],
    ),
    (
        "missing-cost-figure",
        "cost ceiling stated without a currency figure",
        [r"(?:\$|USD|EUR)\s?\d"],
    ),
    (
        "missing-monotonic-order",
        "no monotonic escalation order or explicit no-return rule",
        [r"(?i)(monotonic|no\s+return|one-way|never\s+(?:routes?|returns?|escalates?)\s+(?:back|to\s+an\s+earlier))"],
    ),
    (
        "missing-worked-simulation",
        "no worked failure simulation with attempt count",
        [r"(?i)(worked\s+(?:example|simulation|walkthrough)|failure\s+walkthrough)"],
    ),
    (
        "missing-terminal-degradation",
        "no typed terminal error or explicit partial-result status",
        [r"(?i)(typed\s+error|terminal\s+(?:error|behavior|degradation)|partial\s+result)"],
    ),
    (
        "missing-status-tag",
        "no SAFE / AT_RISK / [UNRESOLVED] status tag on any claim",
        [r"(?i)(\bSAFE\b|\bAT_RISK\b|\[UNRESOLVED\])"],
    ),
]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict[str, object]:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str, has_bom: bool = False) -> List[Dict[str, object]]:
    findings: List[Dict[str, object]] = []

    if has_bom:
        findings.append(
            _finding(filename, 1, "utf-8-bom", "file starts with a UTF-8 BOM; must be UTF-8 without BOM")
        )

    for lineno, line in enumerate(text.split("\n"), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                _finding(filename, lineno, "placeholder", f"unresolved placeholder '{hit.group(0)}'")
            )

    for name, detail, patterns in REQUIRED_CHECKS:
        if any(re.search(pattern, text) is None for pattern in patterns):
            findings.append(_finding(filename, 1, name, detail))

    return findings


def read_text(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    has_bom = raw.startswith(BOM_MARKER)
    if has_bom:
        raw = raw[3:]
    try:
        return raw.decode("utf-8"), has_bom
    except UnicodeDecodeError:
        return None, has_bom


def audit_path(path: str) -> Tuple[List[Dict[str, object]], int]:
    findings: List[Dict[str, object]] = []
    files_audited = 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(
                _finding(path, 1, "no-auditable-files", f"directory contains no Markdown cascade spec: {path}")
            )
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, has_bom = read_text(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file", f"could not read as UTF-8: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full, has_bom))
        return findings, files_audited

    if not os.path.exists(path):
        findings.append(_finding(path, 1, "target-missing", f"target does not exist: {path}"))
        return findings, 0

    text, has_bom = read_text(path)
    if text is None:
        findings.append(_finding(path, 1, "unreadable-file", f"could not read as UTF-8: {path}"))
        return findings, 0
    files_audited = 1
    findings.extend(audit_text(text, path, has_bom))
    return findings, files_audited


def render_text(findings: List[Dict[str, object]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = [
        "CASCADE SPEC AUDIT - audit_cascade_spec.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  {}. [{}] {}:{} - {}".format(
                    number, finding["check"], finding["file"], finding.get("line", 1), finding["detail"]
                )
            )
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, object]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_cascade_spec.py",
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
    parser = argparse.ArgumentParser(prog="audit_cascade_spec.py")
    parser.add_argument("target", help="Cascade spec Markdown file or directory of Markdown specs")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true", help="Read-only check mode (default behavior)")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())