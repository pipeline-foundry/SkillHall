#!/usr/bin/env python3
"""audit_world_architecture.py

Deterministic, standard-library-only verifier for persistent online game world
architecture decision records (ADRs). Implements the blocker checks of
references/world-architecture-rubric.md.

Audits a deliverable spec (Markdown file, or directory of Markdown files) for:

  * missing authoritative ownership / authority-epoch map
  * missing cross-shard or cross-region transfer fencing
  * missing bounded persistence or commit model
  * missing reconnection and idempotent replay rules
  * missing state isolation boundaries
  * missing overload / backpressure behaviour
  * missing recovery and split-brain prevention
  * missing monitoring and observability signals
  * missing abuse and security boundaries
  * missing invariants or conservation statement
  * unresolved placeholders (TBD / TODO / FIXME)
  * UTF-8 BOM or invalid encoding

CLI: python audit_world_architecture.py <target> [--format {text,json}] [--dry-run]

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
PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme)\b")
EVIDENCE_RE = re.compile(
    r"(?i)\b(no performance guarantee|unverified|unmeasured|assumption\w*|hypothes\w*|measure\w*)\b"
)
NUMERIC_CLAIM_RE = re.compile(r"(?i)\b\d[\d,]*\s*(ms|rps|qps|tps|players|ccu|ops/s)\b")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)\b(authoritative|authority|ownership)\b",
     "missing-ownership-map",
     "no authoritative ownership or authority-epoch map"),
    (r"(?i)\b(fence\w*|fencing|ownership\s+epoch|handoff\s+epoch)\b",
     "missing-transfer-fencing",
     "no cross-shard or cross-region transfer fencing mechanism"),
    (r"(?i)\b(checkpoint\w*|transaction\s+log|event\s+log|snapshot)\b",
     "missing-bounded-persistence",
     "no bounded persistence or commit model"),
    (r"(?i)\b(reconnect\w*|resume\s+token|idempoten\w*)\b",
     "missing-reconnect-idempotency",
     "no reconnection or idempotent replay rules"),
    (r"(?i)\b(isolation|tenan\w*|cross-shard\s+leak\w*)\b",
     "missing-state-isolation",
     "no state isolation boundaries"),
    (r"(?i)\b(backpressure|back-pressure|admission\s+control|load\s+shed\w*)\b",
     "missing-overload-behaviour",
     "no overload or backpressure behaviour"),
    (r"(?i)\b(recovery|takeover|split-brain)\b",
     "missing-recovery",
     "no recovery, takeover, or split-brain prevention"),
    (r"(?i)\b(monitoring|observability|telemetry|metric\w*)\b",
     "missing-monitoring",
     "no monitoring or observability signals"),
    (r"(?i)\b(abuse|authoriz\w*|rate\s+limit\w*|audit\s+trail)\b",
     "missing-abuse-boundaries",
     "no abuse or security boundaries"),
    (r"(?i)\b(invariant\w*|conserv\w*)\b",
     "missing-invariants",
     "no invariants or conservation statement"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": blocker}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    for lineno, line in enumerate(text.split("\n"), 1):
        marker = PLACEHOLDER_LINE_RE.search(line)
        if marker:
            findings.append(_finding(
                filename, lineno, "placeholder",
                "unresolved placeholder '" + marker.group(0) + "'"))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))

    if not EVIDENCE_RE.search(text):
        findings.append(_finding(
            filename, 1, "missing-evidence-labelling",
            "no assumption, unverified, or no-performance-guarantee labelling", False))
    elif NUMERIC_CLAIM_RE.search(text):
        findings.append(_finding(
            filename, 1, "numeric-claim-present",
            "numeric scale claims present; confirm each carries evidence or an assumption tag", False))

    return findings


def read_text(path: str) -> Tuple[Optional[str], List[Dict]]:
    findings: List[Dict] = []
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, [_finding(path, 1, "unreadable-file", "could not read file: " + path)]
    if raw.startswith(BOM):
        findings.append(_finding(path, 1, "utf8-bom",
                                 "file starts with a UTF-8 BOM; must be UTF-8 without BOM"))
        raw = raw[len(BOM):]
    try:
        return raw.decode("utf-8"), findings
    except UnicodeDecodeError:
        findings.append(_finding(path, 1, "invalid-encoding",
                                 "file is not valid UTF-8: " + path))
        return None, findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     "directory contains no Markdown spec files: " + path))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, read_findings = read_text(full)
            findings.extend(read_findings)
            if text is None:
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     "target does not exist: " + path))
            return findings, 0
        text, read_findings = read_text(path)
        findings.extend(read_findings)
        if text is None:
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))

    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    advisories = [f for f in findings if not f.get("blocker")]
    lines = [
        "WORLD ARCHITECTURE AUDIT - audit_world_architecture.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  " + str(number) + ". [" + str(finding["check"]) + "] "
                + str(finding["file"]) + ":" + str(finding.get("line", 1))
                + " - " + str(finding["detail"])
            )
    if advisories:
        lines.append("Advisories:")
        for number, finding in enumerate(advisories, 1):
            lines.append(
                "  " + str(number) + ". [" + str(finding["check"]) + "] "
                + str(finding["file"]) + ":" + str(finding.get("line", 1))
                + " - " + str(finding["detail"])
            )
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    advisories = [f for f in findings if not f.get("blocker")]
    payload = {
        "tool": "audit_world_architecture.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(advisories),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_world_architecture.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f.get("blocker") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
