#!/usr/bin/env python3
"""audit_usability_test_plan.py

Deterministic, standard-library-only verifier for task-based usability test
plans. Implements the BLOCKER and advisory checks of
references/usability-test-rubric.md.

Audits a deliverable test plan (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM and unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * missing research questions, participant criteria, session format, and task scenarios
  * missing success, partial-success, and failure definitions
  * missing neutral moderation, intervention rules, and observation capture
  * missing consent, recording decision, anonymization, secure storage, and retention
  * missing pilot and empirical-honesty statements
  * affirmative anti-patterns (leading task wording, evaluation questions during
    tasks, and premature success-rate or findings claims)

CLI: python audit_usability_test_plan.py <target> [--format {text,json}] [--dry-run]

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

# (pattern, check_id, detail) — whole-deliverable requirements (BLOCKER if absent).
REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(research\s+questions?|study\s+(?:goal|objective|questions?)|research\s+objectives?)",
     "missing-research-questions",
     "no research questions or study objectives stated"),
    (r"(?i)(session\s+(?:format|logistics|length|duration|schedule)|moderated\s+(?:remote\s+)?session|unmoderated\s+(?:remote\s+)?session)",
     "missing-session-format",
     "no session format or logistics (moderated/unmoderated, length, setting)"),
    (r"(?i)(participant\s+criteria|recruit(?:ment)?\s+criteria|screening\s+questions?|eligibility\s+criteria|target\s+participants?)",
     "missing-participant-criteria",
     "no participant criteria, screening questions, or recruitment boundaries"),
    (r"(?i)(task\s+scenarios?|scenario\s+(?:wording|script|list)|tasks?\s*:)",
     "missing-task-scenarios",
     "no task scenarios with a starting state and goal"),
    (r"(?i)(success\s+(?:criteria|definition|state)|define[sd]?\s+success|\bsuccess\s*:)",
     "missing-success-definition",
     "no observable success definition for tasks"),
    (r"(?i)(partial\s+(?:success|completion)|\bpartial\s*:)",
     "missing-partial-success-definition",
     "no partial-success definition (for example completing with a moderator hint)"),
    (r"(?i)(failure\s+(?:criteria|definition|state)|define[sd]?\s+failure|\bfailure\s*:)",
     "missing-failure-definition",
     "no failure definition for tasks"),
    (r"(?i)(neutral\s+(?:moderation|wording|probes?|prompts?|guide)|non[- ]leading|think[- ]aloud|verbatim)",
     "missing-neutral-moderation",
     "no neutral moderation guide, verbatim task wording, or non-leading probes"),
    (r"(?i)(intervention\s+rules?|when\s+to\s+(?:assist|intervene)|moderator\s+hint|hint\s+(?:rule|protocol|limit))",
     "missing-intervention-rules",
     "no intervention rules or moderator-hint protocol"),
    (r"(?i)(observation\s+(?:capture|notes?|log|sheet|protocol)|note[- ]taker|observer\s+fields?|capture\s+(?:notes?|observations))",
     "missing-observation-capture",
     "no observation capture fields, note-taker plan, or evidence log"),
    (r"(?i)\b(?:informed\s+)?consent\b",
     "missing-consent",
     "no informed consent requirement before participation or recording"),
    (r"(?i)(record(?:ing|ed)?|screen\s+capture|audio\s+capture|video\s+recording)",
     "missing-recording-decision",
     "no recording decision (what is captured, or why nothing is recorded)"),
    (r"(?i)(anonymi[sz]\w*|pseudonym\w*|de[- ]?identif\w*|redact\w*)",
     "missing-anonymization",
     "no anonymization or pseudonymization rule for participant data"),
    (r"(?i)(secure\s+storage|access[- ]controlled\s+storage|stored\s+(?:securely|in\s+an?\s+access)|storage\s+(?:location|access))",
     "missing-secure-storage",
     "no secure storage or access-control rule for notes and recordings"),
    (r"(?i)(retention\s+(?:period|policy|window)?|delet(?:e|ion)\s+(?:after|within|period)|destroy(?:ed)?\s+after)",
     "missing-retention-rule",
     "no retention period or deletion rule"),
    (r"(?i)(\bpilot\b|\bpiloting\b|dry[- ]run\s+(?:session|test)|rehearsal)",
     "missing-pilot",
     "no pilot or dry-run plan before real sessions"),
    (r"(?i)(not\s+empirical|findings?\s+(?:are\s+)?(?:not|pending|provisional)|before\s+(?:the\s+)?(?:planned\s+)?sessions|until\s+(?:the\s+)?(?:planned\s+)?sessions|unmeasured)",
     "missing-empirical-honesty",
     "no statement that findings are not empirical until planned sessions run"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

# (pattern, check_id, detail) — affirmative anti-patterns, skipped on negated lines.
ANTI_PATTERN_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)\b(?:click|tap|press)\s+(?:the\s+)?[a-z0-9 _-]{1,40}\b(?:button|tab|menu|link|icon)\b",
     "leading-control-instruction",
     "task wording names a control and gives away the path"),
    (r"(?i)\b(?:open|go\s+to|navigate\s+to)\s+(?:the\s+)?(?:settings|billing|admin|account|profile)\s+(?:tab|menu|page|screen)\b",
     "leading-path-instruction",
     "task wording gives a step-by-step UI path instead of a user goal"),
    (r"(?i)how\s+easy\s+(?:was\s+)?(?:that|it|this)",
     "evaluation-question-during-task",
     "asking for an ease evaluation during a task is leading and interrupts behavior"),
    (r"(?i)(findings?\s+(?:show|prove|confirm|demonstrate)|\b\d+\s*%\s*(?:success|completion)\s+rate\b|(?:expect|expects|expected|achieve|achieves|achieved|will\s+achieve)\s+\d+\s*%\s*(?:success|completion)|success\s+rate\s+(?:of|is|was)\s+\d+\s*%)",
     "premature-findings-claim",
     "claims findings or a success rate before the planned sessions occur"),
]
ANTI_RES = [(re.compile(p), check, detail) for p, check, detail in ANTI_PATTERN_CHECKS]

# (missing_pattern, check_id, severity, detail)
ABSENCE_ADVISORIES: List[Tuple[str, str, str, str]] = [
    (r"(?i)(severity\s+(?:categor|scale|class)|critical.*major.*minor)",
     "missing-issue-severity", "WARN",
     "no issue severity categories defined for observation capture"),
    (r"(?i)(contradict\w*|conflicting\s+evidence|disconfirm\w*)",
     "missing-contradicting-evidence", "WARN",
     "no rule for recording contradicting or disconfirming evidence"),
    (r"(?i)(open\s+question|unconfirmed|owner|provisional|pending)",
     "missing-open-questions", "INFO",
     "no open questions, unconfirmed items, or owners recorded"),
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
        if not NEGATION_RE.search(line):
            for pattern, check, detail in ANTI_RES:
                if pattern.search(line):
                    findings.append(finding(filename, lineno, check, "BLOCKER", detail))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(finding(filename, 1, check, "BLOCKER", detail))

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
        return (raw[3:].decode("utf-8") if has_bom else raw.decode("utf-8")), has_bom
    except UnicodeDecodeError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(n for n in os.listdir(path) if n.lower().endswith(".md"))
        if not names:
            return [finding(path, 1, "no-auditable-files", "BLOCKER",
                            f"directory contains no Markdown plans: {path}")], 0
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
        "USABILITY TEST PLAN AUDIT — audit_usability_test_plan.py",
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
        "tool": "audit_usability_test_plan.py",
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
    parser = argparse.ArgumentParser(prog="audit_usability_test_plan.py")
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
