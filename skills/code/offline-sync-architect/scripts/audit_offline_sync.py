#!/usr/bin/env python3
"""audit_offline_sync.py

Deterministic, standard-library-only verifier for offline-first
synchronization design documents (Markdown). Implements the blocker checks of
references/offline-sync-rubric.md.

Audits a design target (Markdown file or directory of Markdown files) for:

  * missing operation identity (operation ID / idempotency key)
  * missing base version or change cursor
  * missing conflict policy
  * missing tombstone policy and retention rule
  * missing resumable sync state machine
  * missing progress and recovery rules
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte-order mark

CLI: python audit_offline_sync.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, Tuple[str, ...], str]] = [
    (
        "missing-operation-identity",
        (r"(?i)operation\s+id|idempoten(?:cy|t)\s+key|op[\s-]?id",),
        "no stable operation identifier or idempotency key for offline edits",
    ),
    (
        "missing-base-version",
        (r"(?i)base\s+(?:server\s+)?version|change\s+cursor|server\s+version",),
        "no base version or change cursor carried by each operation",
    ),
    (
        "missing-conflict-policy",
        (r"(?i)conflict\s+polic|field[\s-]level\s+merge|field[\s-]level|manual\s+resolution|server[\s-]priority",
         r"(?i)conflict",
        ),
        "no conflict policy (field merge, priority rule, or manual resolution)",
    ),
    (
        "missing-tombstone-policy",
        (r"(?i)tombstone|deleted\s+marker|soft[\s-]delete",),
        "no delete tombstone policy, so stale clients can resurrect records",
    ),
    (
        "missing-tombstone-retention",
        (r"(?i)retention|compaction|compacted",),
        "no tombstone retention window or compaction rule",
    ),
    (
        "missing-sync-state-machine",
        (r"(?i)queued|in[\s-]?flight",
         r"(?i)acked|acknowledg",
         r"(?i)dead[\s-]?letter",
        ),
        "no resumable sync state machine (queued, in-flight, acked, dead-letter)",
    ),
    (
        "missing-progress-recovery",
        (r"(?i)progress|per[\s-]operation",
         r"(?i)restart|resume|recover",
        ),
        "no user-visible progress or restart and recovery rules",
    ),
]

COMPILED_CHECKS = [
    (check, tuple(re.compile(pattern) for pattern in patterns), detail)
    for check, patterns, detail in REQUIRED_CHECKS
]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "blocker": True,
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    for lineno, line in enumerate(text.split("\n"), 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(
                {
                    "file": filename,
                    "line": lineno,
                    "check": "placeholder",
                    "detail": f"unresolved placeholder '{placeholder.group(0)}'",
                    "blocker": True,
                }
            )

    for check, patterns, detail in COMPILED_CHECKS:
        if not all(pattern.search(text) for pattern in patterns):
            findings.append(_finding(filename, 1, check, detail))

    return findings


def read_text(path: Path, findings: List[Dict]) -> Optional[str]:
    try:
        raw = path.read_bytes()
    except OSError:
        findings.append(_finding(str(path), 1, "unreadable-file", f"could not read file: {path}"))
        return None
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(
            _finding(str(path), 1, "utf8-bom", "file starts with a UTF-8 byte-order mark")
        )
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(
            _finding(str(path), 1, "invalid-utf8", f"file is not valid UTF-8: {path}")
        )
        return None


def audit_path(target: Path) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0

    if target.is_dir():
        names = sorted(item for item in target.iterdir() if item.is_file() and item.suffix == ".md")
        if not names:
            findings.append(
                _finding(str(target), 1, "no-auditable-files", f"directory contains no Markdown design files: {target}")
            )
            return findings, 0
        for item in names:
            text = read_text(item, findings)
            if text is None:
                continue
            files_audited += 1
            findings.extend(audit_text(text, str(item)))
        return findings, files_audited

    if not target.exists():
        findings.append(_finding(str(target), 1, "target-missing", f"target does not exist: {target}"))
        return findings, 0

    text = read_text(target, findings)
    if text is None:
        return findings, 0
    return audit_text(text, str(target)), 1


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = [
        "OFFLINE SYNC AUDIT - audit_offline_sync.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{item['check']}] {item['file']}:{item.get('line', 1)} - {item['detail']}"
            )
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_offline_sync.py",
        "target": str(Path(target).resolve()),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_offline_sync.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(Path(args.target))
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
