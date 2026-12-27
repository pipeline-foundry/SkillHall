#!/usr/bin/env python3
"""audit_table_context_packet.py

Deterministic, stdlib-only verifier for table context packets in Markdown
or JSON. Enforces the BLOCKER rules of
references/table-context-packet-rubric.md.

Checks: UTF-8 BOM, unresolved placeholders, missing schema, row count,
null rate, source provenance/hash, freshness, sample labeling and method,
unlabeled head samples, missing full-population aggregates or answer
contract, sample/population and group-count reconciliation, and PII leakage.

CLI: python audit_table_context_packet.py <target> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage error.
Read-only: never mutates the target; --dry-run is an explicit no-op.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
KV_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_ -]*)\s*:\s*(.*?)\s*$")
SAMPLE_HEADER_RE = re.compile(r"(?i)\[SAMPLED\s+ROWS\s*[\u2014-]\s*NOT\s+FOR\s+TOTALS")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)\d{3}[-.]\d{3}[-.]\d{4}(?!\d)")
MASK_RE = re.compile(r"(?i)\[redacted\]|\*\*\*|masked")


def _finding(filename: str, line: int, check: str, detail: str, severity: str = "BLOCKER") -> Dict[str, Any]:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "severity": severity, "blocker": severity == "BLOCKER"}


def _num(value: Any) -> Optional[float]:
    try:
        return float(str(value).strip().replace(",", ""))
    except (ValueError, TypeError):
        return None


def _parse(text: str, filename: str) -> Tuple[Dict[str, str], List[Tuple[int, str]]]:
    fields: Dict[str, str] = {}
    table_lines: List[Tuple[int, str]] = []
    if filename.lower().endswith(".json"):
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("packet JSON must be an object")
        fields = {str(k).strip().lower().replace(" ", "_"): str(v) for k, v in data.items()}
        return fields, []
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if stripped.startswith("|"):
            table_lines.append((lineno, stripped))
            continue
        if not stripped or stripped.startswith("#"):
            continue
        m = KV_RE.match(line)
        if m:
            fields[m.group(1).strip().lower().replace(" ", "_")] = m.group(2).strip().strip('"').strip("'")
    return fields, table_lines


def _audit_fields(fields: Dict[str, str], table_lines: List[Tuple[int, str]], text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    line = 1

    if not (fields.get("schema") or fields.get("columns")):
        findings.append(_finding(filename, line, "missing-schema", "column schema with inferred types required"))
    n_total = _num(fields.get("row_count") or fields.get("n_total"))
    if n_total is None or n_total <= 0:
        findings.append(_finding(filename, line, "missing-row-count", "exact numeric row_count / N_total required"))
    if not (fields.get("null_rate") or fields.get("null_rates") or fields.get("column_null_rates")):
        findings.append(_finding(filename, line, "missing-null-rate", "table-level or per-column null_rate required"))
    if not (fields.get("source_file") or fields.get("source")) or not fields.get("sha256"):
        findings.append(_finding(filename, line, "missing-source-provenance",
                                 "source_file/source and SHA-256 content hash both required"))
    if not (fields.get("extracted_at") or fields.get("freshness")):
        findings.append(_finding(filename, line, "missing-freshness",
                                 "UTC extracted_at timestamp or explicit freshness statement required"))

    if not SAMPLE_HEADER_RE.search(text):
        findings.append(_finding(filename, line, "sample-label-missing",
                                 "missing [SAMPLED ROWS - NOT FOR TOTALS OR RANKINGS] header"))
    sample_method = fields.get("sample_method", "").lower()
    n_sample = _num(fields.get("n_sample"))
    sample_fraction = _num(fields.get("sample_fraction"))
    if not sample_method or n_sample is None or sample_fraction is None:
        findings.append(_finding(filename, line, "missing-sample-spec",
                                 "sample_method, numeric n_sample, and sample_fraction required"))
    if ("head" in sample_method or "first n" in sample_method) and not (
        "order-biased" in sample_method or "head_sample" in sample_method
    ):
        findings.append(_finding(filename, line, "unlabeled-head-sample",
                                 "head/first-N sample must be labeled HEAD_SAMPLE (order-dependent)"))
    if n_total is not None and n_sample is not None and n_sample > n_total:
        findings.append(_finding(filename, line, "sample-exceeds-population",
                                 f"n_sample {n_sample} exceeds N_total {n_total}"))
    group_sum = _num(fields.get("group_count_sum"))
    if group_sum is not None and n_total is not None and abs(group_sum - n_total) > 0.01:
        findings.append(_finding(filename, line, "group-count-reconciliation-fail",
                                 f"group_count_sum {group_sum} != N_total {n_total}"))

    if not (fields.get("full_population_aggregates") or "full_population_aggregates" in text.lower()
            or "Section 2" in text):
        findings.append(_finding(filename, line, "missing-full-population-aggregates",
                                 "exact full-population aggregates computed over all rows required"))
    answer_contract = fields.get("answer_contract", "").lower()
    if not ("never sum" in answer_contract or "do not sum" in answer_contract or
            "answer only from" in answer_contract or "full_population_aggregates or re-run" in answer_contract):
        findings.append(_finding(filename, line, "missing-answer-contract",
                                 "Answer Contract must forbid deriving full-table totals from sample rows"))
    if not fields.get("budget_report"):
        findings.append(_finding(filename, line, "missing-budget-report",
                                 "token budget report (chars/4 estimate vs budget) required", "WARN"))

    redaction_declared = bool(fields.get("redacted_columns"))
    for row_line, row in table_lines:
        if EMAIL_RE.search(row) or PHONE_RE.search(row):
            masked = bool(MASK_RE.search(row))
            if not (redaction_declared and masked):
                findings.append(_finding(filename, row_line, "pii-in-sample",
                                         "unmasked email or phone value in sample rows"))
    return findings


def audit_path(target: str) -> Tuple[List[Dict[str, Any]], int]:
    files = ([os.path.join(target, n) for n in sorted(os.listdir(target))
              if n.lower().endswith((".md", ".json"))]
             if os.path.isdir(target) else [target])
    findings: List[Dict[str, Any]] = []
    audited = 0
    if not files:
        return [_finding(target, 1, "no-auditable-files", "no Markdown/JSON packet found")], 0
    for path in files:
        if not os.path.isfile(path):
            findings.append(_finding(path, 1, "target-missing", "target does not exist"))
            continue
        raw = open(path, "rb").read()
        if raw.startswith(b"\xef\xbb\xbf"):
            findings.append(_finding(path, 1, "utf8-bom", "file contains a UTF-8 BOM"))
            raw = raw[3:]
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            findings.append(_finding(path, 1, "invalid-utf8", f"invalid UTF-8: {exc}"))
            continue
        audited += 1
        for lineno, line in enumerate(text.splitlines(), 1):
            hit = PLACEHOLDER_RE.search(line)
            if hit:
                findings.append(_finding(path, lineno, "unresolved-placeholder",
                                         f"unresolved placeholder {hit.group(0)!r}"))
        try:
            fields, table_lines = _parse(text, path)
        except (ValueError, json.JSONDecodeError) as exc:
            findings.append(_finding(path, 1, "unparseable-packet", f"could not parse packet: {exc}"))
            continue
        findings.extend(_audit_fields(fields, table_lines, text, path))
    return findings, audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    lines = ["TABLE CONTEXT PACKET AUDIT - audit_table_context_packet.py",
             f"Target: {target}", f"Dry run: {dry_run}", "",
             f"RESULT: {'FAIL' if blockers else 'PASS'}" + (f" - {len(blockers)} blocker(s)" if blockers else " - no blockers found"), ""]
    for label, subset in (("Blockers", blockers), ("Warnings", [f for f in findings if not f["blocker"]])):
        if subset:
            lines.append(label + ":")
            for i, f in enumerate(subset, 1):
                lines.append(f"  {i}. [{f['check']}] {f['file']}:{f['line']} - {f['detail']}")
    return "\n".join(lines) + "\n"


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    return json.dumps({
        "tool": "audit_table_context_packet.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(findings) - len(blockers),
        "files_audited": audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_table_context_packet.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    findings, audited = audit_path(args.target)
    print(render_json(findings, args.target, args.dry_run, audited)
          if args.format == "json" else render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
