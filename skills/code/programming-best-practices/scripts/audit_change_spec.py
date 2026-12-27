#!/usr/bin/env python3
"""Deterministic verifier for programming change specs (Quality-First v2.4).

Audits a delivered change spec for the defects a reviewer must block on:
silent error swallowing, fail-open defaults, missing boundary validation,
hardcoded credentials, dynamic execution of input, unlabelled verification
claims, unresolved placeholders, and unsafe live-data actions.

Stdlib only. No network. Read-only: never writes to the target.

Usage:
    python audit_change_spec.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers), 1 = FAIL (blocker found), 2 = I/O error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List

PLACEHOLDER_RE = re.compile(r"(?<![A-Za-z0-9_])(TBD|TODO|FIXME|XXX|PLACEHOLDER)(?![A-Za-z0-9_])")
SWALLOW_BLOCK_RE = re.compile(r"except[^\n:]*:\s*\n\s*(pass|\.\.\.)\s*(?:\n|$)")
BARE_EXCEPT_RE = re.compile(r"(?<![\w.])except\s*:")
FAIL_OPEN_RE = re.compile(r"\bor\s+(0|0\.0|\[\]|\{\}|\"\"|''|None)\b")
BOUNDARY_HINT_RE = re.compile(r"(?i)(external (input|payload|request|data)|untrusted|user input|request body|json payload|upstream payload)")
VALIDATION_RE = re.compile(r"(?i)validat")
CREDENTIAL_RE = re.compile(r"(?i)\b(password|passwd|api_key|apikey|secret|access_token|private_key)\s*=\s*[\"'][^\"'\s]{4,}[\"']")
DYNAMIC_EXEC_RE = re.compile(r"\b(eval|exec)\s*\(")
LIVE_DATA_RE = re.compile(r"(?i)(truncate\s+table|drop\s+table|delete\s+from|rm\s+-rf|git\s+push\s+--force|git\s+reset\s+--hard)")
AUTH_RE = re.compile(r"(?i)(authoriz|approval|sign-off|signoff)")
UNVERIFIED_RE = re.compile(r"\[UNVERIFIED\]")
COMMAND_RE = re.compile(r"`[^`\n]*(python|pytest|npm|pnpm|yarn|go test|cargo test|make|node|ruff|mypy)[^`\n]*`")
CLAIM_RE = re.compile(r"(?i)(\btests?\s+(pass|passes|passed|green)\b|all tests pass|\bverified\b)")
SECRET_TOKEN_RE = re.compile(r"\b(AKIA[0-9A-Z]{12,}|ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,})\b")

REQUIRED_SECTIONS = {
    "goal": r"(?im)^#{1,6}\s*.*\bgoal\b",
    "acceptance criteria": r"(?im)^#{1,6}\s*.*\bacceptance\b",
    "change summary": r"(?im)^#{1,6}\s*.*\bchange\b",
    "verification": r"(?im)^#{1,6}\s*.*\bverification\b",
    "unresolved": r"(?im)^#{1,6}\s*.*\bunresolved\b",
}

CHANGE_ROW_RE = re.compile(r"(?m)^\|\s*`?[A-Za-z0-9_./-]+\.[A-Za-z0-9]+`?\s*\|")
DIFF_SMELL_THRESHOLD = 5


def finding(severity, code, line, message):
    return {"severity": severity, "code": code, "line": line, "message": message}


def line_of(text, needle):
    idx = text.find(needle)
    if idx < 0:
        return 0
    return text.count("\n", 0, idx) + 1


def audit(text):
    findings = []

    for section, pattern in REQUIRED_SECTIONS.items():
        if not re.search(pattern, text):
            findings.append(finding("BLOCKER", "missing-section:" + section, 0,
                                    "Spec has no '" + section + "' section; the change cannot be reviewed."))

    for match in PLACEHOLDER_RE.finditer(text):
        findings.append(finding("BLOCKER", "unresolved-placeholder", line_of(text, match.group(0)),
                                "Unresolved placeholder '" + match.group(0) + "' in a spec presented for approval."))

    for match in SWALLOW_BLOCK_RE.finditer(text):
        findings.append(finding("BLOCKER", "silent-error-swallow", line_of(text, match.group(0)),
                                "Exception handler discards the failure; re-raise with context or log it."))

    for match in BARE_EXCEPT_RE.finditer(text):
        findings.append(finding("BLOCKER", "bare-except", line_of(text, match.group(0)),
                                "Bare except clause catches every failure, including interrupts."))

    for match in FAIL_OPEN_RE.finditer(text):
        findings.append(finding("BLOCKER", "fail-open-default", line_of(text, match.group(0)),
                                "Fallback value '" + match.group(0) + "' turns invalid input into plausible data; fail closed."))

    if BOUNDARY_HINT_RE.search(text) and not VALIDATION_RE.search(text):
        findings.append(finding("BLOCKER", "missing-boundary-validation", 0,
                                "Spec handles external input but never states boundary validation."))

    for match in CREDENTIAL_RE.finditer(text):
        findings.append(finding("BLOCKER", "hardcoded-credential", line_of(text, match.group(0)),
                                "Credential literal in source; supply it from configuration at runtime."))

    for match in DYNAMIC_EXEC_RE.finditer(text):
        findings.append(finding("BLOCKER", "dynamic-execution", line_of(text, match.group(0)),
                                "Dynamic execution call; never execute untrusted input as code."))

    for match in SECRET_TOKEN_RE.finditer(text):
        findings.append(finding("BLOCKER", "credential-token", line_of(text, match.group(0)),
                                "Live-looking credential token embedded in the spec."))

    if LIVE_DATA_RE.search(text) and not AUTH_RE.search(text):
        findings.append(finding("BLOCKER", "unauthorized-live-data", 0,
                                "Irreversible data action stated without an authorization record."))

    if CLAIM_RE.search(text) and not COMMAND_RE.search(text) and not UNVERIFIED_RE.search(text):
        findings.append(finding("BLOCKER", "unverifiable-verification-claim", 0,
                                "Verification claim with no command and no unlabelled-check marker."))

    rows = len(set(CHANGE_ROW_RE.findall(text)))
    if rows > DIFF_SMELL_THRESHOLD:
        findings.append(finding("WARN", "diff-scope-smell", 0,
                                "Change touches " + str(rows) + " files; state why the scope cannot be smaller."))

    if UNVERIFIED_RE.search(text):
        findings.append(finding("INFO", "unverified-checks-labelled", 0,
                                "Unrun checks are labelled; the reviewer must confirm each one later."))

    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit a programming change spec for blocking defects.")
    parser.add_argument("target", help="Path to the change spec (Markdown or text)")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--dry-run", action="store_true", help="Read-only check mode (default behaviour)")
    args = parser.parse_args(argv)

    path = Path(args.target)
    if not path.is_file():
        print("ERROR: target not found: " + str(path), file=sys.stderr)
        return 2

    raw = path.read_bytes()
    findings = []
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(finding("BLOCKER", "utf8-bom", 1, "File carries a UTF-8 BOM; save as UTF-8 without BOM."))

    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        print("ERROR: invalid UTF-8: " + str(exc), file=sys.stderr)
        return 2

    findings.extend(audit(text))

    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    result = "FAIL" if blockers else "PASS"

    if args.format == "json":
        print(json.dumps({
            "target": str(path),
            "result": result,
            "dry_run": bool(args.dry_run),
            "blocker_count": len(blockers),
            "findings": findings,
        }, indent=2))
    else:
        print("RESULT: " + result + " (blockers=" + str(len(blockers)) + ")")
        for item in findings:
            print("  " + str(item["severity"]) + " [" + str(item["code"]) + "] line " + str(item["line"]) + ": " + str(item["message"]))
        if not findings:
            print("  no findings")

    return 0 if result == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())