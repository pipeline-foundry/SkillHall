#!/usr/bin/env python3
"""audit_concurrency_contract.py

Deterministic, standard-library-only verifier for concurrent and
asynchronous code contracts. Implements the blocker checks of
references/concurrency-contract-rubric.md.

Audits a concurrency audit note (Markdown or JSON) for:
  * missing identification of the shared state or resource
  * missing invariant that must hold under interleaving
  * missing mutual exclusion or single-writer mechanism
  * missing lock ordering or hierarchy rule for two or more locks
  * missing cancellation and deadline behaviour
  * missing cleanup or disposal path
  * missing interleaving evidence (trace, reproduction, deterministic test)
  * missing object or task lifecycle ownership
  * awaiting while holding a lock
  * check-then-act without an atomic primitive
  * unbounded concurrency (one worker per request, no pool)

CLI: python audit_concurrency_contract.py <note.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: lost updates from read-modify-write races, deadlocks from
inconsistent lock acquisition order, orphaned tasks after cancellation, and
exhausted thread pools under unbounded fan-out.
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
    (r"""(?i)(shared\s+(state|resource|mutable)|global\s+state|shared\s+cache|shared\s+counter)""", "missing-shared-state", "no identification of the shared state under audit"),
    (r"""(?i)(invariant|must\s+(always\s+)?hold|never\s+(be\s+)?(observed|left)\s+in)""", "missing-invariant", "no invariant stated that must hold under interleaving"),
    (r"""(?i)(mutex|\block\b|lock\s+guard|critical\s+section|semaphore|single[- ]writer|actor\s+model|channel\s+ownership)""", "missing-mutual-exclusion", "no mutual exclusion or single-writer mechanism"),
    (r"""(?i)(lock\s+order|ordering\s+rule|acquisition\s+order|hierarch)""", "missing-lock-ordering", "no lock ordering or hierarchy rule"),
    (r"""(?i)(cancel\w*|abort\w*|deadline|timeout|context\.done|signal\s+handler)""", "missing-cancellation", "no cancellation or deadline behaviour"),
    (r"""(?i)(cleanup|dispose\w*|release|close\s+the|\bfinally\b|defer\b|scope\s+guard)""", "missing-cleanup", "no cleanup or disposal path"),
    (r"""(?i)(interleaving|schedule\s+trace|deterministic\s+(test|repro)|model\s+check|thread\s+sanitizer|stress\s+test|race\s+detector)""", "missing-interleaving-evidence", "no interleaving evidence or reproduction"),
    (r"""(?i)(lifetime|lifecycle|ownership\s+of\s+the|orphan|zombie|joined|structured\s+concurrency)""", "missing-lifecycle", "no task or object lifecycle ownership"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(await\s+(inside|while\s+holding)\s+(the\s+)?(lock|mutex))""", "await-holding-lock", "awaiting while holding a lock"),
    (r"""(?i)(no\s+lock\s+(is\s+)?(needed|required)|locking\s+is\s+unnecessary)""", "lock-elided", "mutual exclusion dismissed without justification"),
    (r"""(?i)(assume\s+(the\s+)?(event\s+loop|thread|goroutine|process)\s+is\s+(single|the\s+only))""", "assumed-single-thread", "single-threaded execution assumed rather than enforced"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


CHECK_THEN_ACT_RE = re.compile(r"(?i)(check\s+(if|whether)\s+.{0,40}\bthen\b|if\s+not\s+(exists|present)\s*:?\s*(then\s+)?create)")
ATOMIC_RE = re.compile(r"(?i)(atomic|compare[- ]and[- ](swap|set)|\bcas\b|single\s+statement|upsert|transaction|insert\s+if\s+not\s+exists)")
UNBOUNDED_RE = re.compile(r"(?i)(one\s+(thread|task|goroutine|worker)\s+per\s+(request|customer|item)|unbounded\s+(concurrency|parallelism|queue)|spawn\s+(a\s+)?(thread|task)\s+per)")
POOL_RE = re.compile(r"(?i)(thread\s?pool|worker\s+pool|bounded\s+(queue|concurrency)|semaphore\s+of|max_workers|concurrency\s+limit)")
LOCK_DECL_RE = re.compile(r"(?i)(lock\s+[A-Za-z_]+|mutex\s+[A-Za-z_]+|\block_[a-z]+\b)")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if CHECK_THEN_ACT_RE.search(text) and not ATOMIC_RE.search(text):
        findings.append(
            _finding(
                "toctou-unprotected",
                "check-then-act sequence with no atomic primitive; two tasks can both pass the check",
                filename,
            )
        )

    if UNBOUNDED_RE.search(text) and not POOL_RE.search(text):
        findings.append(
            _finding(
                "unbounded-concurrency",
                "one worker per unit of work with no pool or concurrency limit",
                filename,
            )
        )

    locks = set(re.findall(r"(?i)\b(?:lock|mutex)\s+([A-Za-z_][A-Za-z0-9_]*)", text))
    if len(locks) >= 2 and not re.search(r"(?i)(lock\s+order|ordering\s+rule|acquisition\s+order|hierarch)", text):
        findings.append(
            _finding(
                "multi-lock-without-order",
                "two or more named locks (" + ", ".join(sorted(locks)) + ") with no documented acquisition order",
                filename,
            )
        )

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
    lines = ["CONCURRENCY CONTRACT AUDIT - audit_concurrency_contract.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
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
        "tool": "audit_concurrency_contract.py",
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
    parser = argparse.ArgumentParser(prog="audit_concurrency_contract.py")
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
