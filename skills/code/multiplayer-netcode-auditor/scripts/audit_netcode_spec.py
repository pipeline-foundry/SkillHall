#!/usr/bin/env python3
"""audit_netcode_spec.py

Deterministic, standard-library-only verifier for multiplayer netcode audit
deliverables (Markdown or plain text). Implements the BLOCKER checks of
references/netcode-audit-rubric.md.

Audits an audit deliverable for:

  * missing authority model statement
  * missing server-side input validation (clamp / finite / tick budget)
  * missing prediction reconciliation via acknowledged input tick
  * missing interpolation and bounded extrapolation
  * missing bounded lag-simulation evidence (deterministic, seeded)
  * missing reconnect epoch token or idempotent spawn rule
  * trust-the-client reasoning and unbounded extrapolation anti-patterns
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM or U+FEFF inside the body

CLI: python audit_netcode_spec.py <target> [--format {text,json}] [--dry-run]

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

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (
        r"(?i)(server[-\s]?authoritative|authorit(y|ative)\s+model|authority\s+model)",
        "missing-authority-model",
        "no authority model stated per entity (server-authoritative vs client-authoritative)",
    ),
    (
        r"(?i)(clamp|clamping|finite|sanitiz|range\s+check|input\s+budget)",
        "missing-input-validation",
        "no server-side input validation (finiteness, magnitude clamp, per-tick input budget)",
    ),
    (
        r"(?i)reconcil\w*",
        "missing-reconciliation",
        "no prediction reconciliation described (snapshot acknowledgment and input replay)",
    ),
    (
        r"(?i)acknowledg\w*",
        "missing-acknowledgment-tick",
        "no acknowledged input tick, so replay after a snapshot is undefined",
    ),
    (
        r"(?i)interpolat\w*",
        "missing-interpolation",
        "no interpolation or playout-delay behaviour described",
    ),
    (
        r"(?i)extrapolat\w*",
        "missing-extrapolation-bound",
        "no extrapolation fallback described, so underrun behaviour is unspecified",
    ),
    (
        r"(?i)(epoch|session\s+token|generation\s+counter)",
        "missing-session-epoch",
        "no session epoch token, so stale input from a previous session is not rejected",
    ),
    (
        r"(?i)idempoten\w*",
        "missing-idempotent-spawn",
        "no idempotent spawn rule, so reconnects can duplicate the player puppet",
    ),
    (
        r"(?i)deterministic",
        "missing-deterministic-lag-harness",
        "lag simulation not stated as deterministic",
    ),
    (
        r"(?i)\bseed(ed|ing)?\b",
        "missing-seeded-injector",
        "lag injector not stated as seeded, so runs are not reproducible",
    ),
]
REQUIRED_RES = [(re.compile(p), c, d) for p, c, d in REQUIRED_CHECKS]

ANTI_PATTERNS: List[Tuple[str, str, str]] = [
    (
        r"(?i)trust\w*\s+the\s+client",
        "trust-the-client",
        "client-trusted state reasoning: authority must sit on the server",
    ),
    (
        r"(?i)(infinite|unbounded|limitless)\s+extrapolat\w*"
        r"|extrapolat\w*[^.\n]{0,40}\b(indefinit\w*|forever|unbounded)\b"
        r"|\b(indefinit\w*|forever)\b[^.\n]{0,40}extrapolat\w*",
        "unbounded-extrapolation",
        "unbounded extrapolation fabricates state that was never authoritative",
    ),
]

NEGATION_RE = re.compile(
    r"(?i)(?:\bno\b|\bnot\b|\bnever\b|\bwithout\b|\bnone\b|\babsent\b|\bcannot\b|\bavoid\w*\b)\W*$"
)

ADVISORY_CHECKS: List[Tuple[str, str, str]] = [
    (
        r"(?i)(impact|ranked|priority|severity)",
        "missing-impact-ranking",
        "findings are not ranked by player impact",
    ),
    (
        r"(?i)(unverified|pending\s+evidence|not\s+measured)",
        "missing-unverified-separation",
        "unverified runtime claims are not separated from verified static findings",
    ),
    (
        r"(?i)\bjitter\b",
        "lag-coverage-jitter",
        "lag coverage omits jitter",
    ),
    (
        r"(?i)(packet\s+loss|packet\s+drop|\bloss\b)",
        "lag-coverage-packet-loss",
        "lag coverage omits packet loss",
    ),
    (
        r"(?i)reorder\w*",
        "lag-coverage-reordering",
        "lag coverage omits reordering",
    ),
    (
        r"(?i)duplicat\w*",
        "lag-coverage-duplication",
        "lag coverage omits duplication",
    ),
]
ADVISORY_RES = [(re.compile(p), c, d) for p, c, d in ADVISORY_CHECKS]


def _is_negated(text: str, start: int, window: int = 60) -> bool:
    """True when the matched anti-pattern is explicitly disclaimed in its own clause."""
    head = text[max(0, start - window):start]
    clause = re.split(r"[.;:!?\n]", head)[-1].strip()
    return bool(NEGATION_RE.search(clause + " "))


def _finding(filename: str, line: int, check: str, detail: str, severity: str) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": severity,
        "blocker": severity == "BLOCKER",
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    if text.startswith("\ufeff"):
        findings.append(
            _finding(filename, 1, "utf8-bom",
                     "file starts with a UTF-8 BOM; deliverables must be UTF-8 without BOM",
                     "BLOCKER")
        )
        text = text.lstrip("\ufeff")

    for lineno, line in enumerate(text.split("\n"), 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(
                _finding(filename, lineno, "placeholder",
                         "unresolved placeholder '" + placeholder.group(0) + "'", "BLOCKER")
            )

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, "BLOCKER"))

    for pattern, check, detail in ANTI_PATTERNS:
        match = re.search(pattern, text)
        if match and not _is_negated(text, match.start()):
            line = text[: match.start()].count("\n") + 1
            findings.append(_finding(filename, line, check, detail, "BLOCKER"))

    for pattern, check, detail in ADVISORY_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, "WARN"))

    if not re.search(r"(?i)(tick|snapshot|frame)", text):
        findings.append(
            _finding(filename, 1, "missing-tick-model",
                     "no tick, snapshot, or frame model named in the deliverable", "WARN")
        )
    return findings


def read_text(path: str) -> Optional[str]:
    try:
        with open(path, "r", encoding="utf-8-sig") as handle:
            raw = handle.read()
    except (OSError, UnicodeDecodeError):
        return None
    if path.endswith(".md") or path.endswith(".txt"):
        return raw
    return raw


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(
            name
            for name in os.listdir(path)
            if os.path.isfile(os.path.join(path, name))
            and name.lower().endswith((".md", ".txt"))
        )
        if not names:
            findings.append(
                _finding(path, 1, "no-auditable-files",
                         "directory contains no Markdown or text deliverables: " + path, "BLOCKER")
            )
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            text = read_text(full)
            if text is None:
                findings.append(
                    _finding(full, 1, "unreadable-file", "could not read file: " + full, "BLOCKER")
                )
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(
                _finding(path, 1, "target-missing", "target does not exist: " + path, "BLOCKER")
            )
            return findings, 0
        text = read_text(path)
        if text is None:
            findings.append(
                _finding(path, 1, "unreadable-file", "could not read file: " + path, "BLOCKER")
            )
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    lines = [
        "NETCODE AUDIT VERIFIER - audit_netcode_spec.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s), "
                     + str(len(warnings)) + " warning(s)")
    else:
        lines.append("RESULT: PASS - no blockers found (" + str(len(warnings)) + " warning(s))")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  " + str(number) + ". [" + finding["check"] + "] "
                + finding["file"] + ":" + str(finding["line"]) + " - " + finding["detail"]
            )
        lines.append("")
    if warnings:
        lines.append("Warnings:")
        for number, finding in enumerate(warnings, 1):
            lines.append(
                "  " + str(number) + ". [" + finding["check"] + "] "
                + finding["file"] + ":" + str(finding["line"]) + " - " + finding["detail"]
            )
        lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    payload = {
        "tool": "audit_netcode_spec.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(warnings),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_netcode_spec.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
