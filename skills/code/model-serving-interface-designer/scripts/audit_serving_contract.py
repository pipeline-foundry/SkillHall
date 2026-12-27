#!/usr/bin/env python3
"""Deterministic verifier for a model-serving interface contract document.

Stdlib only, no network, read-only. Exit 0 = PASS, 1 = FAIL (fail-closed).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

BOM_BYTES = b"\xef\xbb\xbf"
PLACEHOLDER_RE = re.compile(r"\b(?:TBD|TODO|FIXME|XXX)\b")

RULES = (
    (
        "missing-contract-version",
        "BLOCKER",
        "require",
        re.compile(r"(?i)contract[_ ]version|\bv\d+(\.\d+)?\b"),
        "No contract version identifier; clients cannot negotiate compatibility.",
    ),
    (
        "missing-request-schema",
        "BLOCKER",
        "require",
        re.compile(r"(?i)(^|\n)#+\s*request|request\s+(schema|fields?|payload)"),
        "No request schema section naming fields and types.",
    ),
    (
        "missing-response-schema",
        "BLOCKER",
        "require",
        re.compile(r"(?i)(^|\n)#+\s*response|response\s+(schema|fields?|payload)"),
        "No response schema section.",
    ),
    (
        "missing-error-contract",
        "BLOCKER",
        "require",
        re.compile(r"(?i)\berror\b[\s\S]{0,200}\b(code|status|retryable)\b"),
        "No structured error contract with code/status/retryable.",
    ),
    (
        "missing-request-correlation",
        "BLOCKER",
        "require",
        re.compile(r"(?i)request[_ ]id"),
        "No request identifier for correlating client and server logs.",
    ),
    (
        "missing-preprocessing-boundary",
        "BLOCKER",
        "require",
        re.compile(r"(?i)preprocess|postprocess|transformation boundary|normaliz"),
        "Preprocessing boundary not stated; training and serving can diverge silently.",
    ),
    (
        "missing-deadline-layers",
        "BLOCKER",
        "require",
        re.compile(r"(?i)\b(timeout|deadline)\b"),
        "No timeout or deadline layers specified.",
    ),
    (
        "missing-compatibility-policy",
        "BLOCKER",
        "require",
        re.compile(r"(?i)compatib|deprecat|breaking change"),
        "No compatibility or deprecation policy for existing clients.",
    ),
    (
        "unversioned-breaking-change",
        "BLOCKER",
        "forbid",
        re.compile(r"(?i)\bno version bump\b|\bwithout (a )?version\b"),
        "Breaking change declared without a version bump.",
    ),
    (
        "plaintext-error-response",
        "BLOCKER",
        "forbid",
        re.compile(r"(?i)plain[- ]?text\s+(500|error)|500\s+plain[- ]?text"),
        "Errors returned as plain text; no machine-readable error contract.",
    ),
    (
        "missing-batching-semantics",
        "WARN",
        "require",
        re.compile(r"(?i)\bbatch"),
        "No batching semantics; throughput assumptions are unstated.",
    ),
    (
        "missing-partial-failure",
        "WARN",
        "require",
        re.compile(r"(?i)partial|per-item"),
        "No per-item failure isolation described for batched requests.",
    ),
    (
        "missing-retry-semantics",
        "WARN",
        "require",
        re.compile(r"(?i)retry|idempoten"),
        "No retry or idempotency guidance.",
    ),
    (
        "unresolved-placeholder",
        "BLOCKER",
        "forbid",
        PLACEHOLDER_RE,
        "Unresolved TBD/TODO/FIXME/XXX placeholder inside the contract.",
    ),
)


def classify(text: str):
    findings = []
    for rule_id, severity, mode, pattern, message in RULES:
        hit = pattern.search(text) is not None
        if (mode == "require" and not hit) or (mode == "forbid" and hit):
            findings.append({"id": rule_id, "severity": severity, "message": message})
    return findings


def load_target(target: Path):
    try:
        raw = target.read_bytes()
    except OSError as exc:
        return None, [{"id": "unreadable-target", "severity": "BLOCKER", "message": f"Cannot read target: {exc}"}]
    if raw.startswith(BOM_BYTES):
        return None, [{"id": "utf8-bom", "severity": "BLOCKER", "message": "Target file starts with a UTF-8 BOM."}]
    try:
        return raw.decode("utf-8"), None
    except UnicodeDecodeError as exc:
        return None, [{"id": "invalid-utf8", "severity": "BLOCKER", "message": f"Target is not valid UTF-8: {exc}"}]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Audit a model-serving interface contract document.")
    parser.add_argument("target", help="Path to the contract markdown file")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--dry-run", action="store_true", help="Read-only check mode (default behavior)")
    args = parser.parse_args(argv)

    target = Path(args.target)
    text, errors = load_target(target)
    findings = errors if errors is not None else classify(text)
    blockers = [item for item in findings if item["severity"] == "BLOCKER"]
    warnings = [item for item in findings if item["severity"] == "WARN"]
    result = "FAIL" if blockers else "PASS"

    if args.format == "json":
        print(
            json.dumps(
                {
                    "result": result,
                    "target": str(target),
                    "blockers": len(blockers),
                    "warnings": len(warnings),
                    "findings": findings,
                },
                indent=2,
            )
        )
    else:
        print(f"RESULT: {result}")
        print(f"target: {target}")
        print(f"blockers: {len(blockers)}  warnings: {len(warnings)}")
        for item in findings:
            print(f"  [{item['severity']}] {item['id']}: {item['message']}")
    return 0 if result == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())