#!/usr/bin/env python3
"""audit_update_integrity.py

Deterministic, standard-library-only verifier for desktop updater manifests,
integrity verification, version and rollback rules, interrupted-update retry,
safe install path, and release evidence. Implements the blocker checks of
references/update-integrity-rubric.md.

Audits an updater review note (Markdown or JSON) for:
  * missing trust anchor (signed manifest or root of trust)
  * missing artifact digest or signature verification before install
  * missing version monotonicity or anti-downgrade rule
  * missing rollback eligibility rule
  * missing interrupted-update retry and recovery
  * missing safe staged install path and atomic swap
  * missing release evidence trail
  * TLS treated as payload integrity
  * install without verification ("trust the server")
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_update_integrity.py <review.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: unsigned payloads installed via a spoofed feed, downgrade
attacks to a vulnerable build, half-swapped binaries after a crash, and boot
loops from an update that reverts and retries forever.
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
    (r"""(?i)(trust\s+anchor|root\s+of\s+trust|signed\s+manifest|signing\s+(identity|key|root)|public\s+key)""", "missing-trust-anchor", "no trust anchor or signed manifest"),
    (r"""(?i)(digest|sha-?256|checksum|hash\s+(verif|match)|signature\s+verif)""", "missing-digest-verification", "no artifact digest or signature verification"),
    (r"""(?i)(monotonic|version\s+(ordering|compare|comparison)|anti-?downgrade|build\s+number\s+(ordering|greater))""", "missing-version-ordering", "no version monotonicity or anti-downgrade rule"),
    (r"""(?i)(rollback|roll\s+back|revert\s+to\s+(the\s+)?previous|keep\s+the\s+previous\s+version)""", "missing-rollback-rule", "no rollback eligibility rule"),
    (r"""(?i)(resume|retry|interrupted|partial\s+download|crash\s+during|idempotent\s+(retry|install))""", "missing-interrupted-retry", "no interrupted-update retry or recovery"),
    (r"""(?i)(staging|stage\s+the|temp\s+(dir|path)|atomic\s+(swap|rename)|swap\s+directory|install\s+path\s+is\s+(writable|app-owned))""", "missing-staged-install", "no staged install path or atomic swap"),
    (r"""(?i)(release\s+evidence|build\s+log|notariz|provenance|attestation|signed\s+(build|artifact)\s+record)""", "missing-release-evidence", "no release evidence trail"),
    (r"""(?i)(fails?\s+(closed|safe)|refuse\s+(to\s+)?install|abort\s+(the\s+)?install|block\s+the\s+update)""", "missing-fail-closed", "verification failure does not fail closed"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(tls\s+(is\s+)?(enough|sufficient|all\s+we\s+need)|https\s+(is\s+)?(enough|sufficient|integrity))""", "tls-as-integrity", "transport security treated as payload integrity"),
    (r"""(?i)(trust\s+the\s+(server|feed|cdn)|no\s+(need\s+to\s+)?verif\w+\s+the\s+(payload|artifact))""", "trust-the-server", "artifact installed without verification"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


SHA_PIN_RE = re.compile(r"(?i)(sha-?256\s*[:=]?\s*[0-9a-f]{12,64}|digest\s*[:=]?\s*[0-9a-f]{12,64})")
BOOT_LOOP_RE = re.compile(r"(?i)(boot\s+loop|revert\s+loop|retry\s+forever|infinite\s+(update|retry))")
PREVENT_RE = re.compile(r"(?i)(prevent\w*|avoid\w*|eliminat\w*|bound\w*|disable\w*|stop\w*|cannot|never|no\s+more)")
HEALTH_CHECK_RE = re.compile(r"(?i)(health\s+check|post-?install\s+(check|verification)|smoke\s+test\s+after|launch\s+verification)")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if re.search(r"(?i)(digest|sha-?256|checksum)", text) and not SHA_PIN_RE.search(text):
        findings.append(
            _finding(
                "digest-not-pinned",
                "digests are discussed without a concrete pinned value (algorithm and hex digest)",
                filename,
            )
        )

    if re.search(r"(?i)(channel|feed|manifest)", text) and not re.search(r"(?i)(channel\s+(isolation|separat)|beta|stable|canary|per-channel)", text):
        findings.append(
            _finding(
                "channel-isolation-unstated",
                "update channels are referenced with no isolation rule between stable, beta, and canary",
                filename,
            )
        )

    if re.search(r"(?i)(install|swap|replace)", text) and not HEALTH_CHECK_RE.search(text):
        findings.append(
            _finding(
                "post-install-health-check-missing",
                "no post-install health check, so a broken build installs and stays installed",
                filename,
            )
        )

    for match in BOOT_LOOP_RE.finditer(text):
        prefix = text[max(0, match.start() - 60):match.start()]
        if not PREVENT_RE.search(prefix):
            findings.append(
                _finding(
                    "boot-loop-risk",
                    "the design admits a revert/retry loop with no bounded attempt rule",
                    filename,
                )
            )
            break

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
    lines = ["DESKTOP UPDATE INTEGRITY AUDIT - audit_update_integrity.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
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
        "tool": "audit_update_integrity.py",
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
    parser = argparse.ArgumentParser(prog="audit_update_integrity.py")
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
