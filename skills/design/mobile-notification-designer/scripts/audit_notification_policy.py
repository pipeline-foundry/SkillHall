#!/usr/bin/env python3
"""audit_notification_policy.py

Deterministic, standard-library-only verifier for mobile notification policies.
Implements the blocker checks of references/notification-policy-rubric.md.

Audits a policy target (Markdown file or directory of Markdown files) for:
  * missing notification inventory / user benefit / transactional-optional split
  * missing consent model, optional-off-by-default, and withdrawal
  * missing priority tiers, channel behavior, and high-priority reservation
  * missing frequency caps, dedupe, cooldown, time-zone quiet hours, boundaries
  * missing per-category opt-out, pause/vacation, accessibility, non-color urgency
  * missing no-notification path, in-app fallback, permission-denied degradation
  * missing email/SMS consent and verification matrix tests
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM in the target file

CLI: python audit_notification_policy.py <target.md> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker); 2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.
Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)notification\s+(inventory|matrix)", "missing-notification-inventory",
     "no notification inventory or matrix"),
    (r"(?i)(user\s+benefit|user\s+value|benefit to the user)", "missing-user-benefit",
     "no explicit user benefit per notification event"),
    (r"(?i)transactional", "missing-transactional-classification",
     "no transactional versus optional classification"),
    (r"(?i)\boptional\b", "missing-optional-classification",
     "no optional notification category defined"),
    (r"(?i)(per-category consent|consent by category|separate consent|consent capture|opt-in)", "missing-consent-model",
     "no per-category consent model"),
    (r"(?i)off\s+by\s+default", "missing-optional-off-by-default",
     "optional notifications not stated off by default"),
    (r"(?i)(withdr|revok|opt-out)", "missing-consent-withdrawal",
     "no consent withdrawal or opt-out mechanism"),
    (r"(?i)time\s*-\s*sensitive", "missing-time-sensitive-tier",
     "no time-sensitive priority tier"),
    (r"(?i)(digest|silent)", "missing-digest-or-silent-tier",
     "no digest or silent priority tier"),
    (r"(?i)high\s+priority", "missing-high-priority-reservation",
     "no high-priority reservation rule"),
    (r"(?i)(channel behavior|channel behaviour|interruption|DND|focus)", "missing-channel-behavior",
     "no channel behavior or interruption rule"),
    (r"(?i)(frequency\s+cap|per-category\s+cap|rate\s+cap|\bcaps\b)", "missing-frequency-caps",
     "no frequency caps"),
    (r"(?i)dedup", "missing-dedupe",
     "no dedupe key or dedupe rule"),
    (r"(?i)cooldown", "missing-cooldown",
     "no cooldown rule"),
    (r"(?i)(time\s*zone|timezone)", "missing-timezone",
     "no per-user time zone handling"),
    (r"(?i)quiet\s+hours", "missing-quiet-hours",
     "no quiet hours policy"),
    (r"(?i)(boundary|22:00|07:00)", "missing-quiet-hours-boundary",
     "no quiet-hours boundary behavior"),
    (r"(?i)(pause|vacation)", "missing-pause-control",
     "no pause or vacation control"),
    (r"(?i)(per-category\s+opt-?out|category\s+opt-?out|per-category\s+preference)", "missing-per-category-opt-out",
     "no per-category opt-out control"),
    (r"(?i)(screen[- ]reader|accessibility)", "missing-accessibility",
     "no accessibility requirement"),
    (r"(?i)(no\s+color-only|not\s+color-only|color[- ]only|colour[- ]only|text\s+label)", "missing-non-color-urgency",
     "no non-color urgency encoding rule"),
    (r"(?i)(haptic|sound)", "missing-haptic-or-sound-alternative",
     "no sound or haptic alternative"),
    (r"(?i)(no-notification|no notification path|do not notify|suppress)", "missing-no-notification-path",
     "no no-notification path"),
    (r"(?i)in-app\s+inbox", "missing-in-app-inbox-fallback",
     "no in-app inbox fallback"),
    (r"(?i)(fallback|degrad)", "missing-fallback-policy",
     "no fallback or degradation policy"),
    (r"(?i)(permission[- ]denied|permission\s+denied|denied)", "missing-permission-denied-degradation",
     "no permission-denied degradation path"),
    (r"(?i)(email|sms)", "missing-email-sms-fallback",
     "no email or SMS fallback channel"),
    (r"(?i)(separate consent|independently consented|cost disclosure)", "missing-email-sms-consent",
     "no separate consent or cost disclosure for email/SMS"),
    (r"(?i)verification\s+matrix", "missing-verification-matrix",
     "no verification matrix"),
    (r"(?i)(opt-out\s+latency|opt out latency)", "missing-optout-latency-test",
     "no opt-out latency verification"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    for lineno, line in enumerate(text.split("\n"), 1):
        match = PLACEHOLDER_RE.search(line)
        if match:
            findings.append(_finding(filename, lineno, "placeholder",
                                     f"unresolved placeholder '{match.group(0)}'"))
    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    return findings


def read_text(path: str) -> Tuple[Optional[str], bool]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    if has_bom:
        raw = raw[3:]
    try:
        return raw.decode("utf-8"), has_bom
    except UnicodeDecodeError:
        return None, has_bom


def audit_file(path: str) -> List[Dict]:
    text, has_bom = read_text(path)
    findings: List[Dict] = []
    if has_bom:
        findings.append(_finding(path, 1, "utf8-bom",
                                 "file contains a UTF-8 BOM; must be UTF-8 without BOM"))
    if text is None:
        findings.append(_finding(path, 1, "unreadable-file",
                                 f"could not read UTF-8 file: {path}"))
        return findings
    findings.extend(audit_text(text, path))
    return findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no Markdown policy files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            files_audited += 1
            findings.extend(audit_file(full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        files_audited = 1
        findings.extend(audit_file(path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "NOTIFICATION POLICY AUDIT — audit_notification_policy.py",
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
        "tool": "audit_notification_policy.py",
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
    parser = argparse.ArgumentParser(prog="audit_notification_policy.py")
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
