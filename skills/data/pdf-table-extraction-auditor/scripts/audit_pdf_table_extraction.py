#!/usr/bin/env python3
"""audit_pdf_table_extraction.py

Deterministic, stdlib-only verifier for extracted PDF table artifacts
(Markdown, CSV, or JSON). Enforces the BLOCKER rules of
references/pdf-table-extraction-rubric.md.

Checks: UTF-8 BOM, unresolved placeholders, header/separator column counts,
ragged rows, merged-cell shifts into numeric columns, footnote contamination,
missing unit labels, missing numeric totals, failed total reconciliation,
missing page locators, and decreasing page reading order.

CLI: python audit_pdf_table_extraction.py <target> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage error.
Read-only: never mutates the target; --dry-run is an explicit no-op.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
NUM_RE = re.compile(r"^[\s(]?[-+]?\$?\d[\d,]*(?:\.\d+)?%?[\s)]?$")
FOOTNOTE_CELL_RE = re.compile(r"(?:\d[\d,.]*\s*(?:\[\d+\]|\u2020|\u2021|\*)|see\s+footnote)", re.I)
UNIT_RE = re.compile(r"(?i)\b(usd|eur|gbp|%|percent|thousands|millions|rows|count|units?|months?|seconds?)\b|\([^)]+\)")
PAGE_RE = re.compile(r"(?i)\bpage\s+(\d+)|\bp\.\s*(\d+)|\"source_page\"\s*:\s*(\d+)")
TOTAL_LABEL_RE = re.compile(r"(?i)^(?:grand\s+|sub)?total\b")
SEPARATOR_RE = re.compile(r"^\|[\s:|-]+\|$")


def _finding(filename: str, line: int, check: str, detail: str, severity: str = "BLOCKER") -> Dict[str, Any]:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": severity,
        "blocker": severity == "BLOCKER",
    }


def _split_md_row(line: str) -> List[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in s.split("|")]


def _number(cell: str) -> Optional[float]:
    cleaned = cell.strip().strip("()$% ").replace(",", "")
    if not re.fullmatch(r"[-+]?\d+(?:\.\d+)?", cleaned):
        return None
    value = float(cleaned)
    return -value if cell.strip().startswith("(") else value


def _md_tables(lines: List[str]) -> List[Dict[str, Any]]:
    tables: List[Dict[str, Any]] = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and i + 1 < len(lines) and SEPARATOR_RE.match(lines[i + 1].strip()):
            header = _split_md_row(line)
            sep = _split_md_row(lines[i + 1])
            rows: List[Tuple[int, List[str]]] = []
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append((j + 1, _split_md_row(lines[j])))
                j += 1
            tables.append({"line": i + 1, "header": header, "sep": sep, "rows": rows, "context": lines[max(0, i - 3) : i]})
            i = j
        else:
            i += 1
    return tables


def _csv_table(text: str) -> List[Dict[str, Any]]:
    rows = list(csv.reader(io.StringIO(text)))
    if not rows:
        return []
    return [{
        "line": 1,
        "header": [c.strip() for c in rows[0]],
        "sep": [c.strip() for c in rows[0]],
        "rows": [(idx + 2, [c.strip() for c in row]) for idx, row in enumerate(rows[1:])],
        "context": [],
    }]


def _json_tables(raw: str) -> List[Dict[str, Any]]:
    data = json.loads(raw)
    entries = data.get("tables", []) if isinstance(data, dict) else data
    tables: List[Dict[str, Any]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        header = [str(c) for c in entry.get("header", [])]
        rows = [(int(entry.get("page", 1)), [str(c) for c in row]) for row in entry.get("rows", [])]
        context = [f"Page {entry.get('page', '')}"] if entry.get("page") else []
        tables.append({"line": 1, "header": header, "sep": list(header), "rows": rows, "context": context,
                       "source_page": entry.get("page")})
    return tables


def _audit_table(table: Dict[str, Any], filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    line = int(table["line"])
    header = table["header"]
    sep = table["sep"]
    rows = table["rows"]

    if not header or any(not h for h in header):
        findings.append(_finding(filename, line, "missing-header", "table header is empty or has blank column names"))
    if len(set(header)) != len(header):
        findings.append(_finding(filename, line, "duplicate-header", "table header contains duplicate column names"))
    if len(sep) != len(header):
        findings.append(_finding(filename, line, "header-separator-mismatch",
                                 f"separator has {len(sep)} columns but header has {len(header)}"))

    for row_line, cells in rows:
        if len(cells) != len(header):
            findings.append(_finding(filename, row_line, "ragged-row-column-count",
                                     f"row has {len(cells)} cells; header declares {len(header)}"))
        for cidx, cell in enumerate(cells):
            if FOOTNOTE_CELL_RE.search(cell) and _number(cell) is not None:
                findings.append(_finding(filename, row_line, "footnote-contamination",
                                         f"numeric cell {cidx + 1} carries a footnote marker: {cell!r}"))
            elif re.search(r"(?i)see\s+footnote", cell):
                findings.append(_finding(filename, row_line, "footnote-contamination",
                                         f"footnote text fused into cell {cidx + 1}: {cell!r}"))

    non_total = [(ln, cells) for ln, cells in rows if not (cells and TOTAL_LABEL_RE.match(cells[0]))]
    numeric_cols: List[int] = []
    for cidx in range(len(header)):
        vals = [cells[cidx] for _ln, cells in non_total if cidx < len(cells)]
        numeric_hits = sum(1 for v in vals if NUM_RE.match(v))
        if vals and numeric_hits >= max(2, len(vals) // 2 + 1):
            numeric_cols.append(cidx)

    for row_line, cells in non_total:
        for cidx in numeric_cols:
            if cidx >= len(cells):
                continue
            cell = cells[cidx]
            if cell and not NUM_RE.match(cell) and not FOOTNOTE_CELL_RE.search(cell):
                findings.append(_finding(filename, row_line, "merged-cell-shift",
                                         f"non-numeric value in numeric column {cidx + 1}: {cell!r}"))
            elif not cell:
                findings.append(_finding(filename, row_line, "empty-numeric-cell",
                                         f"blank cell in numeric column {cidx + 1}", "WARN"))

    context_text = "\n".join(list(table["context"]) + header)
    if numeric_cols and not UNIT_RE.search(context_text):
        findings.append(_finding(filename, line, "missing-unit-label",
                                 "numeric table lacks a unit label in header or attached unit line"))

    total_rows = [(ln, cells) for ln, cells in rows if cells and TOTAL_LABEL_RE.match(cells[0])]
    if numeric_cols and not total_rows:
        findings.append(_finding(filename, line, "missing-numeric-total",
                                 "numeric table has no printed total row to reconcile"))
    if total_rows:
        t_line, t_cells = total_rows[0]
        t_idx = rows.index((t_line, t_cells))
        for cidx in numeric_cols:
            declared = _number(t_cells[cidx]) if cidx < len(t_cells) else None
            parts = [_number(cells[cidx]) for _ln, cells in rows[:t_idx] if cidx < len(cells)]
            parts = [p for p in parts if p is not None]
            if declared is None or not parts:
                findings.append(_finding(filename, t_line, "total-reconciliation-fail",
                                         f"column {cidx + 1} total is missing or non-numeric"))
            elif abs(sum(parts) - declared) > 0.02:
                findings.append(_finding(filename, t_line, "total-reconciliation-fail",
                                         f"column {cidx + 1}: printed total {declared} != sum {round(sum(parts), 4)}"))

    locator = PAGE_RE.search(context_text) or table.get("source_page")
    if not locator:
        findings.append(_finding(filename, line, "missing-page-locator",
                                 "table has no page locator in the preceding lines or source_page field"))
    return findings


def _audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    lines = text.splitlines()
    for lineno, line in enumerate(lines, 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(_finding(filename, lineno, "unresolved-placeholder",
                                     f"unresolved placeholder {hit.group(0)!r}"))
    pages = []
    for line in lines:
        m = re.search(r"(?i)\bpage\s+(\d+)", line)
        if m:
            pages.append(int(m.group(1)))
    if any(b < a for a, b in zip(pages, pages[1:])):
        findings.append(_finding(filename, 1, "reading-order-error",
                                 f"page sequence is not monotonic: {pages}"))

    lower = filename.lower()
    try:
        if lower.endswith(".csv"):
            tables = _csv_table(text)
        elif lower.endswith(".json"):
            tables = _json_tables(text)
        else:
            tables = _md_tables(lines)
    except (ValueError, json.JSONDecodeError) as exc:
        findings.append(_finding(filename, 1, "unparseable-artifact", f"could not parse table artifact: {exc}"))
        return findings
    if not tables:
        findings.append(_finding(filename, 1, "no-auditable-table", "no Markdown/CSV/JSON table found"))
    for table in tables:
        findings.extend(_audit_table(table, filename))
    return findings


def _collect_files(target: str) -> List[str]:
    if os.path.isdir(target):
        exts = (".md", ".csv", ".json")
        return [os.path.join(target, n) for n in sorted(os.listdir(target)) if n.lower().endswith(exts)]
    return [target]


def audit_path(target: str) -> Tuple[List[Dict[str, Any]], int]:
    findings: List[Dict[str, Any]] = []
    files = _collect_files(target)
    if not files:
        return [_finding(target, 1, "no-auditable-files", "no Markdown/CSV/JSON artifacts found")], 0
    audited = 0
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
        findings.extend(_audit_text(text, path))
    return findings, audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    lines = ["PDF TABLE EXTRACTION AUDIT - audit_pdf_table_extraction.py",
             f"Target: {target}", f"Dry run: {dry_run}", "",
             f"RESULT: {'FAIL' if blockers else 'PASS'}" + (f" - {len(blockers)} blocker(s)" if blockers else " - no blockers found"), ""]
    if blockers:
        lines.append("Blockers:")
        for i, f in enumerate(blockers, 1):
            lines.append(f"  {i}. [{f['check']}] {f['file']}:{f['line']} — {f['detail']}")
    warns = [f for f in findings if not f["blocker"]]
    if warns:
        lines.append("Warnings:")
        for i, f in enumerate(warns, 1):
            lines.append(f"  {i}. [{f['check']}] {f['file']}:{f['line']} — {f['detail']}")
    return "\n".join(lines) + "\n"


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    payload = {
        "tool": "audit_pdf_table_extraction.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(findings) - len(blockers),
        "files_audited": audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_pdf_table_extraction.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    findings, audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
