#!/usr/bin/env python3
"""check_breach_notice.py

BREACH NOTICE FACT CHECK verifier.

Deterministic, standard-library-only verifier. Implements the blocker
checks of the companion rubric. Audits a target file or a directory of
Markdown/JSON/YAML/text artifacts.

Audits a draft breach/incident notice against the rubric for:
  * missing facts-as-of timestamp or incident timeline
  * unqualified affected-record counts (false precision)
  * unqualified containment or absolute no-exfiltration claims
  * speculative root cause or attribution stated as fact
  * leaked personal data (email addresses, government ids) in the draft
  * missing forensic-evidence basis or legal/comms review gate
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python check_breach_notice.py <target> [--format {text,json}] [--dry-run]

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
TOOL_NAME = "check_breach_notice.py"
TOOL_LABEL = "BREACH NOTICE FACT CHECK"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)facts as of\\s+\\d{4}-\\d{2}-\\d{2}", "missing-facts-as-of", "no 'Facts as of YYYY-MM-DD' baseline timestamp in the draft"),
    ("(?i)(timeline|discovery (date|time)|discovered on)", "missing-incident-timeline", "no incident timeline or discovery date recorded"),
    ("(?i)(forensic|evidence|investigation has confirmed|has confirmed)", "missing-evidence-basis", "no forensic/evidence basis stated for the claims"),
    ("(?i)(legal[^\\n]{0,40}review|comms[^\\n]{0,40}review|counsel[^\\n]{0,30}review|approval before (sending|release|publication))", "missing-legal-review-gate", "no legal/comms review or pre-send approval gate recorded"),
    ("(?i)(affected (records|individuals|customers|people|users|accounts)|individuals affected)", "missing-affected-scope", "no affected-records scope statement"),
]
FORBIDDEN_LINE_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)\\b\\d{3}-\\d{2}-\\d{4}\\b", "leaked-government-id", "government identifier pattern present in the draft"),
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
        low = line.lower()
        qualified = any(q in low for q in ("as of", "estimated", "approximately", "range", "under investigation", "not yet", "based on", "confirmed"))
        if re.search(r"(?i)\b\d[\d,]*\s+(customers|individuals|records|people|users|accounts)\b[^\n]{0,40}\b(affected|impacted)\b", line) and not qualified:
            findings.append(_finding(filename, lineno, "unqualified-affected-count",
                                     "affected count stated without estimate/range/as-of qualifier"))
        if re.search(r"(?i)\b(have contained|has been contained|fully contained|incident is contained)\b", line) and not any(q in low for q in ("as of", "partial", "not yet", "ongoing", "remains")):
            findings.append(_finding(filename, lineno, "unqualified-containment",
                                     "containment claimed as complete without an as-of/partial qualifier"))
        if re.search(r"(?i)\b(no data was (taken|exfiltrated|accessed)|nothing was taken|no evidence of exfiltration)\b", line) and not any(q in low for q in ("as of", "based on", "logs reviewed", "not yet", "ongoing", "cannot yet")):
            findings.append(_finding(filename, lineno, "overstated-negative",
                                     "absolute no-exfiltration claim without evidence-scope qualifier"))
        if re.search(r"(?i)\b(root cause (is|was)|caused by|attributed to|was an? .*attacker|nation-state)\b", line) and not any(q in low for q in ("not yet", "under investigation", "unconfirmed", "suspected", "no evidence")):
            findings.append(_finding(filename, lineno, "speculative-root-cause",
                                     "root cause or attribution stated as fact without investigation qualifier"))
        for m in re.finditer(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}", line):
            addr = m.group(0).lower()
            if "example." not in addr and "redacted" not in addr:
                findings.append(_finding(filename, lineno, "leaked-pii-email",
                                         "real-looking email address present in the draft: " + m.group(0)))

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
