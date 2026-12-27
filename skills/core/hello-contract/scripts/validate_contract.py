#!/usr/bin/env python3
"""Deterministic, offline skill-contract validator (Python 3.10+ stdlib only).

Validates a skill contract Markdown file, or every `*.md` file directly inside a
target directory, for:

- a contract title header (H1/H2),
- required sections: purpose/description, Output Contract, STOP/escalation rules,
- an explicit negative boundary ("Do not use for ..." / "not for" / "avoid"),
- placeholder or incomplete-content markers (TODO, TBD, FIXME, PLACEHOLDER,
  lorem ipsum, XXX).

Findings are deterministic and contain no raw secret values (none are extracted).

Exit codes:
  0 = PASS (no blockers), or --dry-run
  1 = One or more blocker findings found (fail-closed)
  2 = Usage or I/O error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

PLACEHOLDER_PATTERNS: List[Tuple[str, str]] = [
    (r"\bTODO\b", "TODO placeholder"),
    (r"\bTBD\b", "TBD placeholder"),
    (r"\bFIXME\b", "FIXME placeholder"),
    (r"\bPLACEHOLDER\b", "literal PLACEHOLDER token"),
    (r"(?i)lorem\s+ipsum", "lorem ipsum filler"),
    (r"\bXXX\b", "XXX placeholder marker"),
]

# (rule_id, pattern, severity, message)
SECTION_CHECKS: List[Tuple[str, str, str, str]] = [
    ("MISSING_TITLE_HEADER", r"^#{1,6}\s+\S", "CRITICAL", "Missing title header (H1/H2) naming the contract."),
    ("MISSING_DESCRIPTION", r"(?i)\b(?:description|purpose)\b", "CRITICAL", "Missing purpose or description section."),
    ("MISSING_OUTPUT_CONTRACT", r"(?i)output\s+contract", "CRITICAL", "Missing Output Contract section."),
    ("MISSING_STOP_RULES", r"(?i)\b(?:stop|escalate)\b", "CRITICAL", "Missing STOP/escalation rules."),
    ("MISSING_NEGATIVE_BOUNDARY", r"(?i)(?:do not use|not for|avoid(?:\s+using)?|skip when)", "CRITICAL", "Missing negative boundary ('Do not use for ...')."),
]


@dataclass
class ContractFinding:
    severity: str
    rule: str
    path: str
    line: int
    message: str


def read_text(path: Path) -> Tuple[Optional[str], Optional[str], bool]:
    """Return (text, decode_error, has_bom)."""
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return None, str(exc), has_bom
    return text, None, has_bom


def validate_contract(path: Path, rel_path: str) -> Tuple[List[ContractFinding], List[str]]:
    findings: List[ContractFinding] = []
    skipped: List[str] = []
    text, decode_error, has_bom = read_text(path)
    if decode_error is not None:
        findings.append(ContractFinding("CRITICAL", "ENCODING_ERROR", rel_path, 0, f"Invalid UTF-8 encoding: {decode_error}"))
        return findings, skipped
    if has_bom:
        findings.append(ContractFinding("CRITICAL", "UTF8_BOM", rel_path, 0, "File contains a UTF-8 BOM; must be UTF-8 without BOM."))
    lines = text.splitlines()

    def first_line_matching(pattern: str) -> Optional[int]:
        for index, line in enumerate(lines, start=1):
            if re.search(pattern, line):
                return index
        return None

    for rule_id, pattern, severity, message in SECTION_CHECKS:
        if first_line_matching(pattern) is None:
            findings.append(ContractFinding(severity, rule_id, rel_path, 0, message))

    for rule_id, message in PLACEHOLDER_PATTERNS:
        for index, line in enumerate(lines, start=1):
            if re.search(rule_id, line):
                findings.append(
                    ContractFinding("CRITICAL", "PLACEHOLDER_CONTENT", rel_path, index,
                                    f"Placeholder/incomplete content: {message} (line {index}).")
                )

    return findings, skipped


def iter_target_files(target: Path) -> Iterable[Path]:
    if target.is_file():
        yield target
        return
    for item in sorted(target.iterdir()):
        if item.is_file() and item.suffix.lower() == ".md":
            yield item


def format_text(target: str, verdict: str, dry_run: bool, counts: Dict[str, int], files_scanned: int,
                findings: List[dict]) -> str:
    lines = [
        f"Contract Validation: {target}",
        f"Verdict: {verdict} | Mode: {'dry-run' if dry_run else 'gate'}",
        f"Files scanned: {files_scanned} | CRITICAL: {counts['critical']} | total findings: {counts['total']}",
    ]
    if not findings:
        lines.append("Findings: none")
    else:
        for item in findings:
            lines.append(f"[{item['severity']}] {item['rule']} {item['path']}:{item['line']} - {item['message']}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Offline deterministic skill-contract validator.")
    parser.add_argument("target", help="Contract Markdown file or directory of *.md files to validate.")
    parser.add_argument("--dry-run", action="store_true", help="Report findings without failing exit code.")
    parser.add_argument("--format", choices=("json", "text"), default="text", help="Output format.")
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.exists():
        print(f"ERROR: Target path does not exist: {args.target}", file=sys.stderr)
        return 2

    all_findings: List[dict] = []
    files_scanned = 0
    for item in iter_target_files(target):
        rel_path = item.name
        text, decode_error, has_bom = read_text(item)
        if decode_error is not None:
            all_findings.append(asdict(ContractFinding("CRITICAL", "ENCODING_ERROR", rel_path, 0,
                                                       f"Invalid UTF-8 encoding: {decode_error}")))
            files_scanned += 1
            continue
        file_findings, _skipped = validate_contract(item, rel_path)
        all_findings.extend(asdict(f) for f in file_findings)
        files_scanned += 1

    critical = sum(1 for f in all_findings if f["severity"] == "CRITICAL")
    total = len(all_findings)
    verdict = "FAIL" if critical > 0 else "PASS"
    counts = {"critical": critical, "total": total}

    if args.format == "json":
        payload = {
            "target": str(args.target),
            "dry_run": bool(args.dry_run),
            "verdict": verdict,
            "files_scanned": files_scanned,
            "counts": counts,
            "findings": all_findings,
            "skipped": [],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_text(str(args.target), verdict, bool(args.dry_run), counts, files_scanned, all_findings))

    if args.dry_run:
        return 0
    return 1 if critical > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
