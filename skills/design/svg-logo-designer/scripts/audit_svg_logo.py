#!/usr/bin/env python3
"""audit_svg_logo.py

Deterministic, standard-library-only verifier for SVG logo deliverable
specifications. Implements the BLOCKER checks of
references/svg-logo-rubric.md.

Checks a deliverable spec (Markdown file or directory of Markdown files) for:
  * UTF-8 BOM / hidden U+FEFF
  * unresolved TBD / TODO / FIXME / XXX / PLACEHOLDER tokens
  * missing mark-and-grid specification section
  * missing or invalid integer square viewBox
  * malformed inline SVG XML
  * external asset dependencies (<image>, <script>, @import, remote href/URL)
  * hairline stroke or collapsed internal gap at 16px
  * excessive node budget (> 40 primitives or declared nodes)
  * missing theme polarity or hardcoded single-theme fill
  * missing 16px-to-64px optical legibility evidence
  * missing self-contained artifact (or explicit withheld status)
  * advisory warnings for omitted safe padding and cap/join

CLI: python audit_svg_logo.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error. Read-only: never mutates the target. --dry-run is
honoured as a no-op because the audit never writes. Python 3.10+, stdlib only,
no network.
"""

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

BOM = b"\xef\xbb\xbf"
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
VIEWBOX_RE = re.compile(
    r"(?i)\bviewBox\s*[=:]\s*[\"']?\s*"
    r"(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)"
)
QUAD_VIEWBOX_RE = re.compile(
    r"(?i)[`\"']?(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+"
    r"(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)[`\"']?\s+viewBox\b"
)
SVG_BLOCK_RE = re.compile(r"(?is)<svg\b.*?</svg>")
XMLNS_RE = re.compile(r'(?i)\s+xmlns(?::[a-zA-Z0-9_-]+)?\s*=\s*["\'][^"\']*["\']')
EXTERNAL_RE = re.compile(
    r"(?i)(<image\b|<script\b|@import\b|url\(\s*['\"]?https?:|"
    r"(?:xlink:)?href\s*=\s*['\"]\s*https?:|https?://)"
)
STROKE_ATTR_RE = re.compile(r'(?i)\bstroke-width\s*=\s*["\']?(\d+(?:\.\d+)?)\b')
STROKE_SPEC_RE = re.compile(
    r"(?i)(?:stroke[- ](?:weight|width)\s*[=:]?\s*(\d+(?:\.\d+)?)\b|"
    r"(\d+(?:\.\d+)?)\s*px\s*(?:hairline\s+)?strokes?\b)"
)
GAP_PX_RE = re.compile(
    r"(?i)(?:internal\s+|inner\s+)?gaps?\s*(?:width)?\s*[=:]?\s*(\d+(?:\.\d+)?)\s*px|"
    r"(\d+(?:\.\d+)?)\s*px\s*(?:internal\s+|inner\s+)?gaps?\b"
)
GAP_UNIT_RE = re.compile(
    r"(?i)(?:internal\s+|inner\s+)?gaps?\s*(?:width)?\s*[=:]?\s*(\d+(?:\.\d+)?)\s*units?\b"
)
DECLARED_NODES_RE = re.compile(r"(?i)\b(\d+)\s*[- ]?\s*(?:node|primitive)s?\b")
HEX_FILL_RE = re.compile(r"(?i)\b(?:fill|stroke)\s*[=:]\s*[\"']?#(?:[0-9a-f]{3,8})\b|#[0-9a-f]{6}\b")
POLARITY_RE = re.compile(r"(?i)\bcurrentColor\b|\bprefers-color-scheme\b")
PAIRED_THEME_RE = re.compile(
    r"(?i)\blight\b[^\n]*\bdark\b|\bdark\b[^\n]*\blight\b"
)
THEME_TOKEN_RE = re.compile(r"(?i)\b(?:fill|token|color|polarity|surface|theme)s?\b")
PRIMITIVES = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}


def finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": blocker}


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _first_float(pattern: re.Pattern, text: str) -> Optional[float]:
    for match in pattern.finditer(text):
        for group in match.groups():
            if group is not None:
                try:
                    return float(group)
                except ValueError:
                    continue
    return None


def _viewbox_size(text: str) -> Tuple[Optional[float], List[Dict], int]:
    """Return (viewBox width, findings, line of first viewBox token)."""
    match = VIEWBOX_RE.search(text) or QUAD_VIEWBOX_RE.search(text)
    token = re.search(r"(?i)\bviewBox\b", text)
    line = _line_of(text, token.start()) if token else 1
    if match is None:
        return None, [finding("", line, "missing-viewbox",
                             "no explicit integer square viewBox declaration")], line
    parts = [float(value) for value in match.groups()]
    x, y, width, height = parts
    raw = match.groups()
    if any("." in value or "e" in value.lower() for value in raw) or width <= 0 or height <= 0 or width != height:
        return None, [finding("", _line_of(text, match.start()), "invalid-viewbox",
                             "viewBox must use positive equal integer dimensions (got '%s')" % match.group(0))], line
    return width, [], line


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(finding(filename, lineno, "placeholder",
                                    "unresolved placeholder '%s'" % placeholder.group(0)))

    if not re.search(r"(?i)mark\s+and\s+grid\s+specification", text):
        findings.append(finding(filename, 1, "missing-mark-spec",
                                "no 'Mark and grid specification' section"))

    vb_width, vb_findings, _ = _viewbox_size(text)
    for item in vb_findings:
        item["file"] = filename
        findings.append(item)

    svg_blocks = SVG_BLOCK_RE.findall(text)
    if not svg_blocks and not re.search(r"(?i)\b(withheld|blocked)\b", text):
        findings.append(finding(filename, 1, "missing-artifact",
                                "no inline <svg>...</svg> artifact and no withheld status"))

    primitive_count = 0
    root_stroke = None
    for block in svg_blocks:
        line = _line_of(text, text.find(block))
        try:
            root = ET.fromstring(block)
        except ET.ParseError as exc:
            findings.append(finding(filename, line, "malformed-svg-xml",
                                    "inline SVG markup is not well-formed XML: %s" % exc))
            continue
        if root.tag.rsplit("}", 1)[-1] != "svg":
            findings.append(finding(filename, line, "malformed-svg-xml",
                                    "inline SVG root element is not <svg>"))
        if root_stroke is None and root.attrib.get("stroke-width"):
            try:
                root_stroke = float(root.attrib["stroke-width"])
            except ValueError:
                findings.append(finding(filename, line, "invalid-stroke-width",
                                        "stroke-width is not numeric: %s" % root.attrib["stroke-width"]))
        for node in root.iter():
            if node is root:
                continue
            if node.tag.rsplit("}", 1)[-1] in PRIMITIVES:
                primitive_count += 1

    cleaned = XMLNS_RE.sub(" ", text)
    external = EXTERNAL_RE.search(cleaned)
    if external:
        findings.append(finding(filename, _line_of(text, external.start()),
                                "external-asset-dependency",
                                "external asset or executable payload '%s'" % external.group(0)))

    stroke = root_stroke if root_stroke is not None else _first_float(STROKE_ATTR_RE, text)
    if stroke is None:
        stroke_match = STROKE_SPEC_RE.search(text)
        if stroke_match:
            for group in stroke_match.groups():
                if group is not None:
                    stroke = float(group)
                    break
    if vb_width is not None and stroke is not None:
        effective_stroke = stroke * 16.0 / vb_width
        if effective_stroke < 0.75:
            findings.append(finding(filename, 1, "hairline-stroke",
                                    "stroke renders at %.2fpx at 16px (minimum 0.75px)" % effective_stroke))
    elif vb_width is not None and stroke is None and svg_blocks:
        findings.append(finding(filename, 1, "missing-stroke-weight",
                                "no numeric stroke weight declared for the mark"))

    gap = _first_float(GAP_PX_RE, text)
    if gap is None:
        gap = _first_float(GAP_UNIT_RE, text)
    if vb_width is not None and gap is not None:
        effective_gap = gap * 16.0 / vb_width
        if effective_gap < 0.5:
            findings.append(finding(filename, 1, "gap-collapse",
                                    "internal gap renders at %.2fpx at 16px (minimum 0.5px)" % effective_gap))

    declared_nodes = DECLARED_NODES_RE.search(text)
    declared_count = int(declared_nodes.group(1)) if declared_nodes else 0
    if max(primitive_count, declared_count) > 40:
        findings.append(finding(filename, 1, "node-budget-exceeded",
                                "mark declares or contains %d nodes (limit 40 without a simplified variant)"
                                % max(primitive_count, declared_count)))

    has_polarity = bool(POLARITY_RE.search(text) or
                        (PAIRED_THEME_RE.search(text) and THEME_TOKEN_RE.search(text)))
    if not has_polarity:
        findings.append(finding(filename, 1, "missing-theme-polarity",
                                "no currentColor inheritance or paired light/dark polarity rule"))

    hex_match = HEX_FILL_RE.search(text)
    if hex_match and not has_polarity:
        findings.append(finding(filename, _line_of(text, hex_match.start()),
                                "hardcoded-single-theme-fill",
                                "hardcoded fill '%s' has no theme polarity rule" % hex_match.group(0)))

    has_legibility_section = bool(re.search(r"(?i)optical\s+legibility|legibility\s+(?:check|table|evidence)", text))
    if not (has_legibility_section and "16px" in text and "64px" in text):
        findings.append(finding(filename, 1, "missing-legibility-proof",
                                "no optical legibility evidence covering both 16px and 64px"))

    if not re.search(r"(?i)safe\s+padding|padding", text):
        findings.append(finding(filename, 1, "missing-safe-padding",
                                "no safe padding declared between geometry and viewBox edge", False))
    if not re.search(r"(?i)linecap|linejoin|cap\s*/\s*join", text):
        findings.append(finding(filename, 1, "missing-stroke-cap-join",
                                "no stroke linecap or linejoin declared", False))

    return findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0

    def audit_file(full: str) -> None:
        nonlocal files_audited
        try:
            with open(full, "rb") as handle:
                raw = handle.read()
        except OSError:
            findings.append(finding(full, 1, "unreadable-file", "could not read file: %s" % full))
            return
        if raw.startswith(BOM):
            findings.append(finding(full, 1, "utf8-bom",
                                    "file contains UTF-8 BOM; must be UTF-8 without BOM"))
            raw = raw[3:]
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            findings.append(finding(full, 1, "invalid-utf8", "invalid UTF-8 encoding: %s" % exc))
            return
        if "\ufeff" in text:
            findings.append(finding(full, 1, "utf8-bom",
                                    "hidden U+FEFF character found inside file body"))
        files_audited += 1
        findings.extend(audit_text(text, full))

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(finding(path, 1, "no-auditable-files",
                                    "directory contains no Markdown spec files: %s" % path))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if os.path.isfile(full):
                audit_file(full)
    else:
        if not os.path.exists(path):
            findings.append(finding(path, 1, "target-missing",
                                    "target does not exist: %s" % path))
            return findings, 0
        audit_file(path)
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    advisories = [item for item in findings if not item.get("blocker")]
    lines = ["SVG LOGO DELIVERABLE AUDIT - audit_svg_logo.py",
             "Target: %s" % target,
             "Dry run: %s" % dry_run,
             ""]
    if blockers:
        lines.append("RESULT: FAIL - %d blocker(s)" % len(blockers))
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  %d. [%s] %s:%d - %s" % (number, item["check"], item["file"],
                                                    item.get("line", 1), item["detail"]))
    else:
        lines.append("No blockers found. PASS.")
    if advisories:
        lines.append("")
        lines.append("Advisories:")
        for number, item in enumerate(advisories, 1):
            lines.append("  %d. [%s] %s:%d - %s" % (number, item["check"], item["file"],
                                                    item.get("line", 1), item["detail"]))
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    advisories = [item for item in findings if not item.get("blocker")]
    payload = {
        "tool": "audit_svg_logo.py",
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
    parser = argparse.ArgumentParser(prog="audit_svg_logo.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())