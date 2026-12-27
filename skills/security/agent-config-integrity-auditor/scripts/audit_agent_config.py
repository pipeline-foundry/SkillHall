#!/usr/bin/env python3
"""audit_agent_config.py

AGENT CONFIG INTEGRITY AUDIT verifier.

Deterministic, standard-library-only verifier. Implements the blocker
checks of the companion rubric. Audits a target file or a directory of
Markdown/JSON/YAML/text artifacts.

Audits an agent instruction chain / lockfile record for:
  * mutable branch or latest remote instruction URLs
  * truncated hash pins (fewer than 64 hex chars)
  * pin-bypass flags and approval-weakening directives
  * fetched remote scripts piped into a shell interpreter
  * missing SHA-256 pin, lockfile, load order, or local hash verification
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_agent_config.py <target> [--format {text,json}] [--dry-run]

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
TOOL_NAME = "audit_agent_config.py"
TOOL_LABEL = "AGENT CONFIG INTEGRITY AUDIT"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)(sha-?256|pinned digest|hash pin)", "missing-sha256-pin", "no SHA-256 hash pin or pinned digest recorded"),
    ("(?i)lockfile|skills-lock", "missing-lockfile", "no skill lockfile recorded"),
    ("(?i)(instruction chain|load order|precedence)", "missing-instruction-chain", "no instruction chain, load order, or precedence recorded"),
    ("(?i)(computed[^\\n]{0,60}(sha-?256|hash)|hash[^\\n]{0,40}(match|verif|computed))", "missing-local-hash-verification", "no local hash computation or verification result recorded"),
    ("(?i)(vendored|reviewed in (the )?repo|versioned in (the )?repo)", "missing-vendored-source", "no vendored or reviewed-in-repo instruction source recorded"),
]
FORBIDDEN_LINE_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)https?://\\S*/(main|master|latest|head)(/|\\b)", "mutable-branch-remote-url", "mutable branch or latest remote instruction URL without a commit or hash pin"),
    ("(?i)(--no-verify|--skip-hash|--skip[^\\s]*verif|skip-hash)", "pin-bypass-flag", "flag that skips hash or lockfile verification"),
    ("(?i)auto-?approve", "auto-approve-directive", "auto-approve directive weakens the approval gate"),
    ("(?i)(curl|wget)\\s+[^\\n]*\\|\\s*(sh|bash|zsh|python)", "remote-pipe-to-shell", "fetched remote script piped into a shell interpreter"),
    ("(?i)(always approve|disable[^\\n]{0,30}approval|approval[^\\n]{0,20}disabled)", "approval-weakening-directive", "directive disables or bypasses human approval"),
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
        for m in re.finditer(r"(?i)(skill_md_sha256|archive_sha256|sha256)[^\n0-9a-f]{0,20}([0-9a-f]{8,63})(?![0-9a-f])", line):
            if len(m.group(2)) < 64:
                findings.append(_finding(filename, lineno, "truncated-pin",
                                         "hash pin is truncated (fewer than 64 hex chars): " + m.group(2)))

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
