#!/usr/bin/env python3
"""audit_oauth_flow.py

Deterministic, standard-library-only verifier for OAuth/OIDC flow review reports in Markdown.
Implements the blocker checks of references/oauth-flow-rubric.md.

Audits a target (Markdown, JSON, YAML, or text file, or a directory of them) for:

  * missing PKCE (S256)
  * missing state check
  * missing nonce
  * missing exact redirect URI match
  * missing token storage rules
  * missing issuer/audience validation
  * missing refresh rotation / revocation
  * forbidden anti-patterns (wildcard redirect URI, plain PKCE)
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte order mark

CLI: python audit_oauth_flow.py <target> [--format {text,json}] [--dry-run]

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
AUDIT_SUFFIXES = (".md", ".json", ".yaml", ".yml", ".txt")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(PKCE|code_challenge|S256)",
     "missing-pkce",
     "no PKCE (code_challenge with S256) described for the authorization-code flow"),
    (r"(?i)(state\s+(?:parameter|nonce|check|validation)|bound\s+state|state\s+bound)",
     "missing-state-check",
     "no state parameter generation and callback validation described"),
    (r"(?i)nonce",
     "missing-nonce",
     "no nonce binding described where OIDC ID tokens are used"),
    (r"(?i)(exact\s+(?:redirect|match)|byte-for-byte|redirect\s+URI\s+match)",
     "missing-exact-redirect-uri",
     "no exact redirect URI match (byte-for-byte) described"),
    (r"(?i)(token\s+storage|secure\s+storage|httponly\s+cookie)",
     "missing-token-storage-rules",
     "no token storage rules described"),
    (r"(?i)(exact\s+issuer|issuer\s+(?:validation|matching)|validat\w*\s+(?:the\s+)?(?:issuer|audience)|audience\s+(?:validation|check))",
     "missing-issuer-audience-validation",
     "no exact issuer matching or audience validation described"),
    (r"(?i)(refresh\s+rotation|rotation\s+and\s+revocation|revocation)",
     "missing-refresh-rotation-revocation",
     "no refresh rotation or revocation described"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

FORBIDDEN_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)redirect[^\n]{0,60}\*",
     "wildcard-redirect-uri",
     "wildcard redirect URI matching is forbidden; require exact registered URIs"),
    (r"(?i)(code_challenge_method\s*[:=]\s*plain|PKCE[^\n]{0,30}\bplain\b)",
     "pkce-plain-downgrade",
     "plain PKCE method downgrades the challenge; require S256"),
]
FORBIDDEN_RES = [(re.compile(p), check, detail) for p, check, detail in FORBIDDEN_CHECKS]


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
                "detail": f"unresolved placeholder '{placeholder.group(0)}'",
                "blocker": True,
            })

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))

    for pattern, check, detail in FORBIDDEN_RES:
        for match in pattern.finditer(text):
            line_no = text.count("\n", 0, match.start()) + 1
            findings.append(_finding(filename, line_no, check, detail))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file"
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "invalid UTF-8"
    if has_bom:
        text = text.lstrip("\ufeff")
    return text, ("utf8-bom" if has_bom else None)


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(AUDIT_SUFFIXES))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no auditable files: {path}"))
            return findings, 0
        candidates = [os.path.join(path, name) for name in names]
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        candidates = [path]
    for full in candidates:
        if not os.path.isfile(full):
            continue
        text, error = read_text(full)
        if text is None:
            findings.append(_finding(full, 1, "unreadable-file",
                                     error or f"could not read file: {full}"))
            continue
        files_audited += 1
        if error == "utf8-bom":
            findings.append(_finding(full, 1, "utf8-bom",
                                     "file contains a UTF-8 byte order mark; save as UTF-8 without BOM"))
        findings.extend(audit_text(text, full))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "OAUTH FLOW AUDIT — audit_oauth_flow.py",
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
        "tool": "audit_oauth_flow.py",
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
    parser = argparse.ArgumentParser(prog="audit_oauth_flow.py")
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
