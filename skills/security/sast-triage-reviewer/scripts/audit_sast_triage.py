#!/usr/bin/env python3
"""Deterministic SAST triage review & SARIF dismissal auditor (stdlib only, offline)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

CWE_RE = re.compile(r"\bCWE-\d{1,4}\b")
FILE_LINE_RE = re.compile(r"\b[A-Za-z0-9_./-]+\.[A-Za-z0-9]{1,6}:\d+\b")
DATAFLOW_RE = re.compile(r"(?i)\b(source|sink|dataflow|taint|sanitizer|reachab|call\s+path)\b")
DISMISSAL_RE = re.compile(r"(?i)\b(false\s+positive|won'?t\s+fix|dismissed|suppressed|ignored)\b")
RATIONALE_RE = re.compile(r"(?i)\b(rationale|evidence|justification|verified\s+by|mitigated\s+by|ticket|jira|issue\s*#\d+)\b")
BLANKET_SUPPRESS_RE = re.compile(r"(?m)(?:#\s*(?:noqa|nosec)\s*$|//\s*eslint-disable-next-line\s*$|\bnosec\b(?!.*(?:ticket|issue|cwe|reason|because|#\d+)))", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"\b(TBD|TODO|FIXME|XXX)\b", re.IGNORECASE)


def audit_sarif(data: Dict[str, Any]) -> List[Dict[str, str]]:
    findings: List[Dict[str, str]] = []
    runs = data.get("runs", [])
    if not isinstance(runs, list) or not runs:
        return [{"severity": "BLOCKER", "rule": "EMPTY_SARIF_RUNS", "detail": "SARIF report has no runs."}]
    for run in runs:
        for res in run.get("results", []) or []:
            level = str(res.get("level", "")).lower()
            suppressions = res.get("suppressions", []) or []
            if level in ("error", "critical", "high") and suppressions:
                for sup in suppressions:
                    just = str(sup.get("justification", "")).strip()
                    if len(just) < 15:
                        findings.append({"severity": "BLOCKER", "rule": "UNJUSTIFIED_HIGH_SUPPRESSION", "detail": f"Rule {res.get('ruleId', '?')} suppressed without concrete justification."})
            locs = res.get("locations", []) or []
            if not locs:
                findings.append({"severity": "BLOCKER", "rule": "MISSING_LOCATION_ANCHOR", "detail": f"Rule {res.get('ruleId', '?')} lacks file:line physicalLocation."})
    return findings


def audit_triage(target: Path) -> Dict[str, Any]:
    findings: List[Dict[str, str]] = []
    if not target.is_file():
        return {"status": "FAIL", "target": str(target), "blockers": 1, "findings": [{"severity": "BLOCKER", "rule": "MISSING_FILE", "detail": f"Triage artifact not found: {target}"}]}

    raw = target.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append({"severity": "BLOCKER", "rule": "UTF8_BOM", "detail": "Artifact contains a UTF-8 BOM."})
    text = raw.decode("utf-8", errors="replace")

    if target.suffix.lower() in (".sarif", ".json"):
        try:
            data = json.loads(text)
            if isinstance(data, dict) and "runs" in data:
                findings.extend(audit_sarif(data))
        except Exception as exc:
            findings.append({"severity": "BLOCKER", "rule": "INVALID_JSON", "detail": f"Malformed SARIF/JSON: {exc}"})
    else:
        if not CWE_RE.search(text):
            findings.append({"severity": "BLOCKER", "rule": "MISSING_CWE", "detail": "Triage report lacks CWE identifier(s)."})
        if not FILE_LINE_RE.search(text):
            findings.append({"severity": "BLOCKER", "rule": "MISSING_FILE_LINE_ANCHOR", "detail": "Triage report lacks concrete file:line anchors."})
        if not DATAFLOW_RE.search(text):
            findings.append({"severity": "BLOCKER", "rule": "MISSING_DATAFLOW_PROOF", "detail": "Triage report lacks source-to-sink dataflow / reachability analysis."})
        if DISMISSAL_RE.search(text) and not RATIONALE_RE.search(text):
            findings.append({"severity": "BLOCKER", "rule": "UNVERIFIED_DISMISSAL", "detail": "Finding dismissed/suppressed without documented rationale or evidence."})
        if BLANKET_SUPPRESS_RE.search(text):
            findings.append({"severity": "BLOCKER", "rule": "BLANKET_SUPPRESSION_PRAGMA", "detail": "Blanket suppression pragma (# noqa / # nosec / eslint-disable) without ticket or justification."})
        for m in PLACEHOLDER_RE.finditer(text):
            findings.append({"severity": "BLOCKER", "rule": "UNRESOLVED_PLACEHOLDER", "detail": f"Unresolved placeholder '{m.group(0)}'."})

    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    return {"status": "PASS" if not blockers else "FAIL", "target": str(target), "blockers": len(blockers), "findings": findings}


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit SAST triage reports and SARIF suppressions.")
    parser.add_argument("target", help="Path to a SAST triage markdown or SARIF/JSON file")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true", help="Read-only audit mode")
    args = parser.parse_args(argv)

    result = audit_triage(Path(args.target))
    result["dry_run"] = bool(args.dry_run)
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(f"STATUS: {result['status']} (blockers={result['blockers']})")
        for f in result["findings"]:
            print(f"  [{f['severity']}] {f['rule']}: {f['detail']}")
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
