#!/usr/bin/env python3
"""audit_roi_claim.py

Deterministic, stdlib-only verifier for ROI / savings claim packets in
Markdown or JSON. Enforces the BLOCKER rules of
references/roi-claim-rubric.md.

Checks: UTF-8 BOM, unresolved placeholders, missing denominator, missing
time window, incomplete TCO cost basis, missing attribution evidence,
missing sensitivity range, missing formula, unbacked ROI percentage,
ROI recomputation mismatch, and net-ROI versus multiple confusion.

CLI: python audit_roi_claim.py <target> [--format {text,json}] [--dry-run]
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
PCT_RE = re.compile(r"(?i)\broi\b[^\n]*?(\d+(?:\.\d+)?)\s*%")
COST_CATEGORIES = ("license", "implementation", "migration", "training", "admin", "support")


def _finding(filename: str, line: int, check: str, detail: str, severity: str = "BLOCKER") -> Dict[str, Any]:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "severity": severity, "blocker": severity == "BLOCKER"}


def _num(value: Any) -> Optional[float]:
    try:
        return float(str(value).strip().replace(",", "").replace("$", ""))
    except (ValueError, TypeError):
        return None


def _parse(text: str, filename: str) -> Dict[str, str]:
    if filename.lower().endswith(".json"):
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("ROI claim packet JSON must be an object")
        return {str(k).strip().lower().replace(" ", "_"): str(v) for k, v in data.items()}
    fields: Dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("|"):
            continue
        m = KV_RE.match(line)
        if m:
            fields[m.group(1).strip().lower().replace(" ", "_")] = m.group(2).strip().strip('"').strip("'")
    return fields


def _audit_fields(fields: Dict[str, str], filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    line = 1
    claim = fields.get("claim", "")
    denominator = fields.get("denominator") or fields.get("baseline_volume") or fields.get("baseline_cost")
    time_window = fields.get("time_window") or fields.get("horizon")
    total_cost = _num(fields.get("total_cost"))
    benefit = _num(fields.get("benefit_amount") or fields.get("total_benefit"))
    categories = fields.get("cost_categories", "").lower()
    category_hits = sum(1 for token in COST_CATEGORIES if token in categories)
    attribution = fields.get("attribution_evidence", "").lower()
    formula = fields.get("formula", "").lower()

    if not denominator:
        findings.append(_finding(filename, line, "missing-denominator",
                                 "no baseline volume, population, or baseline cost stated"))
    if not time_window:
        findings.append(_finding(filename, line, "missing-time-window",
                                 "no time window or horizon stated for benefit and cost"))
    if total_cost is None or category_hits < 3:
        findings.append(_finding(filename, line, "missing-cost-basis",
                                 "total_cost numeric value and at least 3 TCO categories (license, implementation, migration, training, admin, support) required"))
    if not (any(tok in attribution for tok in ("cohort", "controlled", "measured", "sample", "n="))):
        findings.append(_finding(filename, line, "missing-attribution-evidence",
                                 "attribution_evidence must cite a cohort, controlled measurement, or sample size"))
    scenarios = [_num(fields.get(k)) for k in ("downside_roi_pct", "base_roi_pct", "upside_roi_pct")]
    if any(v is None for v in scenarios) or (scenarios[0] is not None and scenarios[2] is not None and scenarios[0] > scenarios[2]):
        findings.append(_finding(filename, line, "missing-sensitivity-range",
                                 "downside_roi_pct, base_roi_pct, and upside_roi_pct required with downside <= upside"))
    if not formula:
        findings.append(_finding(filename, line, "missing-formula", "explicit ROI formula required"))

    claimed = _num(fields.get("claimed_roi_pct"))
    if claimed is None:
        m = PCT_RE.search(claim)
        claimed = _num(m.group(1)) if m else None
    if claimed is None:
        findings.append(_finding(filename, line, "unbacked-roi-percentage",
                                 "claim contains no explicit ROI percentage backed by model inputs"))
    elif benefit is None or total_cost is None or total_cost == 0:
        findings.append(_finding(filename, line, "unbacked-roi-percentage",
                                 "claimed ROI percentage lacks benefit_amount and total_cost to recompute it"))
    else:
        recomputed = ((benefit - total_cost) / total_cost) * 100.0
        if abs(recomputed - claimed) > 1.0:
            findings.append(_finding(filename, line, "roi-recomputation-mismatch",
                                     f"claimed ROI {claimed}% != recomputed net ROI {round(recomputed, 2)}%"))

    if "benefit/cost" in formula or "return multiple" in formula or "multiple" in formula:
        if fields.get("roi_basis", "").lower() != "multiple" and re.search(r"(?i)\broi\b", claim):
            findings.append(_finding(filename, line, "net-vs-multiple-confusion",
                                     "formula computes a benefit/cost multiple but claim labels it ROI"))
    return findings


def audit_path(target: str) -> Tuple[List[Dict[str, Any]], int]:
    files = ([os.path.join(target, n) for n in sorted(os.listdir(target))
              if n.lower().endswith((".md", ".json"))]
             if os.path.isdir(target) else [target])
    findings: List[Dict[str, Any]] = []
    audited = 0
    if not files:
        return [_finding(target, 1, "no-auditable-files", "no Markdown/JSON claim packet found")], 0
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
            fields = _parse(text, path)
        except (ValueError, json.JSONDecodeError) as exc:
            findings.append(_finding(path, 1, "unparseable-spec", f"could not parse claim packet: {exc}"))
            continue
        if not fields:
            findings.append(_finding(path, 1, "no-auditable-spec", "no claim fields found"))
        findings.extend(_audit_fields(fields, path))
    return findings, audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    lines = ["ROI CLAIM AUDIT - audit_roi_claim.py",
             f"Target: {target}", f"Dry run: {dry_run}", "",
             f"RESULT: {'FAIL' if blockers else 'PASS'}" + (f" - {len(blockers)} blocker(s)" if blockers else " - no blockers found"), ""]
    if blockers:
        lines.append("Blockers:")
        for i, f in enumerate(blockers, 1):
            lines.append(f"  {i}. [{f['check']}] {f['file']}:{f['line']} - {f['detail']}")
    return "\n".join(lines) + "\n"


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    return json.dumps({
        "tool": "audit_roi_claim.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(findings) - len(blockers),
        "files_audited": audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_roi_claim.py")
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
