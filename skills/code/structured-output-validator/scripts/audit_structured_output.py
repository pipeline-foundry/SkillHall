#!/usr/bin/env python3
"""audit_structured_output.py

Deterministic, standard-library-only verifier for structured-output extraction
contracts (schema, parse/reject boundary, validation, bounded repair, retry
exhaustion, downstream safe use). Implements the gates of
references/structured-output-rubric.md.

Audits a deliverable spec (Markdown file, or a directory of Markdown files) for:

  * missing typed schema with required/optional semantics
  * missing unknown/null handling
  * missing strict parse and reject boundary
  * missing validation rules
  * missing bounded repair budget
  * missing retry-exhaustion path
  * missing downstream safe-use contract
  * documented coercion of missing values to zero or empty
  * unbounded retry policy
  * dynamic evaluation of model output
  * unresolved placeholders (TBD / TODO / FIXME)
  * UTF-8 BOM in the deliverable

CLI: python audit_structured_output.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no BLOCKER findings); 1 = FAIL (fail-closed on any
BLOCKER); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is accepted as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, no network.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

ASCII_BOM = b"\xef\xbb\xbf"

PLACEHOLDER_RE = re.compile(r"(?i)\b(TBD|TODO|FIXME)\b")
ZERO_COERCION_RE = re.compile(
    r"(?i)\b(fill|coerce|substitute|replace|default)\w*\b[^\n.]{0,60}"
    r"\b(missing|absent|unreadable|unknown)\b[^\n.]{0,60}"
    r"\b(with|to|by)\s+(0|0\.0+|zero|empty)"
)
UNBOUNDED_RETRY_RE = re.compile(
    r"(?i)(retry|retries|repair)\w*\b[^\n.]{0,40}"
    r"\b(indefinitely|unlimited|unbounded|forever|until\s+it\s+parses|until\s+success)"
)
DYNAMIC_EVAL_RE = re.compile(r"(?i)\b(eval|exec)\s*\(")

BLOCKER_CHECKS: Tuple[Tuple[str, Tuple[re.Pattern, ...], str], ...] = (
    (
        "missing-typed-schema",
        (re.compile(r"(?i)\bschema\b"), re.compile(r"(?i)\b(required|optional|nullable)\b")),
        "no typed schema with required/optional/nullable field semantics",
    ),
    (
        "missing-unknown-handling",
        (re.compile(r"(?i)\bunknown\b"), re.compile(r"(?i)\bnull\b")),
        "no explicit unknown/null handling distinct from a valid zero or empty value",
    ),
    (
        "missing-parse-boundary",
        (re.compile(r"(?i)\bpars(e|ed|es|ing)\b"), re.compile(r"(?i)\breject(s|ed|ing)?\b")),
        "no strict parse and reject boundary for malformed or wrong-typed output",
    ),
    (
        "missing-validation-rules",
        (re.compile(r"(?i)\bvalidat(e|ed|es|ing|ion|or)\b"),
         re.compile(r"(?i)\b(cross[- ]field|business\s+rule|range|enum)\b")),
        "no validation rules beyond a bare schema check",
    ),
    (
        "missing-bounded-repair",
        (re.compile(r"(?i)\b(repair|retry|retries)\b"),
         re.compile(r"(?i)\b(at\s+most|bounded|cap|capped|budget|maximum|max\s+attempts)\b")),
        "no bounded repair budget (attempt cap or cost ceiling)",
    ),
    (
        "missing-retry-exhaustion",
        (re.compile(r"(?i)exhaust"),
         re.compile(r"(?i)\b(human\s+review|quarantine|escalat\w*)\b")),
        "no retry-exhaustion path with typed failure and human review or quarantine",
    ),
    (
        "missing-downstream-contract",
        (re.compile(r"(?i)downstream"),
         re.compile(r"(?i)\b(fail\s+closed|typed\s+object|allowlist|schema_version)\b")),
        "no downstream safe-use contract for the validated object",
    ),
)

# Forbidden-pattern checks: a finding means the pattern MUST NOT appear.
ABSENCE_CHECKS: Tuple[Tuple[str, Tuple[re.Pattern, ...], str], ...] = (
    (
        "zero-coercion-of-missing",
        (ZERO_COERCION_RE,),
        "documented coercion of a missing or unreadable value to zero or empty",
    ),
    (
        "unbounded-retry-policy",
        (UNBOUNDED_RETRY_RE,),
        "unbounded retry/repair policy (must cap attempts)",
    ),
    (
        "dynamic-evaluation-of-output",
        (DYNAMIC_EVAL_RE,),
        "dynamic evaluation of model output is forbidden",
    ),
)

WARN_CHECKS: Tuple[Tuple[str, Tuple[re.Pattern, ...], str], ...] = (
    (
        "missing-schema-version",
        (re.compile(r"(?i)schema_version"),),
        "no schema_version on the emitted object; consumers cannot detect drift",
    ),
    (
        "missing-idempotency-key",
        (re.compile(r"(?i)idempotenc\w*"),),
        "no idempotency key; replays can duplicate downstream writes",
    ),
    (
        "missing-payload-cap",
        (re.compile(r"(?i)\b(kb|bytes|size\s+(cap|limit)|max(imum)?\s+(payload|size))\b"),),
        "no payload size cap on accepted model output",
    ),
)


def _finding(filename: str, line: int, check: str, detail: str, severity: str) -> Dict[str, object]:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": severity,
    }


def audit_text(text: str, filename: str) -> List[Dict[str, object]]:
    findings: List[Dict[str, object]] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        match = PLACEHOLDER_RE.search(line)
        if match:
            findings.append(
                _finding(
                    filename,
                    lineno,
                    "unresolved-placeholder",
                    f"unresolved placeholder '{match.group(0)}' in deliverable spec",
                    "BLOCKER",
                )
            )

    for check, patterns, detail in BLOCKER_CHECKS:
        if not all(pattern.search(text) for pattern in patterns):
            findings.append(_finding(filename, 1, check, detail, "BLOCKER"))

    for check, patterns, detail in ABSENCE_CHECKS:
        hit_line = 0
        for lineno, line in enumerate(lines, 1):
            if any(pattern.search(line) for pattern in patterns):
                hit_line = lineno
                break
        if hit_line:
            findings.append(_finding(filename, hit_line, check, detail, "BLOCKER"))

    for check, patterns, detail in WARN_CHECKS:
        if not all(pattern.search(text) for pattern in patterns):
            findings.append(_finding(filename, 1, check, detail, "WARN"))

    return findings


def read_text(path: Path) -> Optional[str]:
    try:
        raw = path.read_bytes()
    except OSError:
        return None
    if raw.startswith(ASCII_BOM):
        raw = raw[len(ASCII_BOM):]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def audit_path(target: Path) -> Tuple[List[Dict[str, object]], int]:
    findings: List[Dict[str, object]] = []
    audited = 0

    if target.is_dir():
        names = sorted(
            item for item in target.iterdir() if item.is_file() and item.suffix.lower() == ".md"
        )
        if not names:
            findings.append(
                _finding(str(target), 1, "no-auditable-files",
                         "directory contains no Markdown deliverable spec", "BLOCKER")
            )
            return findings, 0
        candidates = names
    else:
        if not target.is_file():
            findings.append(
                _finding(str(target), 1, "target-missing",
                         f"target does not exist: {target}", "BLOCKER")
            )
            return findings, 0
        candidates = [target]

    for item in candidates:
        raw_bytes = b""
        try:
            raw_bytes = item.read_bytes()
        except OSError:
            findings.append(
                _finding(str(item), 1, "unreadable-file",
                         f"could not read file: {item}", "BLOCKER")
            )
            continue
        text = read_text(item)
        if text is None:
            findings.append(
                _finding(str(item), 1, "non-utf8-encoding",
                         "file is not valid UTF-8", "BLOCKER")
            )
            continue
        if raw_bytes.startswith(ASCII_BOM):
            findings.append(
                _finding(str(item), 1, "utf8-bom-present",
                         "deliverable contains a UTF-8 BOM; save as UTF-8 without BOM", "BLOCKER")
            )
        audited += 1
        findings.extend(audit_text(text, str(item)))

    return findings, audited


def render_text(findings: Sequence[Dict[str, object]], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    lines = [
        "STRUCTURED OUTPUT CONTRACT AUDIT - audit_structured_output.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s), {len(warnings)} warning(s)")
    else:
        lines.append(f"RESULT: PASS - no blockers ({len(warnings)} warning(s))")
    lines.append("")
    for label, group in (("Blockers", blockers), ("Warnings", warnings)):
        if not group:
            continue
        lines.append(f"{label}:")
        for number, finding in enumerate(group, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}"
            )
        lines.append("")
    return "\n".join(lines)


def render_json(
    findings: Sequence[Dict[str, object]], target: str, dry_run: bool, audited: int
) -> str:
    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    payload = {
        "tool": "audit_structured_output.py",
        "target": str(Path(target).resolve()),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(warnings),
        "files_audited": audited,
        "findings": list(findings),
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_structured_output.py")
    parser.add_argument("target", help="Deliverable spec (.md) or directory of specs")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--dry-run", action="store_true", help="Read-only check (default behavior)")
    args = parser.parse_args(argv)

    findings, audited = audit_path(Path(args.target))
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["severity"] == "BLOCKER" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
