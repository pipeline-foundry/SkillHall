#!/usr/bin/env python3
"""Deterministic verifier for retrieval pipeline architecture specs.

Checks a deliverable retrieval/grounding spec for the structural contracts that
cannot be deferred: stable chunk identity and provenance, explicit stage order,
a citation-to-source binding, a grounding/abstention path, invalidation on
source version change, server-side tenant scope, and a minimum test matrix.
Also blocks UTF-8 BOM input and unresolved placeholders.

Stdlib only, no network, no writes. Exit 0 = PASS (no blockers), 1 = FAIL.

Usage:
  python audit_retrieval_architecture.py <spec.md> [--format {text,json}] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\b(TBD|TODO|FIXME)\b")

CHECKS = (
    ("missing-chunk-identity", "BLOCKER", r"chunk[_ ]?id", "Chunk identity (chunk_id) is not specified."),
    ("missing-source-identity", "BLOCKER", r"source[_ ]?id", "Immutable source_id is not specified."),
    ("missing-version", "WARN", r"\bversion\b|\bversioned\b|\bhash\b", "No source version or content hash is carried."),
    ("missing-anchor", "BLOCKER", r"\bparagraph\b|\bheading\b|\banchor\b|\boffset\b", "No stable paragraph/heading anchor for citations."),
    ("missing-scope-metadata", "BLOCKER", r"\btenant\b|\bacl\b|\bvisibility\b", "No tenant/ACL scope metadata on chunks."),
    ("missing-fail-closed", "WARN", r"fail[- ]closed|deny by default", "Scope handling is not stated to fail closed."),
    ("missing-stage-rewrite", "WARN", r"\brewrite\b|\bexpansion\b", "Query rewrite/expansion stage is not named."),
    ("missing-stage-retrieval", "BLOCKER", r"\bretriev", "Filtered retrieval stage is not named."),
    ("missing-stage-rerank", "WARN", r"\brerank", "Rerank stage is not named or explicitly deferred."),
    ("missing-stage-assembly", "WARN", r"context assembly|\bdedup|deduplicat", "Context assembly/dedup stage is not named."),
    ("missing-citation-binding", "BLOCKER", r"\bcitation", "No citation binding from answer claims to chunks."),
    ("missing-abstention", "BLOCKER", r"\babstain|\binsufficient evidence|\bno evidence", "No abstention path when evidence is insufficient."),
    ("missing-grounding", "BLOCKER", r"\bgrounding\b|\bgrounded\b", "No grounding check on generated claims."),
    ("missing-invalidation", "BLOCKER", r"invalidat|\bstale\b|\btombston", "No invalidation of chunks/caches on source change."),
    ("missing-reindex", "WARN", r"\breindex|\bre-index", "No reindex trigger on publish/version change."),
    ("missing-test-no-evidence", "WARN", r"no[- ]evidence|empty result", "Test matrix lacks a no-evidence case."),
    ("missing-test-stale", "WARN", r"stale[- ]source|stale source|superseded", "Test matrix lacks a stale-source case."),
    ("missing-test-cross-tenant", "WARN", r"cross[- ]tenant", "Test matrix lacks a cross-tenant case."),
)

STAGE_SEQUENCE = (
    ("query rewrite", r"\brewrite\b|\bexpansion\b"),
    ("filtered retrieval", r"\bretriev"),
    ("rerank", r"\brerank"),
    ("context assembly", r"context assembly|\bdedup"),
    ("citation mapping", r"\bcitation"),
)


def read_spec(path: Path) -> tuple[str, list[dict]]:
    findings: list[dict] = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(
            {
                "id": "utf8-bom",
                "severity": "BLOCKER",
                "message": "Specification file contains a UTF-8 BOM; re-save as UTF-8 without BOM.",
            }
        )
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append({"id": "invalid-utf8", "severity": "BLOCKER", "message": f"Invalid UTF-8: {exc}"})
        return "", findings
    return text, findings


def evaluate(text: str) -> list[dict]:
    findings: list[dict] = []
    if not text.strip():
        findings.append({"id": "empty-spec", "severity": "BLOCKER", "message": "Specification is empty."})
        return findings

    hit = PLACEHOLDER.search(text)
    if hit:
        line = text[: hit.start()].count("\n") + 1
        findings.append(
            {
                "id": "placeholder-token",
                "severity": "BLOCKER",
                "message": f"Unresolved placeholder {hit.group(1)!r} at line {line}; resolve before sign-off.",
            }
        )

    for check_id, severity, pattern, message in CHECKS:
        if not re.search(pattern, text, re.IGNORECASE):
            findings.append({"id": check_id, "severity": severity, "message": message})

    positions: list[tuple[str, int]] = []
    for label, pattern in STAGE_SEQUENCE:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            positions.append((label, match.start()))
    if len(positions) == len(STAGE_SEQUENCE):
        for (prev_label, prev_pos), (label, pos) in zip(positions, positions[1:]):
            if pos < prev_pos:
                findings.append(
                    {
                        "id": "stage-order-inverted",
                        "severity": "WARN",
                        "message": f"Stage {label!r} is described before {prev_label!r}; confirm the intended order.",
                    }
                )
                break

    return findings


def render(findings: list[dict], target: Path, fmt: str) -> str:
    blockers = [f for f in findings if f["severity"] == "BLOCKER"]
    status = "PASS" if not blockers else "FAIL"
    if fmt == "json":
        return json.dumps(
            {
                "target": str(target),
                "status": status,
                "exit_code": 0 if status == "PASS" else 1,
                "blockers": len(blockers),
                "warnings": len(findings) - len(blockers),
                "findings": findings,
            },
            indent=2,
        )
    lines = [f"TARGET: {target}", f"STATUS: {status}", f"BLOCKERS: {len(blockers)}", f"WARNINGS: {len(findings) - len(blockers)}"]
    for finding in findings:
        lines.append(f"  [{finding['severity']}] {finding['id']}: {finding['message']}")
    lines.append(f"RESULT: {status}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a retrieval pipeline architecture specification.")
    parser.add_argument("target", help="Path to the retrieval architecture spec (.md or .txt)")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Evaluate and report only; confirm no report artifact is written (this verifier never writes).",
    )
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.is_file():
        payload = {"target": str(target), "status": "FAIL", "exit_code": 1, "findings": [
            {"id": "target-missing", "severity": "BLOCKER", "message": f"Target not found: {target}"}
        ]}
        print(json.dumps(payload, indent=2) if args.format == "json" else f"STATUS: FAIL\n  [BLOCKER] target-missing: {target}")
        return 1

    text, findings = read_spec(target)
    if text:
        findings.extend(evaluate(text))

    print(render(findings, target, args.format))
    if args.dry_run:
        print("NOTE: dry-run selected; no report artifact was written.")
    return 0 if not any(f["severity"] == "BLOCKER" for f in findings) else 1


if __name__ == "__main__":
    sys.exit(main())
