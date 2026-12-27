#!/usr/bin/env python3
"""audit_event_contract.py

Deterministic, standard-library-only verifier for event-contract change
deliverables (Markdown). Implements the blocker checks of
references/event-contract-rubric.md.

Audits a deliverable spec (Markdown file, or a directory of Markdown files) for:

  * missing event type / schema version identification
  * missing compatibility classification
  * missing producer to consumer pair inventory
  * missing ordering key or partition semantics
  * missing timestamp semantics (event time versus ingest time)
  * missing delivery guarantee statement
  * missing replay or retention semantics
  * missing consumer idempotency or dedupe key
  * missing migration and rollout sequencing
  * unresolved placeholders (TBD / TODO / FIXME / XXX)
  * UTF-8 BOM, non-UTF-8 bytes, or an empty deliverable

CLI: python audit_event_contract.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is accepted as a no-op because
the audit performs no writes. Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

BOM_PREFIX = b"\xef\xbb\xbf"
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx)\b")
MIN_CONTENT_CHARS = 80

CheckSpec = Tuple[str, str, Tuple[str, ...]]

# Every pattern of a check must match before that check passes.
CHECK_SPECS: Tuple[CheckSpec, ...] = (
    (
        "missing-event-version",
        "no event type or schema version identified (v1/v2, schema version)",
        (r"(?i)\b(v\d+|schema\s+version|event\s+version)\b",),
    ),
    (
        "missing-compatibility-classification",
        "no compatibility classification (backward/forward/full compatible, additive, breaking)",
        (
            r"(?i)(backward[- ]compatible|forward[- ]compatible|full[- ]compatible"
            r"|compatibility\s+(polic|class|mode|rule)|additive|breaking\s+change)",
        ),
    ),
    (
        "missing-producer-consumer-inventory",
        "producer and consumer pairs are not both inventoried",
        (r"(?i)\b(producer|publisher)\b", r"(?i)\b(consumer|subscriber|reader)\b"),
    ),
    (
        "missing-ordering-key",
        "no ordering key or partition semantics (ordering key, partition key, ordering guarantee)",
        (r"(?i)(ordering\s+key|partition\s+key|partition(?:ed)?\s+by|ordering\s+guarantee)",),
    ),
    (
        "missing-timestamp-semantics",
        "no timestamp semantics distinguishing event time from ingest time",
        (r"(?i)event\s+time", r"(?i)(ingest\s+time|processing\s+time|clock|monotonic)"),
    ),
    (
        "missing-delivery-guarantee",
        "no delivery guarantee (at-least-once, at-most-once, exactly-once)",
        (r"(?i)(at[- ]least[- ]once|at[- ]most[- ]once|exactly[- ]once|delivery\s+guarantee)",),
    ),
    (
        "missing-replay-semantics",
        "no replay or retention semantics (replay, retention horizon, offset reset, backfill)",
        (r"(?i)(replay|retention|offset\s+reset|backfill)",),
    ),
    (
        "missing-consumer-idempotency",
        "no consumer idempotency or dedupe key (idempotent handler, event id ledger)",
        (r"(?i)(idempot|dedup(?:e|lication))",),
    ),
    (
        "missing-migration-rollout",
        "no migration or rollout sequencing (dual-publish, dual-read, cut-over, deprecation)",
        (r"(?i)(dual[- ]publish|dual[- ]read|cut[- ]?over|migration|rollout|deprecat)",),
    ),
)

# Advisory checks: reported as warnings, never change the exit code.
ADVISORY_SPECS: Tuple[CheckSpec, ...] = (
    (
        "advisory-missing-contract-tests",
        "no contract-test fixtures named for old and new event versions",
        (r"(?i)(contract\s+test|fixture)",),
    ),
    (
        "advisory-missing-deprecation-criteria",
        "no deprecation criteria or end date for the superseded version",
        (r"(?i)(deprecat)",),
    ),
    (
        "advisory-missing-registry-note",
        "no statement about schema registry coverage or its absence",
        (r"(?i)(registry|compatibility\s+rule)",),
    ),
)


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool) -> Dict[str, object]:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": blocker}


def audit_text(text: str, filename: str) -> List[Dict[str, object]]:
    """Run every domain check over one decoded deliverable body."""
    findings: List[Dict[str, object]] = []

    for lineno, line in enumerate(text.split("\n"), 1):
        found = PLACEHOLDER_RE.search(line)
        if found:
            findings.append(
                _finding(
                    filename, lineno, "unresolved-placeholder",
                    "unresolved placeholder '%s'" % found.group(0), True,
                )
            )

    if len(text.strip()) < MIN_CONTENT_CHARS:
        findings.append(
            _finding(filename, 1, "insufficient-content", "deliverable has no substantive auditable content", True)
        )

    for check, detail, patterns in CHECK_SPECS:
        if any(re.search(pattern, text) is None for pattern in patterns):
            findings.append(_finding(filename, 1, check, detail, True))

    for check, detail, patterns in ADVISORY_SPECS:
        if any(re.search(pattern, text) is None for pattern in patterns):
            findings.append(_finding(filename, 1, check, detail, False))

    return findings


def audit_file(path: Path) -> List[Dict[str, object]]:
    """Audit one file, including BOM and decoding checks."""
    name = str(path)
    try:
        raw = path.read_bytes()
    except OSError:
        return [_finding(name, 1, "unreadable-file", "could not read file: %s" % name, True)]

    findings: List[Dict[str, object]] = []
    if raw.startswith(BOM_PREFIX):
        findings.append(
            _finding(name, 1, "utf8-bom", "file starts with a UTF-8 BOM; must be UTF-8 without BOM", True)
        )
        raw = raw[len(BOM_PREFIX):]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(_finding(name, 1, "invalid-utf8", "file is not valid UTF-8", True))
        return findings
    findings.extend(audit_text(text, name))
    return findings


def audit_target(target: str) -> Tuple[List[Dict[str, object]], int]:
    """Audit a Markdown file or a directory of Markdown files."""
    path = Path(target)
    findings: List[Dict[str, object]] = []

    if path.is_dir():
        names = sorted(item for item in path.iterdir() if item.is_file() and item.suffix.lower() == ".md")
        if not names:
            findings.append(
                _finding(target, 1, "no-auditable-files", "directory contains no Markdown deliverables: %s" % target, True)
            )
            return findings, 0
        for item in names:
            findings.extend(audit_file(item))
        return findings, len(names)

    if not path.exists():
        findings.append(_finding(target, 1, "target-missing", "target does not exist: %s" % target, True))
        return findings, 0

    findings.extend(audit_file(path))
    return findings, 1


def render_text(findings: List[Dict[str, object]], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisories = [f for f in findings if not f["blocker"]]
    lines = ["EVENT CONTRACT AUDIT - audit_event_contract.py", "Target: %s" % target, "Dry run: %s" % dry_run, ""]
    if blockers:
        lines.append("RESULT: FAIL - %d blocker(s), %d advisory finding(s)" % (len(blockers), len(advisories)))
    else:
        lines.append("RESULT: PASS - no blockers (%d advisory finding(s))" % len(advisories))
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  %d. [%s] %s:%d - %s"
                % (number, finding["check"], finding["file"], finding["line"], finding["detail"])
            )
    if advisories:
        lines.append("Advisories (WARN, non-blocking):")
        for number, finding in enumerate(advisories, 1):
            lines.append(
                "  %d. [%s] %s:%d - %s"
                % (number, finding["check"], finding["file"], finding["line"], finding["detail"])
            )
    if not blockers and not advisories:
        lines.append("No findings. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, object]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisories = [f for f in findings if not f["blocker"]]
    payload = {
        "tool": "audit_event_contract.py",
        "target": str(Path(target).resolve()),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(advisories),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="audit_event_contract.py",
        description="Audit an event-contract change deliverable against the domain rubric.",
    )
    parser.add_argument("target", help="Markdown deliverable file or directory of Markdown files")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument(
        "--dry-run", action="store_true", help="audit without touching the target (audit is read-only)"
    )
    args = parser.parse_args(argv)

    findings, files_audited = audit_target(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())