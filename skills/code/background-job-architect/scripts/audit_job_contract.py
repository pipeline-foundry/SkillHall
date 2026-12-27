#!/usr/bin/env python3
"""audit_job_contract.py

Deterministic, standard-library-only verifier for background job delivery
contracts. Implements the blocker checks of
references/job-delivery-rubric.md.

Audits a job contract spec (Markdown or JSON) for:
  * missing enqueue or producer definition
  * missing idempotency or deduplication key
  * missing lease / visibility timeout
  * missing bounded retry policy with backoff
  * missing maximum attempts or dead-letter destination
  * missing poison / dead-letter handling
  * missing replay or re-drive procedure
  * missing failure observability (metrics, alerts, or queue depth)
  * a fixed-delay retry with no jitter
  * unbounded retry ("retry forever", "infinite retry")
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_job_contract.py <spec.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: at-least-once delivery, visibility-timeout expiry causing
duplicate execution, thundering-herd retries, poison messages blocking a
partition, and unreplayable dead-letter queues.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED: List[Tuple[str, str, str]] = [
    (r"""(?i)(enqueue|producer|publish(es|ed)?\s+(a\s+)?job|job\s+is\s+(created|submitted|queued))""", "missing-enqueue-path", "no enqueue or producer path is described"),
    (r"""(?i)(idempoten\w*|deduplicat\w*|dedupe|idempotency\s+key|unique\s+job\s+key)""", "missing-idempotency", "no idempotency key or deduplication rule"),
    (r"""(?i)(lease|visibility\s*timeout|in-?flight\s+timeout|heartbeat|ack\s+deadline)""", "missing-lease-timeout", "no lease, visibility timeout, or heartbeat"),
    (r"""(?i)(backoff|exponential|jitter|retry\s+delays?|retry\s+schedule)""", "missing-backoff", "no retry backoff policy"),
    (r"""(?i)(max(imum)?\s+(attempts|retries)|attempt\s+limit|retry\s+cap|after\s+\d+\s+attempts)""", "missing-max-attempts", "no bounded maximum attempt count"),
    (r"""(?i)(dead[- ]?letter|\bdlq\b|poison\s+(message|queue)|parking\s+lot)""", "missing-dead-letter", "no dead-letter destination or poison-message path"),
    (r"""(?i)(replay|re-?drive|requeue|redeliver)""", "missing-replay", "no replay or re-drive procedure"),
    (r"""(?i)(metric|alert|queue\s+depth|lag\s+monitor|observab|dashboard|slo\b)""", "missing-observability", "no failure observability (metrics, alerts, queue depth)"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(retry\s+forever|infinite\s+retr|retry\s+indefinitely|never\s+give\s+up)""", "unbounded-retry", "unbounded retry policy"),
    (r"""(?i)fixed\s+(delay|interval)\s+retr""", "retry-without-jitter", "fixed-delay retry without jitter"),
    (r"""(?i)(fire\s*and\s*forget|cron\s+will\s+handle\s+it)""", "fire-and-forget", "fire-and-forget dispatch with no delivery guarantee"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


JITTER_RE = re.compile(r"(?i)(jitter|randomi[sz]ed\s+delay|full\s+jitter|decorrelated)")
CLAIM_BEFORE_DONE_RE = re.compile(r"(?i)(before\s+(completing|acknowledg\w*|deleting)\s+the\s+(message|job)|delete\s+on\s+read|ack\s+(first|before\s+work))")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if re.search(r"(?i)(backoff|exponential|retry)", text) and not JITTER_RE.search(text):
        findings.append(
            _finding(
                "backoff-without-jitter",
                "retry policy states backoff but never mentions jitter; synchronized workers retry in a thundering herd",
                filename,
            )
        )

    if CLAIM_BEFORE_DONE_RE.search(text):
        findings.append(
            _finding(
                "ack-before-completion",
                "the contract acknowledges or deletes the message before work completes, so a crash loses the job",
                filename,
            )
        )

    attempts = re.findall(r"(?i)(?:max(?:imum)?\s+(?:attempts|retries)\D{0,12}|after\s+)(\d{1,4})", text)
    if attempts:
        values = [int(value) for value in attempts if value.isdigit()]
        if values and max(values) > 25:
            findings.append(
                _finding(
                    "retry-cap-implausible",
                    "maximum attempt count " + str(max(values)) + " exceeds any sane retry budget (over 25)",
                    filename,
                )
            )
        if values and min(values) < 1:
            findings.append(_finding("retry-cap-zero", "maximum attempt count below 1 disables retries entirely", filename))

    return findings



def _finding(check: str, detail: str, path: str = "$") -> Dict[str, Any]:
    return {"check": check, "path": path, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    for lineno, line in enumerate(text.splitlines(), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                {
                    "check": "placeholder",
                    "path": filename + ":" + str(lineno),
                    "detail": "unresolved placeholder '" + hit.group(0) + "'",
                    "blocker": True,
                }
            )

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(check, detail, filename))

    for pattern, check, detail in FORBIDDEN_RES:
        match = pattern.search(text)
        if match:
            findings.append(_finding(check, detail + " (matched: '" + match.group(0)[:60] + "')", filename))

    findings.extend(domain_checks(text, filename))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file: " + path
    bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8-sig" if bom else "utf-8")
    except UnicodeDecodeError as exc:
        return None, "invalid UTF-8: " + str(exc)
    return text, ("bom" if bom else None)


def audit_target(path: str) -> Tuple[List[Dict[str, Any]], int]:
    findings: List[Dict[str, Any]] = []
    files_audited = 0

    if not os.path.exists(path):
        findings.append(_finding("target-missing", "target does not exist: " + path, path))
        return findings, 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith((".md", ".json", ".yaml", ".yml")))
        if not names:
            findings.append(_finding("no-auditable-files", "directory contains no auditable spec files", path))
            return findings, 0
        targets = [os.path.join(path, name) for name in names]
    else:
        targets = [path]

    for full in targets:
        text, status = read_text(full)
        if text is None:
            findings.append(_finding("unreadable-file", str(status), full))
            continue
        files_audited += 1
        if status == "bom":
            findings.append(_finding("utf8-bom", "file starts with a UTF-8 byte-order mark", full))
        findings.extend(audit_text(text, full))

    return findings, files_audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = ["BACKGROUND JOB CONTRACT AUDIT - audit_job_contract.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + item["check"] + "] " + item["path"] + " - " + item["detail"])
    else:
        lines.append("RESULT: PASS - no blockers found")
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_job_contract.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_job_contract.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_target(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
