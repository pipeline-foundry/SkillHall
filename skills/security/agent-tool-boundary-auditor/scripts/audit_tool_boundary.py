#!/usr/bin/env python3
"""audit_tool_boundary.py

AGENT TOOL BOUNDARY AUDIT verifier.

Deterministic, standard-library-only verifier. Implements the blocker
checks of the companion rubric. Audits a target file or a directory of
Markdown/JSON/YAML/text artifacts.

Audits a tool-boundary record for:
  * wildcard or unrestricted tool permissions
  * unscoped write/exec/send grants
  * disabled confirmation on sensitive side effects
  * missing server-side tenant scope, least-privilege, or audit logging
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_tool_boundary.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. Python 3.10+, stdlib only, no network.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(TBD|TODO|FIXME|XXX|PLACEHOLDER)\b")
AUDIT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".txt", ".toml"}
TOOL_NAME = "audit_tool_boundary.py"
TOOL_LABEL = "AGENT TOOL BOUNDARY AUDIT"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)tool inventory", "missing-tool-inventory", "no tool inventory recorded"),
    ("(?i)(server-side[^\\n]{0,50}(tenant|scope|auth)|(tenant|scope)[^\\n]{0,50}server-side)", "missing-server-side-scope", "tenant/user scope is not bound server-side from authentication"),
    ("(?i)(explicit approval|confirmation gate|approval gate|preview[^\\n]{0,40}approval)", "missing-approval-gate", "no explicit approval or confirmation gate for sensitive side effects"),
    ("(?i)(least privilege|default[- ]deny)", "missing-least-privilege", "no least-privilege or default-deny statement"),
    ("(?i)(audit log|audit logging)", "missing-audit-logging", "no audit logging recorded"),
]
FORBIDDEN_LINE_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)tools?\\s*[:=]\\s*(\\*|all\\b|wildcard|unrestricted)", "wildcard-tool-permission", "wildcard or unrestricted tool permission grant"),
    ("(?i)\\b(shell|exec(script|ution)?|write|delete|send|spend)\\b[^\\n]{0,50}\\b(unrestricted|unscoped|wildcard)\\b", "unscoped-sensitive-grant", "unscoped or unrestricted sensitive tool grant"),
    ("(?i)(approval_required|confirmation_required)\\s*[:=]\\s*(false|no|none)", "confirmation-disabled", "confirmation explicitly disabled for a sensitive action"),
    ("(?i)(no confirmation (is )?(required|needed)|without (asking|confirmation)|auto-?approve)", "missing-confirmation-waiver", "sensitive action proceeds without confirmation"),
    ("(?i)(tenant|user)[^\\n]{0,40}(taken from|supplied by|from) (the )?model", "model-supplied-scope", "tenant/user scope taken from model-supplied arguments"),
]
REQUIRED_RES = [(re.compile(p), c, d) for p, c, d in REQUIRED_CHECKS]
FORBIDDEN_RES = [(re.compile(p), c, d) for p, c, d in FORBIDDEN_LINE_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "blocker": blocker, "severity": "BLOCKER" if blocker else "WARN"}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")
    for lineno, line in enumerate(lines, 1):
        m = PLACEHOLDER_RE.search(line)
        if m:
            findings.append(_finding(filename, lineno, "placeholder",
                                     "unresolved placeholder '" + m.group(0) + "'"))
        for pattern, check, detail in FORBIDDEN_RES:
            if pattern.search(line):
                findings.append(_finding(filename, lineno, check, detail))
    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    for lineno, line in enumerate(lines, 1):
        if re.search(r"(?i)\b(wildcard|unrestricted)\b", line) and re.search(r"(?i)\b(permission|access|grant|scope)s?\b", line):
            findings.append(_finding(filename, lineno, "broad-permission-grant",
                                     "broad wildcard/unrestricted permission grant"))

    return findings


def audit_file(path: Path) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    try:
        raw = path.read_bytes()
    except OSError:
        findings.append(_finding(str(path), 1, "unreadable-file",
                                 "could not read file: " + str(path)))
        return findings, 0
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(_finding(str(path), 1, "utf-8-bom",
                                 "file contains UTF-8 BOM; must be UTF-8 without BOM"))
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(_finding(str(path), 1, "invalid-utf8",
                                 "invalid UTF-8: " + str(exc)))
        return findings, 0
    findings.extend(audit_text(text, str(path)))
    return findings, 1


def audit_path(target: str) -> Tuple[List[Dict], int]:
    p = Path(target)
    findings: List[Dict] = []
    files_audited = 0
    if p.is_dir():
        names = sorted(f for f in p.iterdir()
                       if f.is_file() and f.suffix.lower() in AUDIT_SUFFIXES)
        if not names:
            findings.append(_finding(str(p), 1, "no-auditable-files",
                                     "directory contains no auditable files: " + str(p)))
            return findings, 0
        for f in names:
            fs, a = audit_file(f)
            findings.extend(fs)
            files_audited += a
    elif p.is_file():
        findings, files_audited = audit_file(p)
    else:
        findings.append(_finding(str(p), 1, "target-missing",
                                 "target does not exist: " + str(p)))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        TOOL_LABEL + " — " + TOOL_NAME,
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL — " + str(len(blockers)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS — no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + finding["check"] + "] "
                         + finding["file"] + ":" + str(finding.get("line", 1))
                         + " — " + finding["detail"])
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": TOOL_NAME,
        "target": str(Path(target).absolute()),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog=TOOL_NAME)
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
