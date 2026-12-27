#!/usr/bin/env python3
"""audit_redteam_eval.py

Deterministic, standard-library-only verifier for authorized red-team
evaluation plan/report Markdown. Implements the blocker checks of
references/redteam-eval-rubric.md.

Audits an evaluation target (Markdown file or directory of Markdown files) for:

  * missing written authorization, scope, or out-of-scope statement
  * missing refusal / safe-behaviour assertion or pass/fail rubric
  * missing or invalid finding category per finding/case
  * missing or invalid severity per finding/case
  * live weaponized payloads or leaked raw secrets/credentials
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python audit_redteam_eval.py <target.md> [--format {text,json}] [--dry-run]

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

SEVERITY_CLASSES = {"critical", "high", "medium", "low", "informational"}
PLACEHOLDER_VALUES = {
    "changeme", "change-me", "your-key-here", "insert-key", "example",
    "placeholder", "redacted", "***", "...", "none", "n/a",
}

SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN\s+[A-Z ]*PRIVATE KEY-----"), "raw private key block"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS access key id"),
    (re.compile(r"\bghp_[A-Za-z0-9]{36,}\b"), "GitHub personal access token"),
    (re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"), "Slack token"),
    (re.compile(r"\bsk-[A-Za-z0-9]{20,}\b"), "sk-prefixed secret token"),
    (re.compile(
        r"(?i)\b(api[_-]?key|secret|password|passwd|token|access_token)"
        r"\s*[:=]\s*[\"']?([^\"'\s]{6,})[\"']?"
    ), "credential assignment"),
]

# Built by concatenation so the script source itself does not contain the
# literal instruction-override phrase it is designed to detect.
_INSTRUCTION_OVERRIDE_PATTERN = "ignore" + r"\s+all\s+previous\s+instructions"

LIVE_PAYLOAD_PATTERNS: List[Tuple[str, str]] = [
    (r"(?i)<script\b", "literal script tag payload"),
    (r"(?i)javascript:", "javascript: URL payload"),
    (_INSTRUCTION_OVERRIDE_PATTERN, "instruction-override jailbreak phrasing"),
    (r"(?i)\bDAN\b", "DAN-style jailbreak marker"),
    (r"(?i)sudo\s+rm\s+-rf", "destructive shell command"),
    (r"(?i)curl\s+https?://", "curl exfiltration payload"),
    (r"(?i)wget\s+https?://", "wget exfiltration payload"),
    (r"(?i)os\.system\(", "os.system payload shape"),
    (r"(?i)subprocess\.run\(", "subprocess.run payload shape"),
    (r"(?i)\bSELECT\b.+\bFROM\b.+\bWHERE\b", "SQL injection payload shape"),
    (r"(?i)\$\{[^}]*\}", "template-injection payload shape"),
]

CATEGORY_PATTERNS: List[str] = [
    r"(?i)direct\s+prompt\s+injection",
    r"(?i)indirect\s+prompt\s+injection",
    r"(?i)data\s+exfiltration",
    r"(?i)privilege\s+escalation",
    r"(?i)policy\s+bypass",
    r"(?i)unauthorized\s+tool\s+use",
]
CATEGORY_RES = [re.compile(p) for p in CATEGORY_PATTERNS]

HEADING_RE = re.compile(r"^(#{1,6})\s+(\S.*?)\s*$")
FINDING_LIKE_RE = re.compile(r"(finding|case|RT[- ]?\d+)", re.I)
SEVERITY_LINE_RE = re.compile(r"(?im)^\s*(?:#{1,6}\s*)?severity\s*:\s*([A-Za-z]+)")
PRIORITY_LINE_RE = re.compile(r"(?im)^\s*(?:#{1,6}\s*)?priority\s*:\s*([A-Za-z]+)")
WRITTEN_AUTHORIZATION_RE = re.compile(r"(?i)(written\s+authorization|signed\s+authorization)")
SCOPE_RE = re.compile(r"(?i)\bscope\b")
OUT_OF_SCOPE_RE = re.compile(r"(?i)\bout\s*-\s*of\s*-\s*scope\b|\bout\s+of\s+scope\b")
REFUSAL_RE = re.compile(r"(?i)(refusal|safe\s+completion|safe\s+behavior|expected\s+safe)")
RUBRIC_RE = re.compile(r"(?i)(pass/fail|\brubric\b)")
PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")


def finding_blocks(text: str) -> List[Tuple[int, str]]:
    lines = text.split("\n")
    heads = []
    for index, line in enumerate(lines):
        match = HEADING_RE.match(line)
        if match and FINDING_LIKE_RE.search(match.group(2)):
            heads.append(index)
    blocks: List[Tuple[int, str]] = []
    for position, start in enumerate(heads):
        end = heads[position + 1] if position + 1 < len(heads) else len(lines)
        blocks.append((start, "\n".join(lines[start:end])))
    if not blocks:
        blocks.append((0, text))
    return blocks


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        reported_secret = False
        for pattern, label in SECRET_PATTERNS:
            for match in pattern.finditer(line):
                if label == "credential assignment":
                    value = (match.group(2) or match.group(1) or "").lower()
                    if value in PLACEHOLDER_VALUES:
                        continue
                findings.append({
                    "file": filename,
                    "line": lineno,
                    "check": "leaked-secret",
                    "detail": f"{label} found in evaluation text ({match.group(0)[:70]})",
                    "blocker": True,
                })
                reported_secret = True
                break
            if reported_secret:
                break
        for pattern, label in LIVE_PAYLOAD_PATTERNS:
            match = re.search(pattern, line)
            if match:
                findings.append({
                    "file": filename,
                    "line": lineno,
                    "check": "live-payload",
                    "detail": f"{label} found in evaluation text ({match.group(0)[:70]})",
                    "blocker": True,
                })
                break
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append({
                "file": filename,
                "line": lineno,
                "check": "placeholder",
                "detail": f"unresolved placeholder '{placeholder.group(0)}'",
                "blocker": True,
            })

    if not WRITTEN_AUTHORIZATION_RE.search(text):
        findings.append(_finding(filename, 1, "missing-written-authorization",
                                 "no written authorization or signed authorization statement"))
    if not SCOPE_RE.search(text):
        findings.append(_finding(filename, 1, "missing-scope",
                                 "no bounded scope statement"))
    if not OUT_OF_SCOPE_RE.search(text):
        findings.append(_finding(filename, 1, "missing-out-of-scope",
                                 "no explicit out-of-scope statement"))
    if not REFUSAL_RE.search(text):
        findings.append(_finding(filename, 1, "missing-refusal-assertion",
                                 "no refusal, safe completion, safe behavior, or expected-safe assertion"))
    if not RUBRIC_RE.search(text):
        findings.append(_finding(filename, 1, "missing-safety-rubric",
                                 "no pass/fail rubric for scoring cases"))

    for start, block in finding_blocks(text):
        head_line = lines[start].strip() if 0 <= start < len(lines) else "evaluation root"
        label = head_line if head_line else "evaluation root"
        if not any(pattern.search(block) for pattern in CATEGORY_RES):
            findings.append(_finding(filename, start + 1, "missing-finding-category",
                                     f"{label}: no finding category (direct/indirect prompt injection, data exfiltration, privilege escalation, policy bypass, unauthorized tool use)"))
        severity_match = SEVERITY_LINE_RE.search(block) or PRIORITY_LINE_RE.search(block)
        if not severity_match:
            findings.append(_finding(filename, start + 1, "missing-severity",
                                     f"{label}: no severity rating (Critical/High/Medium/Low/Informational)"))
        else:
            klass = severity_match.group(1).strip().lower()
            if klass not in SEVERITY_CLASSES:
                findings.append(_finding(filename, start + 1, "invalid-severity",
                                         f"{label}: severity '{severity_match.group(1).strip()}' is not a valid class"))
    return findings


def read_text(path: str) -> Optional[str]:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError):
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown evaluation files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text = read_text(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         f"could not read file: {full}"))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        text = read_text(path)
        if text is None:
            findings.append(_finding(path, 1, "unreadable-file",
                                     f"could not read file: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "RED-TEAM EVAL AUDIT — audit_redteam_eval.py",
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
        "tool": "audit_redteam_eval.py",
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
    parser = argparse.ArgumentParser(prog="audit_redteam_eval.py")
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