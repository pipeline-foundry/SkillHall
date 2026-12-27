#!/usr/bin/env python3
"""audit_perceptual_encoding.py

Deterministic, stdlib-only verifier for chart encoding specifications in
Markdown or JSON. Enforces the BLOCKER rules of
references/perceptual-encoding-rubric.md.

Checks: UTF-8 BOM, unresolved placeholders, missing axis domain/labels/units,
truncated bar baseline, radius-as-area exaggeration, rainbow or red-green
palettes, unnormalized dual axes, diverging scales without midpoint, and
aspect exaggeration warnings.

CLI: python audit_perceptual_encoding.py <target> [--format {text,json}] [--dry-run]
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
RAINBOW_TOKENS = {"jet", "rainbow", "turbo", "hsv", "spectral", "rainbow-categorical"}
TRUE_TOKENS = {"true", "yes", "1", "on"}


def _finding(filename: str, line: int, check: str, detail: str, severity: str = "BLOCKER") -> Dict[str, Any]:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "severity": severity, "blocker": severity == "BLOCKER"}


def _is_true(value: Any) -> bool:
    return str(value).strip().lower() in TRUE_TOKENS


def _num(value: Any) -> Optional[float]:
    try:
        return float(str(value).strip().replace(",", ""))
    except (ValueError, TypeError):
        return None


def _parse_spec(text: str, filename: str) -> Tuple[Dict[str, str], int]:
    """Return (normalized key -> value, first content line for findings)."""
    if filename.lower().endswith(".json"):
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("chart spec JSON must be an object")
        return {str(k).strip().lower().replace(" ", "_"): str(v) for k, v in data.items()}, 1

    spec: Dict[str, str] = {}
    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("|"):
            continue
        m = KV_RE.match(line)
        if m:
            key = m.group(1).strip().lower().replace(" ", "_")
            spec[key] = m.group(2).strip().strip('"').strip("'")
    return spec, 1


def _audit_spec(spec: Dict[str, str], filename: str, line: int) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    chart_type = spec.get("chart_type", spec.get("type", "")).lower()
    y_min = _num(spec.get("y_axis_min"))
    y_max = _num(spec.get("y_axis_max"))
    data_min = _num(spec.get("data_min"))
    data_max = _num(spec.get("data_max"))
    encoding = spec.get("encoding", "").lower()
    disclosed_break = _is_true(spec.get("axis_break", "")) or "disclosed" in spec.get("axis_break", "").lower()

    if y_min is None or y_max is None or y_max <= y_min:
        findings.append(_finding(filename, line, "missing-axis-domain",
                                 "y_axis_min and y_axis_max must be declared with y_axis_max > y_axis_min"))
    else:
        is_bar = "bar" in chart_type or "column" in chart_type or "histogram" in chart_type
        is_dot_position = encoding == "position" and disclosed_break
        if is_bar and abs(y_min) > 1e-9 and not is_dot_position:
            findings.append(_finding(filename, line, "truncated-zero-baseline",
                                     f"bar/length chart baseline is {y_min}, not 0 (visual ratio distorted)"))
        if data_min is not None and data_max is not None and data_max > data_min and "line" in chart_type:
            data_span = data_max - data_min
            axis_span = y_max - y_min
            if data_span / axis_span > 0.85 and not disclosed_break:
                findings.append(_finding(filename, line, "aspect-exaggeration",
                                         f"data span {round(data_span, 4)} fills {round(100 * data_span / axis_span, 1)}% of axis span {round(axis_span, 4)}",
                                         "WARN"))

    for key in ("x_label", "y_label"):
        if not spec.get(key):
            findings.append(_finding(filename, line, "missing-axis-label", f"missing required axis label {key}"))
    if not (spec.get("units") or spec.get("y_units")):
        findings.append(_finding(filename, line, "missing-units", "no units declared for quantitative axis"))
    if not spec.get("title"):
        findings.append(_finding(filename, line, "missing-title", "chart title is missing"))

    palette = spec.get("palette", spec.get("colormap", "")).lower()
    palette_tokens = set(re.split(r"[^a-z0-9]+", palette))
    if palette_tokens & RAINBOW_TOKENS or "rainbow" in palette:
        findings.append(_finding(filename, line, "rainbow-palette",
                                 f"non-monotonic rainbow palette {palette!r} breaks magnitude ordering"))
    if "red" in palette_tokens and "green" in palette_tokens:
        findings.append(_finding(filename, line, "colorblind-unsafe-palette",
                                 f"red-green categorical palette {palette!r} is not colorblind safe"))
    if _is_true(spec.get("categorical_lightness_ordered", "")):
        findings.append(_finding(filename, line, "colorblind-unsafe-palette",
                                 "categorical series use lightness ordering that implies fake rank"))

    scale_role = spec.get("scale_role", "").lower()
    if scale_role == "diverging" and not spec.get("midpoint"):
        findings.append(_finding(filename, line, "missing-diverging-midpoint",
                                 "diverging scale requires an explicit neutral midpoint (0 or break-even)"))

    if _is_true(spec.get("dual_axis", "")) or _is_true(spec.get("secondary_y_axis", "")):
        normalized = _is_true(spec.get("normalization", "").endswith("indexed")) or "indexed" in spec.get("normalization", "").lower()
        panels = _is_true(spec.get("side_by_side_panels", ""))
        if not (normalized or panels):
            findings.append(_finding(filename, line, "dual-axis-distortion",
                                     "dual y-axes require indexed normalization or side-by-side panels"))

    scaling = (spec.get("size_scaling", "") + " " + spec.get("bubble_scaling", "")).lower()
    area_ok = _is_true(spec.get("area_proportional_to_value", "")) or _is_true(spec.get("radius_proportional_to_sqrt_value", ""))
    if ("radius" in scaling or "bubble" in chart_type) and not area_ok:
        findings.append(_finding(filename, line, "area-overexaggeration",
                                 "symbol size must scale area linearly with value (radius proportional to sqrt(value))"))

    if not spec.get("takeaway"):
        findings.append(_finding(filename, line, "missing-honest-takeaway",
                                 "no data-supported takeaway sentence declared", "WARN"))
    return findings


def _audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(_finding(filename, lineno, "unresolved-placeholder",
                                     f"unresolved placeholder {hit.group(0)!r}"))
    try:
        spec, line = _parse_spec(text, filename)
    except (ValueError, json.JSONDecodeError) as exc:
        return findings + [_finding(filename, 1, "unparseable-spec", f"could not parse chart spec: {exc}")]
    if not spec:
        findings.append(_finding(filename, 1, "no-auditable-spec", "no key: value chart spec found"))
    findings.extend(_audit_spec(spec, filename, line))
    return findings


def audit_path(target: str) -> Tuple[List[Dict[str, Any]], int]:
    files = ([os.path.join(target, n) for n in sorted(os.listdir(target))
              if n.lower().endswith((".md", ".json"))]
             if os.path.isdir(target) else [target])
    findings: List[Dict[str, Any]] = []
    audited = 0
    if not files:
        return [_finding(target, 1, "no-auditable-files", "no Markdown/JSON chart spec found")], 0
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
    lines = ["PERCEPTUAL ENCODING AUDIT - audit_perceptual_encoding.py",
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
        "tool": "audit_perceptual_encoding.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(findings) - len(blockers),
        "files_audited": audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_perceptual_encoding.py")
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
