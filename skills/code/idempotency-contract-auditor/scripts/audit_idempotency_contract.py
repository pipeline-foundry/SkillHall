#!/usr/bin/env python3
"""audit_idempotency_contract.py

Deterministic, standard-library-only verifier for idempotency / retry
contract specifications in Markdown. Implements the BLOCKER and WARN
checks of references/idempotency-contract-rubric.md.

Audits an idempotency contract spec (Markdown file or directory of Markdown
files) for:

  * missing operation identity (idempotency key)
  * missing key scope (tenant / merchant / route namespacing)
  * missing request fingerprint and its normalization inputs
  * missing ordering: claim recorded before the external side effect
  * missing pending and completed record states
  * missing conflict behaviour on a fingerprint mismatch
  * missing expiry aligned with the retry window
  * missing atomic claim (unique constraint or compare-and-set)
  * missing reconciliation for ambiguous external results
  * missing concurrency or crash interleavings
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM or hidden byte-order mark

CLI: python audit_idempotency_contract.py <target.md> [--format {text,json}] [--dry-run]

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

BOM = b"\xef\xbb\xbf"
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

# (check id, severity, all-of patterns, detail)
CHECK_SPECS: List[Tuple[str, str, Tuple[str, ...], str]] = [
    (
        "missing-operation-identity",
        "BLOCKER",
        (r"(?i)idempoten(cy|t)\s+key",),
        "no operation identity (idempotency key) named for the mutating request",
    ),
    (
        "missing-key-scope",
        "BLOCKER",
        (r"(?i)(key\s+scope|scoped\s+(by|to)|keyed\s+by|namespac)",),
        "no key scope: tenant, merchant, route or operation namespacing of the key is unstated",
    ),
    (
        "missing-fingerprint",
        "BLOCKER",
        (r"(?i)fingerprint",),
        "no request fingerprint defined for the idempotency record",
    ),
    (
        "missing-fingerprint-inputs",
        "BLOCKER",
        (r"(?i)fingerprint", r"(?i)(normaliz|canonical|sorted\s+keys|hash)"),
        "fingerprint inputs are not specified as normalized method, path and body",
    ),
    (
        "missing-ordering",
        "BLOCKER",
        (
            r"(?i)(claim|record|reserve|insert)",
            r"(?i)(claim|record|reserve|insert)[^\n]{0,140}before[^\n]{0,90}"
            r"(side[ -]?effect|charge|external|call|effect|provider)",
        ),
        "no ordering rule: the claim or record must be written before the external side effect",
    ),
    (
        "missing-pending-state",
        "BLOCKER",
        (r"(?i)pending",),
        "no pending (in-flight) record state described",
    ),
    (
        "missing-completed-state",
        "BLOCKER",
        (r"(?i)complet",),
        "no completed record state with the reusable stored response",
    ),
    (
        "missing-conflict-on-mismatch",
        "BLOCKER",
        (r"(?i)conflict", r"(?i)(mismatch|different\s+(body|request|amount)|differ)"),
        "no conflict outcome when a reused key carries a different fingerprint",
    ),
    (
        "missing-expiry-horizon",
        "BLOCKER",
        (
            r"(?i)(expir|retention|ttl)",
            r"(?i)(retry\s+(window|horizon)|provider\s+retry|client\s+retry)",
        ),
        "expiry or retention is not aligned with the client and provider retry window",
    ),
    (
        "missing-atomic-claim",
        "BLOCKER",
        (
            r"(?i)(unique\s+(index|constraint|key)|atomic\s+claim|compare-and-set|conditional\s+insert)",
        ),
        "no atomic claim guarantee: unique constraint or compare-and-set is unstated",
    ),
    (
        "missing-reconciliation",
        "BLOCKER",
        (
            r"(?i)(reconcil|lookup\s+by\s+key|query\s+the\s+provider|provider\s+lookup)",
        ),
        "no reconciliation path for an ambiguous external result (timeout, unknown outcome)",
    ),
    (
        "missing-concurrency-evidence",
        "BLOCKER",
        (r"(?i)(interleav|crash|concurren|race)",),
        "no concrete concurrent interleaving or crash point examined",
    ),
    (
        "missing-verification-test",
        "WARN",
        (r"(?i)(test|regression|assert)",),
        "no verification test named for the duplicate or crash path",
    ),
    (
        "missing-residual-risk",
        "WARN",
        (r"(?i)(residual\s+risk|assumption|provisional)",),
        "residual risks and provisional assumptions are not recorded",
    ),
]

COMPILED: List[Tuple[str, str, Tuple[re.Pattern, ...], str]] = [
    (cid, sev, tuple(re.compile(p) for p in pats), detail)
    for cid, sev, pats, detail in CHECK_SPECS
]


def _finding(filename: str, line: int, check: str, severity: str, detail: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "severity": severity,
        "detail": detail,
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    for lineno, line in enumerate(text.split("\n"), 1):
        match = PLACEHOLDER_RE.search(line)
        if match:
            findings.append(
                _finding(
                    filename,
                    lineno,
                    "placeholder",
                    "BLOCKER",
                    f"unresolved placeholder '{match.group(0)}'",
                )
            )

    if "\ufeff" in text:
        findings.append(
            _finding(
                filename,
                1,
                "hidden-byte-order-mark",
                "BLOCKER",
                "hidden U+FEFF byte-order mark inside the document body",
            )
        )

    for cid, severity, patterns, detail in COMPILED:
        if not all(pattern.search(text) for pattern in patterns):
            findings.append(_finding(filename, 1, cid, severity, detail))

    return findings


def read_text(path: str, findings: List[Dict]) -> Optional[str]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        findings.append(
            _finding(path, 1, "unreadable-file", "BLOCKER", f"could not read file: {path}")
        )
        return None
    if raw.startswith(BOM):
        findings.append(
            _finding(path, 1, "utf8-bom", "BLOCKER", "file starts with a UTF-8 BOM; must be BOM-free")
        )
        raw = raw[len(BOM):]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(
            _finding(path, 1, "invalid-utf8", "BLOCKER", f"file is not valid UTF-8: {exc}")
        )
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    audited = 0
    if not os.path.exists(path):
        findings.append(
            _finding(path, 1, "target-missing", "BLOCKER", f"target does not exist: {path}")
        )
        return findings, 0
    if os.path.isdir(path):
        names = sorted(
            name for name in os.listdir(path) if name.lower().endswith(".md")
        )
        if not names:
            findings.append(
                _finding(
                    path,
                    1,
                    "no-auditable-files",
                    "BLOCKER",
                    f"directory contains no Markdown specification: {path}",
                )
            )
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text = read_text(full, findings)
            if text is None:
                continue
            audited += 1
            findings.extend(audit_text(text, full))
        return findings, audited
    text = read_text(path, findings)
    if text is None:
        return findings, 0
    return findings + audit_text(text, path), 1


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    lines = [
        "IDEMPOTENCY CONTRACT AUDIT - audit_idempotency_contract.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s), {len(warnings)} warning(s)")
    else:
        lines.append(f"RESULT: PASS - no blockers, {len(warnings)} warning(s)")
    lines.append("")
    for label, group in (("Blockers:", blockers), ("Warnings:", warnings)):
        if not group:
            continue
        lines.append(label)
        for number, finding in enumerate(group, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}"
            )
        lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, audited: int) -> str:
    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    payload = {
        "tool": "audit_idempotency_contract.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(warnings),
        "files_audited": audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_idempotency_contract.py")
    parser.add_argument("target", help="Markdown idempotency contract spec or directory of them")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["severity"] == "BLOCKER" for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
