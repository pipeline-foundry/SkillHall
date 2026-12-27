#!/usr/bin/env python3
"""audit_offline_state.py

Deterministic, standard-library-only verifier for mobile offline state audit
deliverables. Implements every blocker check of
references/offline-state-rubric.md.

Audits a deliverable (Markdown file or directory of Markdown files) for:

  * missing interruption-window coverage (background, process death, rotation,
    network drop)
  * missing retry policy (bounded backoff, jitter, attempt cap)
  * missing idempotency and duplicate-suppression evidence
  * missing render-time cache expiry decision
  * missing conflict or merge rules with a silent-overwrite guard
  * missing recovery UX states with an exit action
  * missing severity labels on findings
  * missing scope constraint that forbids redesign
  * unresolved placeholders (TBD / TODO / FIXME)
  * UTF-8 BOM or unreadable encoding

CLI: python audit_offline_state.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, zero network.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme)\b")
BOM_BYTES = b"\xef\xbb\xbf"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(interrupt|background|process\s+death|process\s+kill|app\s+kill"
     r"|force[- ]stop|rotation|configuration\s+change|network\s+drop"
     r"|terminat|lifecycle)",
     "missing-interruption-windows",
     "no interruption-window coverage (background, process death, rotation, network drop)"),
    (r"(?i)(bounded\s+(exponential\s+)?backoff|exponential\s+backoff"
     r"|max(imum)?\s+attempt|attempt\s+(cap|limit)|retry\s+policy"
     r"|jitter)",
     "missing-retry-policy",
     "no retry policy stated (bounded backoff, jitter, attempt cap)"),
    (r"(?i)(idempoten|dedup|duplicate\s+suppress|client\s+(request\s+)?key"
     r"|correlat\w*\s+id)",
     "missing-idempotency",
     "no idempotency key or duplicate-suppression evidence"),
    (r"(?i)(render[- ]time|at\s+render|fetched[- ]at"
     r"|expir\w*|staleness|stale\s+(cache|data|entry))",
     "missing-render-time-expiry",
     "no render-time cache expiry or staleness decision"),
    (r"(?i)(conflict|merge|silent\s+overwrite|last[- ]write[- ]wins"
     r"|server\s+(side\s+)?change)",
     "missing-conflict-resolution",
     "no conflict or merge rule for offline edits (silent-overwrite guard absent)"),
    (r"(?i)(recovery\s+ux|saved\s+offline|pending\s+sync|paused"
     r"|discard|exit\s+action|retry\s+now|resume)",
     "missing-recovery-ux",
     "no recovery UX states with a visible message and exit action"),
    (r"(?i)(\bP[0-3]\b|\[blocker\]|\[warn\]|severity|prioriti[sz]ed)",
     "missing-severity-labels",
     "no severity labelling on findings (P1/P2/P3 or equivalent)"),
    (r"(?i)(no\s+(new\s+)?(redesign|architecture)|in\s*-\s*scope"
     r"|out\s*-\s*of\s*-\s*scope|must\s+not\s+change|scope\s+constraint)",
     "missing-scope-constraint",
     "no explicit scope constraint (no redesign, no backend scope)"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

MIN_DELIVERABLE_CHARS = 200


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "blocker": True,
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    """Apply every blocker check to already-decoded deliverable text."""
    findings: List[Dict] = []

    if len(text.strip()) < MIN_DELIVERABLE_CHARS:
        findings.append(_finding(filename, 1, "deliverable-too-thin",
                                 f"deliverable is under {MIN_DELIVERABLE_CHARS} characters; no audit content"))

    for lineno, line in enumerate(text.split("\n"), 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append({
                "file": filename,
                "line": lineno,
                "check": "placeholder",
                "detail": "unresolved placeholder '" + placeholder.group(0) + "'",
                "blocker": True,
            })

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_text(path: str) -> Tuple[Optional[str], bool]:
    """Return (text, has_bom). Text is None when the file is unreadable."""
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    has_bom = raw.startswith(BOM_BYTES)
    if has_bom:
        raw = raw[len(BOM_BYTES):]
    try:
        return raw.decode("utf-8"), has_bom
    except UnicodeDecodeError:
        return None, has_bom


def audit_file(path: str, findings: List[Dict]) -> bool:
    """Audit one file in place. Returns True when the file was audited."""
    text, has_bom = read_text(path)
    if has_bom:
        findings.append(_finding(path, 1, "encoding",
                                 "file contains a UTF-8 BOM; must be UTF-8 without BOM"))
    if text is None:
        findings.append(_finding(path, 1, "unreadable-file",
                                 "could not read file as UTF-8: " + path))
        return False
    findings.extend(audit_text(text, path))
    return True


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     "directory contains no Markdown deliverables: " + path))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            if audit_file(full, findings):
                files_audited += 1
        return findings, files_audited

    if not os.path.exists(path):
        findings.append(_finding(path, 1, "target-missing",
                                 "target does not exist: " + path))
        return findings, 0
    if audit_file(path, findings):
        files_audited = 1
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "OFFLINE STATE AUDIT - audit_offline_state.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  " + str(number) + ". [" + finding["check"] + "] "
                + finding["file"] + ":" + str(finding.get("line", 1))
                + " - " + finding["detail"]
            )
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_offline_state.py",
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
    parser = argparse.ArgumentParser(prog="audit_offline_state.py")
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