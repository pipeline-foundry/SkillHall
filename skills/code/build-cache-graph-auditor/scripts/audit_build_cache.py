#!/usr/bin/env python3
"""audit_build_cache.py

Deterministic, standard-library-only verifier for monorepo build graphs,
incremental caches, and affected-only CI selection. Implements the blocker
checks of references/build-cache-rubric.md.

Audits a build-graph/cache spec (Markdown or JSON) for:
  * missing explicit task graph or dependency declaration
  * missing cache key definition
  * cache key that omits toolchain or lockfile inputs
  * missing transitive-input declaration
  * missing acyclic / cycle-check statement
  * missing affected-only dependent selection
  * missing cache restore verification (integrity, corruption check)
  * a glob or wildcard used as the whole cache key
  * cache sharing across branches with no read/write split
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_build_cache.py <spec.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: stale artifacts from incomplete cache keys, green CI that
never ran a dependent package's tests, and dependency cycles that make the
graph order non-deterministic.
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
    (r"""(?i)(task\s+graph|dependency\s+graph|deps|depends[- ]on|package\s+graph)""", "missing-task-graph", "no explicit task or dependency graph"),
    (r"""(?i)(cache\s+key|hash\s+key|fingerprint|content\s+hash|cacheKey)""", "missing-cache-key", "no cache key definition"),
    (r"""(?i)(lockfile|lock\s+file|package-lock|pnpm-lock|poetry\.lock|Cargo\.lock|go\.sum)""", "missing-lockfile-input", "cache key never names dependency lockfile inputs"),
    (r"""(?i)(toolchain|node\s+version|compiler\s+version|\bruntime\s+version\b|\.nvmrc|rust-toolchain)""", "missing-toolchain-input", "cache key never names the toolchain version"),
    (r"""(?i)(transitive|downstream\s+input|indirect\s+input|all\s+inputs)""", "missing-transitive-inputs", "no statement that the key covers transitive inputs"),
    (r"""(?i)(acyclic|cycle\s+(check|detect|detection)|no\s+cycles|topological)""", "missing-cycle-check", "no acyclic or cycle-detection statement"),
    (r"""(?i)(affected[- ]only|affected\s+project|--since|changed\s+projects|dependents)""", "missing-affected-selection", "no affected-only selection with dependents"),
    (r"""(?i)(restore\s+(verification|check)|integrity\s+check|cache\s+corrupt|verify\s+the\s+cache|hit\s+validation)""", "missing-restore-verification", "no cache restore verification or corruption check"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)cache\s+key\s*[:=]\s*["']?\*["']?\s*$""", "cache-key-wildcard", "cache key is a bare wildcard"),
    (r"""(?i)(ignore\s+cache|disable\s+the\s+cache\s+permanently|--no-cache\s+always)""", "cache-disabled", "cache disabled wholesale instead of keyed correctly"),
    (r"""(?i)(assume\s+(the\s+)?(cache\s+is\s+)?(always\s+)?(fresh|valid|warm))""", "unverified-cache-assumption", "cache freshness assumed instead of verified"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


WRITE_SPLIT_RE = re.compile(r"(?i)(read[- ]write\s+split|read[- ]only\s+cache|writes?\s+(only\s+)?from\s+(main|default|trunk)|branch[- ]scoped\s+writ)")
SHARED_WRITE_RE = re.compile(r"(?i)(all\s+branches\s+(write|share)\s+(the\s+)?(same\s+)?cache|shared\s+write\s+cache|single\s+cache\s+for\s+all\s+branches)")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if SHARED_WRITE_RE.search(text) and not WRITE_SPLIT_RE.search(text):
        findings.append(
            _finding(
                "cache-write-collision",
                "every branch writes the same cache with no read/write split, so a feature branch can poison main",
                filename,
            )
        )

    if re.search(r"(?i)(restore[- ]keys?:?\s*[\w./* -]+)", text):
        restore = re.search(r"(?i)restore[- ]keys?:?\s*([\w./*, -]+)", text)
        if restore and "prefix" in restore.group(1).lower() and not re.search(r"(?i)(integrity|verify|checksum)", text):
            findings.append(
                _finding(
                    "prefix-restore-unverified",
                    "prefix restore keys can hand back a partially matching artifact with no integrity verification",
                    filename,
                )
            )

    if re.search(r"(?i)(affected[- ]only|--since)", text) and not re.search(r"(?i)(dependent|downstream|reverse\s+depend)", text):
        findings.append(
            _finding(
                "affected-missing-dependents",
                "affected-only selection never mentions dependents, so consumers of a changed package are skipped",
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
    lines = ["BUILD CACHE GRAPH AUDIT - audit_build_cache.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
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
        "tool": "audit_build_cache.py",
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
    parser = argparse.ArgumentParser(prog="audit_build_cache.py")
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
