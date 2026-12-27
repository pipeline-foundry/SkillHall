#!/usr/bin/env python3
"""Deterministic purple-team exercise plan safety & mapping auditor (stdlib only, offline)."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

AUTH_RE = re.compile(r"(?i)\b(written\s+authorization|rules?\s+of\s+engagement|authorized\s+by|sign[- ]?off|roe)\b")
KILL_SWITCH_RE = re.compile(r"(?i)\b(kill[- ]?switch|emergency\s+stop|abort\s+(?:trigger|contact|criteria)|halt\s+procedure)\b")
RED_ACTION_RE = re.compile(r"(?i)\b(red\s+(?:action|emulation|step|procedure)|adversary\s+emulation|T\d{4}(?:\.\d{3})?)\b")
BLUE_TELEMETRY_RE = re.compile(r"(?i)\b(blue\s+telemetry|expected\s+telemetry|log\s+source|edr|siem|sysmon|audit\s+log)\b")
EXPECTED_ALERT_RE = re.compile(r"(?i)\b(expected\s+alert|detection\s+rule|alert\s+criteria|siem\s+alert|expected\s+detection)\b")
ROLLBACK_RE = re.compile(r"(?i)\b(rollback|cleanup|artifact\s+removal|restore\s+state)\b")
UNSAFE_PROD_RE = re.compile(r"(?i)\b(production\s+(?:unrestricted|without\s+guardrails|no\s+approval)|destructive\s+payload\s+in\s+prod|live\s+customer\s+data\s+modification)\b")
PLACEHOLDER_RE = re.compile(r"\b(TBD|TODO|FIXME|XXX)\b", re.IGNORECASE)


def audit_plan(target: Path) -> Dict[str, Any]:
    findings: List[Dict[str, str]] = []
    if not target.is_file():
        return {"status": "FAIL", "target": str(target), "blockers": 1, "findings": [{"severity": "BLOCKER", "rule": "MISSING_PLAN", "detail": f"Exercise plan file not found: {target}"}]}

    raw = target.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append({"severity": "BLOCKER", "rule": "UTF8_BOM", "detail": "Exercise plan contains a UTF-8 BOM."})
    text = raw.decode("utf-8", errors="replace")

    if target.suffix.lower() == ".json":
        try:
            json.loads(text)
        except Exception as exc:
            findings.append({"severity": "BLOCKER", "rule": "INVALID_JSON", "detail": f"Malformed JSON exercise plan: {exc}"})

    if not AUTH_RE.search(text):
        findings.append({"severity": "BLOCKER", "rule": "MISSING_AUTHORIZATION", "detail": "Missing written authorization / Rules of Engagement sign-off."})
    if not KILL_SWITCH_RE.search(text):
        findings.append({"severity": "BLOCKER", "rule": "MISSING_KILL_SWITCH", "detail": "Missing emergency stop / kill-switch trigger and contact."})
    if not RED_ACTION_RE.search(text):
        findings.append({"severity": "BLOCKER", "rule": "MISSING_RED_ACTION", "detail": "Missing explicit red emulation action or ATT&CK technique ID."})
    if not BLUE_TELEMETRY_RE.search(text):
        findings.append({"severity": "BLOCKER", "rule": "MISSING_BLUE_TELEMETRY", "detail": "Missing expected blue-team telemetry / log source mapping."})
    if not EXPECTED_ALERT_RE.search(text):
        findings.append({"severity": "BLOCKER", "rule": "MISSING_EXPECTED_ALERT", "detail": "Missing expected alert / detection validation criteria."})
    if not ROLLBACK_RE.search(text):
        findings.append({"severity": "BLOCKER", "rule": "MISSING_ROLLBACK_CLEANUP", "detail": "Missing post-exercise rollback and artifact cleanup procedure."})
    if UNSAFE_PROD_RE.search(text):
        findings.append({"severity": "BLOCKER", "rule": "UNSAFE_PRODUCTION_SCOPE", "detail": "Plan specifies unsafe or unguarded production/destructive actions."})
    for m in PLACEHOLDER_RE.finditer(text):
        findings.append({"severity": "BLOCKER", "rule": "UNRESOLVED_PLACEHOLDER", "detail": f"Unresolved placeholder '{m.group(0)}'."})

    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    return {"status": "PASS" if not blockers else "FAIL", "target": str(target), "blockers": len(blockers), "findings": findings}


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit purple-team exercise plans for safety guardrails and red-to-blue mapping.")
    parser.add_argument("target", help="Path to a purple-team exercise plan (.md or .json)")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true", help="Read-only audit mode")
    args = parser.parse_args(argv)

    result = audit_plan(Path(args.target))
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
