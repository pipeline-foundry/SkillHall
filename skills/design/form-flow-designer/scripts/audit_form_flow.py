#!/usr/bin/env python3
"""audit_form_flow.py

Deterministic, standard-library-only verifier for multi-step form flow
specifications. Implements the BLOCKER and advisory checks of
references/form-flow-rubric.md.

Audits a deliverable spec (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM and unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * missing field inventory/purpose, step flow, validation timing, error copy
  * missing input preservation, focus management, accessible labeling
  * missing save/resume, review state, submission states, duplicate-submit control,
    and session-expiry handling
  * affirmative anti-patterns (clearing input on error, generic error copy,
    validating hidden fields, hint text used as a label)

CLI: python audit_form_flow.py <target> [--format {text,json}] [--dry-run]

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
NEGATION_RE = re.compile(
    r"(?i)\b(never|do\s+not|don't|must\s+not|avoid|prevent|without|instead\s+of)\b"
)
QUALIFIER_RE = re.compile(r"(?i)(only\s+when\s+active|only\s+if\s+active|unless\s+active)")

# (pattern, check_id, detail) — whole-deliverable requirements (BLOCKER if absent).
REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(field\s+(inventory|purpose|catalog|list)|purpose\s+of\s+each\s+field|every\s+field\s+with\s+purpose)",
     "missing-field-inventory",
     "no field inventory with purpose, required/optional status, and data consumer"),
    (r"(?i)(step\s+(flow|map|group|sequence)|group(?:ed|ing)?\s+fields\s+into\s+steps|progress\s+(indicator|context)|one\s+primary\s+action\s+per\s+step)",
     "missing-step-flow",
     "no step grouping with progress context and navigation rules"),
    (r"(?i)(validation\s+(timing|rule|strategy)|inline\s+(validation|after\s+blur)|blur\s+or\s+submit|cross-field\s+(validation|error))",
     "missing-validation-timing",
     "no validation timing (inline after blur/attempt, submit summary for cross-field errors)"),
    (r"(?i)(error\s+(message|copy)|messages?\s+that\s+state\s+what\s+is\s+wrong)",
     "missing-error-copy",
     "no field-level error copy stating what is wrong and how to fix it"),
    (r"(?i)(preserv(?:e|ing|ation)\s+(?:user\s+|all\s+|entered\s+)?(?:input|values|field\s+values|entries)|retain\s+entered\s+values)",
     "missing-input-preservation",
     "no rule to preserve entered values on validation failure"),
    (r"(?i)(focus\s+(?:moves?|to|management)|move\s+focus|error\s+summary|first\s+invalid\s+field)",
     "missing-focus-management",
     "no focus management (error summary or first invalid field)"),
    (r"(?i)(accessible\s+labels?|associate\s+(?:messages?|errors?)\s+with\s+(?:fields?|inputs?)|aria-describedby|label\s+(?:and|with)\s+(?:description|hint))",
     "missing-accessible-labeling",
     "no accessible labels with programmatic error/description association"),
    (r"(?i)(save\s*(?:/|and|or)\s*resume|draft\s+saving|save\s+drafts?|resum(?:e|ing)\s+(?:at|from|a|the)\s+(?:draft|step|first))",
     "missing-save-resume",
     "no save/resume behavior (what, when, where, expiry, discard)"),
    (r"(?i)(review\s+(?:state|step|summary|screen)|editable\s+summary)",
     "missing-review-state",
     "no editable review summary before submission"),
    (r"(?i)(submission\s+states?|pending\s+state|success\s+confirmation|failure\s*/?\s*retry)",
     "missing-submission-states",
     "no pending, server-confirmed success, and failure/retry submission states"),
    (r"(?i)(duplicate\s+submission|duplicate\s+submit|double\s+submit|idempoten\w+)",
     "missing-duplicate-submit-control",
     "no duplicate-submission prevention"),
    (r"(?i)(session\s+expir\w+|expired[- ]session)",
     "missing-session-expiry-handling",
     "no expired-session recovery that preserves entries"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

# (pattern, check_id, detail) — affirmative anti-patterns, skipped on negated lines.
ANTI_PATTERN_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(clear(?:s|ing)?|wipe(?:s|ing)?)\s+(?:all\s+)?(?:fields|input|entered\s+values|form\s+data)\s+on\s+(?:validation\s+)?(?:error|failure)",
     "clears-input-on-error",
     "clearing entered values on validation failure destroys user work"),
    (r"(?i)(generic\s+error|error\s+message|show|display)\s*[:=]?\s*[\x22\x27\x60](?:invalid\s+input|error|required|bad\s+input)[\x22\x27\x60]",
     "generic-error-copy",
     "generic error copy does not state the problem and fix"),
    (r"(?i)(always\s+)?validate\s+hidden\s+(?:conditional\s+)?fields",
     "validates-hidden-fields",
     "hidden conditional fields must not be validated while inactive"),
    (r"(?i)(use|using)\s+(?:hint\s+)?placeholder\s+(?:text\s+)?as\s+(?:the\s+)?label",
     "hint-as-label",
     "hint text alone is not a persistent accessible label"),
]
ANTI_RES = [(re.compile(p), check, detail) for p, check, detail in ANTI_PATTERN_CHECKS]

# (present, required_alongside, check_id, severity, detail)
CONDITIONAL_ADVISORIES: List[Tuple[str, str, str, str, str]] = [
    (r"(?i)(backend|autosave|server-side)",
     r"(?i)(provisional|confirm|owner|open\s+question)",
     "unconfirmed-rules-not-flagged", "WARN",
     "backend/autosave rules are mentioned without provisional status or an owner"),
    (r"(?i)\bconditional\b",
     r"(?i)(reveal|hidden\s+fields?\s+only\s+when\s+active|preserve\s+previously\s+entered\s+data)",
     "conditional-rules-incomplete", "WARN",
     "conditional logic lacks reveal/hidden-validation or data-preservation rules"),
]

# (missing_pattern, check_id, severity, detail)
ABSENCE_ADVISORIES: List[Tuple[str, str, str, str]] = [
    (r"(?i)(screen\s+reader|assistive\s+technology|keyboard)",
     "missing-assistive-tech-check", "INFO",
     "no keyboard or screen-reader check noted"),
    (r"(?i)(open\s+question|unconfirmed|owner|pending\s+confirmation)",
     "missing-open-questions", "INFO",
     "no open questions, unconfirmed rules, or owners recorded"),
]

CONDITIONAL_ADVISORY_RES = [
    (re.compile(present), re.compile(alongside), check, severity, detail)
    for present, alongside, check, severity, detail in CONDITIONAL_ADVISORIES
]
ABSENCE_ADVISORY_RES = [
    (re.compile(pattern), check, severity, detail)
    for pattern, check, severity, detail in ABSENCE_ADVISORIES
]


def finding(filename: str, line: int, check: str, severity: str, detail: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "severity": severity,
        "detail": detail,
        "blocker": severity == "BLOCKER",
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append(finding(
                filename, lineno, "placeholder", "BLOCKER",
                f"unresolved placeholder '{placeholder.group(0)}'",
            ))
        if not NEGATION_RE.search(line) and not QUALIFIER_RE.search(line):
            for pattern, check, detail in ANTI_RES:
                if pattern.search(line):
                    findings.append(finding(filename, lineno, check, "BLOCKER", detail))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(finding(filename, 1, check, "BLOCKER", detail))

    for present, alongside, check, severity, detail in CONDITIONAL_ADVISORY_RES:
        if present.search(text) and not alongside.search(text):
            findings.append(finding(filename, 1, check, severity, detail))
    for pattern, check, severity, detail in ABSENCE_ADVISORY_RES:
        if not pattern.search(text):
            findings.append(finding(filename, 1, check, severity, detail))
    return findings


def read_text(path: str) -> Optional[Tuple[str, bool]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        return raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8"), has_bom
    except UnicodeDecodeError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(n for n in os.listdir(path) if n.lower().endswith(".md"))
        if not names:
            return [finding(path, 1, "no-auditable-files", "BLOCKER",
                            f"directory contains no Markdown specs: {path}")], 0
        targets = [os.path.join(path, n) for n in names]
    else:
        targets = [path]

    for full in targets:
        if not os.path.exists(full):
            findings.append(finding(full, 1, "target-missing", "BLOCKER",
                                    f"target does not exist: {full}"))
            continue
        result = read_text(full)
        if result is None:
            findings.append(finding(full, 1, "unreadable-file", "BLOCKER",
                                    f"could not read UTF-8 file: {full}"))
            continue
        text, has_bom = result
        files_audited += 1
        if has_bom:
            findings.append(finding(full, 1, "utf8-bom", "BLOCKER",
                                    "file contains a UTF-8 BOM; must be UTF-8 without BOM"))
        if "\ufeff" in text:
            findings.append(finding(full, 1, "hidden-bom", "BLOCKER",
                                    "hidden U+FEFF character inside file body"))
        findings.extend(audit_text(text, full))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    warns = [f for f in findings if f["severity"] == "WARN"]
    infos = [f for f in findings if f["severity"] == "INFO"]
    lines = [
        "FORM FLOW AUDIT — audit_form_flow.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
        f"RESULT: {'FAIL' if blockers else 'PASS'} — {len(blockers)} blocker(s), "
        f"{len(warns)} WARN, {len(infos)} INFO",
        "",
    ]
    if findings:
        lines.append("Findings:")
        for number, item in enumerate(findings, 1):
            lines.append(
                f"  {number}. [{item['severity']}] [{item['check']}] "
                f"{item['file']}:{item['line']} — {item['detail']}"
            )
    else:
        lines.append("No findings. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    warns = [f for f in findings if f["severity"] == "WARN"]
    infos = [f for f in findings if f["severity"] == "INFO"]
    payload = {
        "tool": "audit_form_flow.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(warns),
        "infos": len(infos),
        "advisories": len(warns) + len(infos),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_form_flow.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
