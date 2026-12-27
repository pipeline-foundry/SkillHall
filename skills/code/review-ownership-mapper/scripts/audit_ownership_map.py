#!/usr/bin/env python3
"""Deterministic verifier for review-ownership-mapper audit deliverables.

Validates a supplied ownership-audit deliverable (Markdown) against the
structural and evidential contract in references/ownership-map-rubric.md.

Python 3.10+ standard library only. Zero network access. Read-only and
deterministic: identical input bytes always yield identical findings.

Exit codes:
    0 = PASS (no BLOCKER findings)
    1 = FAIL-CLOSED (one or more BLOCKER findings, or target unreadable)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional, Sequence

BOM_BYTES = b"\xef\xbb\xbf"
ZERO_WIDTH = ("\u200b", "\u200c", "\u200d", "\u2060")

FINDING_TOKENS = (
    "PRECEDENCE_TRAP",
    "UNOWNED_PATH",
    "CRITICAL_UNOWNED",
    "DEAD_PATTERN",
    "STALE_HANDLE",
    "UNASSIGNABLE_OWNER",
    "BUS_FACTOR_RISK",
    "REVIEW_BOTTLENECK",
)

PLACEHOLDER_PATTERNS = (
    (re.compile(r"\bTBD\b"), "unresolved placeholder TBD"),
    (re.compile(r"\bTODO\b"), "unresolved placeholder TODO"),
    (re.compile(r"\bFIXME\b"), "unresolved placeholder FIXME"),
)

REQUIRED_SECTIONS = (
    ("rule_inventory", re.compile(r"(?im)^#{1,6}[^\n]*rule inventory")),
    ("path_resolution", re.compile(r"(?im)^#{1,6}[^\n]*(path[- ]to[- ]owner|resolution)")),
    ("pattern_handle_validation", re.compile(r"(?im)^#{1,6}[^\n]*(pattern|handle|glob)")),
    ("concentration", re.compile(r"(?im)^#{1,6}[^\n]*(concentration|bus[- ]factor|bottleneck)")),
    ("audit_receipt", re.compile(r"(?im)^#{1,6}[^\n]*receipt")),
)

PRECEDENCE_DECLARATION = re.compile(
    r"(?i)(last[- ]match[- ]wins|first[- ]match[- ]wins|precedence\s+(semantics|order|rule)\s*:)"
)
RECEIPT_STATUS = re.compile(r"(?im)^[^\n]*\bstatus\b[^\n]*[:\-][^\n]*?\b(PASS|FAIL|UNRESOLVED)\b")


@dataclass
class Finding:
    check: str
    severity: str
    message: str
    line: int = 0


def table_blocks(text: str) -> List[List[str]]:
    """Return every markdown table as a list of stripped row lines."""
    blocks: List[List[str]] = []
    current: List[str] = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("|") and stripped.count("|") >= 2:
            current.append(stripped)
            continue
        if len(current) >= 2:
            blocks.append(current)
        current = []
    if len(current) >= 2:
        blocks.append(current)
    return blocks


def data_row_count(block: Sequence[str]) -> int:
    return max(0, len(block) - 2)


def find_table(blocks: Sequence[Sequence[str]], *needles: str) -> Optional[List[str]]:
    for block in blocks:
        header = block[0].lower()
        if all(needle in header for needle in needles):
            return list(block)
    return None


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def audit_text(text: str) -> List[Finding]:
    findings: List[Finding] = []
    blocks = table_blocks(text)

    for char in ZERO_WIDTH:
        if char in text:
            findings.append(Finding("encoding", "BLOCKER", "hidden zero-width character in deliverable"))

    for pattern, message in PLACEHOLDER_PATTERNS:
        for match in pattern.finditer(text):
            findings.append(Finding("placeholders", "BLOCKER", message, line_of(text, match.start())))

    for name, pattern in REQUIRED_SECTIONS:
        if pattern.search(text) is None:
            findings.append(Finding("required_sections", "BLOCKER", "missing required section: " + name))

    if PRECEDENCE_DECLARATION.search(text) is None:
        findings.append(
            Finding("precedence_declaration", "BLOCKER", "precedence semantics (last-match-wins or first-match-wins) not declared")
        )

    inventory = find_table(blocks, "pattern", "owner")
    if inventory is None:
        findings.append(Finding("rule_inventory", "BLOCKER", "no rule inventory table with pattern and owners columns"))
    elif data_row_count(inventory) < 2:
        findings.append(Finding("rule_inventory", "BLOCKER", "rule inventory holds fewer than 2 rules"))

    resolution = find_table(blocks, "path", "owner")
    if resolution is None:
        findings.append(Finding("path_resolution", "BLOCKER", "no path-to-owner resolution table"))
    elif data_row_count(resolution) < 3:
        findings.append(Finding("path_resolution", "BLOCKER", "resolution table holds fewer than 3 resolved paths"))

    samples = find_table(blocks, "expected", "actual")
    if samples is None:
        findings.append(Finding("sample_tests", "BLOCKER", "no sample path test table comparing expected and actual owner"))
    elif data_row_count(samples) < 2:
        findings.append(Finding("sample_tests", "BLOCKER", "fewer than 2 sample path resolution tests"))

    status_match = RECEIPT_STATUS.search(text)
    if status_match is None:
        findings.append(Finding("receipt_status", "BLOCKER", "no receipt STATUS line (PASS, FAIL, or [UNRESOLVED])"))
        return findings
    status = status_match.group(1).upper()

    open_tags = [token for token in FINDING_TOKENS if token in text]
    if status == "PASS" and open_tags:
        findings.append(
            Finding(
                "status_consistency",
                "BLOCKER",
                "receipt claims PASS while open findings remain: " + ", ".join(open_tags),
            )
        )
    if status == "FAIL" and not open_tags:
        findings.append(Finding("status_consistency", "BLOCKER", "receipt claims FAIL but names no finding tag"))
    if status == "UNRESOLVED" and "[UNRESOLVED]" not in text:
        findings.append(Finding("status_consistency", "BLOCKER", "receipt claims UNRESOLVED without an [UNRESOLVED] item"))
    if status == "FAIL" and "[ESCALATE]" not in text:
        findings.append(Finding("escalation", "BLOCKER", "FAIL receipt lacks an [ESCALATE] REASON / EVIDENCE / REQUIRED_DECISION line"))

    for token in ("REVIEW_BOTTLENECK", "BUS_FACTOR_RISK"):
        for index, raw_line in enumerate(text.splitlines(), start=1):
            if token in raw_line and not re.search(r"\d", raw_line):
                findings.append(Finding("quantified_findings", "BLOCKER", token + " stated without counts", index))

    if "[UNRESOLVED]" in text and not re.search(r"(?i)\[UNRESOLVED\][^\n]*(missing|not supplied|unknown|no tree)", text):
        findings.append(Finding("unresolved_evidence", "WARN", "[UNRESOLVED] item does not name the missing evidence"))
    if status == "PASS" and re.search(r"(?i)\b(50|60|70|80|90|100)\s?%\b", text) is None:
        findings.append(Finding("concentration_numbers", "INFO", "no share percentages found; confirm concentration was measured"))
    return findings


def render_text(target: Path, findings: Sequence[Finding], dry_run: bool) -> str:
    blockers = [item for item in findings if item.severity == "BLOCKER"]
    warnings = [item for item in findings if item.severity == "WARN"]
    infos = [item for item in findings if item.severity == "INFO"]
    mode = "dry-run" if dry_run else "verify"
    lines = [f"TARGET: {target} ({mode})"]
    for item in findings:
        suffix = f" line={item.line}" if item.line else ""
        lines.append(f"[{item.severity}] {item.check}: {item.message}{suffix}")
    verdict = "PASS" if not blockers else "FAIL"
    lines.append(f"STATUS: {verdict} (blockers={len(blockers)}, warnings={len(warnings)}, info={len(infos)})")
    return "\n".join(lines)


def render_json(target: Path, findings: Sequence[Finding], dry_run: bool) -> str:
    blockers = [item for item in findings if item.severity == "BLOCKER"]
    payload = {
        "target": str(target),
        "dry_run": dry_run,
        "status": "PASS" if not blockers else "FAIL",
        "blocker_count": len(blockers),
        "warning_count": len([item for item in findings if item.severity == "WARN"]),
        "findings": [asdict(item) for item in findings],
    }
    return json.dumps(payload, indent=2)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_ownership_map.py")
    parser.add_argument("target", help="Path to the ownership-audit deliverable (Markdown)")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format")
    parser.add_argument("--dry-run", action="store_true", help="Read-only replay; findings are identical")
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.is_file():
        finding = Finding("target", "BLOCKER", "target is not a readable file: " + target.name)
        print(render_json(target, [finding], args.dry_run) if args.format == "json" else render_text(target, [finding], args.dry_run))
        return 1

    raw = target.read_bytes()
    findings: List[Finding] = []
    if raw.startswith(BOM_BYTES):
        findings.append(Finding("encoding", "BLOCKER", "file starts with a UTF-8 BOM; must be UTF-8 without BOM"))
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(Finding("encoding", "BLOCKER", f"file is not valid UTF-8: {exc.reason} at byte {exc.start}"))
        print(render_json(target, findings, args.dry_run) if args.format == "json" else render_text(target, findings, args.dry_run))
        return 1

    findings.extend(audit_text(text))
    print(render_json(target, findings, args.dry_run) if args.format == "json" else render_text(target, findings, args.dry_run))
    return 1 if any(item.severity == "BLOCKER" for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())