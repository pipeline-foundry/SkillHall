#!/usr/bin/env python3
"""audit_component_api.py

Deterministic, standard-library-only verifier for public component library
contracts. Implements the blocker checks of
references/component-api-rubric.md.

Audits a component API spec (Markdown or JSON) for:
  * missing public props or API surface statement
  * missing variant enumeration
  * missing state semantics (disabled, loading, error, empty)
  * missing accessibility contract (keyboard, ARIA, focus)
  * missing visual or design-token contract
  * missing compatibility and deprecation policy
  * missing migration path for consumers
  * missing story, snapshot, or visual-regression coverage
  * boolean-flag variant explosion instead of a closed variant enum
  * a variant matrix too large to test
  * accessibility explicitly dismissed
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_component_api.py <spec.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: prop renames that break consumers silently, variant
combinatorics that outrun visual regression coverage, and components that ship
without a keyboard contract.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED: List[Tuple[str, str, str]] = [
    (r"""(?i)(props?\s*(contract|surface|api)|public\s+(api|props)|exported\s+props)""", "missing-props-contract", "no public props or API surface statement"),
    (r"""(?i)(variants?\s*(\[|:|=|\(|enumeration)|enum(erated)?\s+variants?|allowed\s+variants?)""", "missing-variant-enum", "no closed variant enumeration"),
    (r"""(?i)(disabled|loading|error|empty|selected)\s+(state|semantics)|state\s+matrix""", "missing-state-semantics", "no state semantics (disabled, loading, error, empty)"),
    (r"""(?i)(aria-|role=|keyboard|focus\s+(order|ring|trap)|screen\s+reader|wcag)""", "missing-accessibility", "no accessibility contract (ARIA, keyboard, focus)"),
    (r"""(?i)(design[- ]token|visual\s+contract|contrast|spacing\s+scale|theming)""", "missing-visual-contract", "no visual contract or design-token binding"),
    (r"""(?i)(semver|backward[- ]compat|breaking\s+change|compatibility\s+policy)""", "missing-compat-policy", "no compatibility or breaking-change policy"),
    (r"""(?i)deprecat""", "missing-deprecation-policy", "no deprecation policy"),
    (r"""(?i)(migration|codemod|upgrade\s+guide|consumer\s+steps)""", "missing-migration-path", "no migration path for consumers"),
    (r"""(?i)(storybook|story\b|visual\s+regression|snapshot|screenshot\s+test)""", "missing-visual-coverage", "no story, snapshot, or visual-regression coverage"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(accessibility\s+is\s+out\s+of\s+scope|aria\s+(labels?\s+)?(is\s+)?optional)""", "a11y-dismissed", "accessibility dismissed as optional"),
    (r"""(?i)(rename\s+(the\s+)?props?\s+(with\s+)?no\s+deprecation|remove\s+the\s+prop\s+immediately)""", "breaking-without-deprecation", "breaking prop change with no deprecation window"),
    (r"""(?i)(props\s*:\s*any\b|untyped\s+props)""", "untyped-props", "untyped props degrade the public contract"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


BOOLEAN_VARIANT_RE = re.compile(r"(?i)(is[A-Z][A-Za-z]*|has[A-Z][A-Za-z]*)\s*[:?]\s*boolean|variant\s*[:?]\s*boolean")
VARIANT_LIST_RE = re.compile(r"(?i)allowed\s+variants?\s*[:=]\s*([a-z0-9_,\- ]{3,120})")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    booleans = BOOLEAN_VARIANT_RE.findall(text)
    if len(booleans) >= 2:
        findings.append(
            _finding(
                "boolean-variant-explosion",
                "appearance is controlled by " + str(len(booleans)) + " independent boolean flags, producing an untestable cross product",
                filename,
            )
        )

    variant_list = VARIANT_LIST_RE.search(text)
    if variant_list:
        values = [item.strip() for item in variant_list.group(1).split(",") if item.strip()]
        if len(values) > 12:
            findings.append(
                _finding(
                    "variant-matrix-too-large",
                    "variant list declares " + str(len(values)) + " values; visual regression coverage cannot keep up",
                    filename,
                )
            )

    if re.search(r"(?i)(button|dialog|menu|tabs|combobox|listbox)", text) and not re.search(r"(?i)(enter|escape|tab\s+key|arrow\s+key|space\s+key)", text):
        findings.append(
            _finding(
                "interactive-keyboard-keys-unnamed",
                "interactive component names no concrete key handling (Enter, Escape, Tab, arrows)",
                filename,
            )
        )

    return findings



def _finding(check: str, detail: str, path: str = "$") -> Dict[str, Any]:
    return {"check": check, "path": path, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    for lineno, line in enumerate(text.splitlines(), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                {
                    "check": "placeholder",
                    "path": filename + ":" + str(lineno),
                    "detail": "unresolved placeholder '" + hit.group(0) + "'",
                    "blocker": True,
                }
            )

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(check, detail, filename))

    for pattern, check, detail in FORBIDDEN_RES:
        match = pattern.search(text)
        if match:
            findings.append(_finding(check, detail + " (matched: '" + match.group(0)[:60] + "')", filename))

    findings.extend(domain_checks(text, filename))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file: " + path
    bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8-sig" if bom else "utf-8")
    except UnicodeDecodeError as exc:
        return None, "invalid UTF-8: " + str(exc)
    return text, ("bom" if bom else None)


def audit_target(path: str) -> Tuple[List[Dict[str, Any]], int]:
    findings: List[Dict[str, Any]] = []
    files_audited = 0

    if not os.path.exists(path):
        findings.append(_finding("target-missing", "target does not exist: " + path, path))
        return findings, 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith((".md", ".json", ".yaml", ".yml")))
        if not names:
            findings.append(_finding("no-auditable-files", "directory contains no auditable spec files", path))
            return findings, 0
        targets = [os.path.join(path, name) for name in names]
    else:
        targets = [path]

    for full in targets:
        text, status = read_text(full)
        if text is None:
            findings.append(_finding("unreadable-file", str(status), full))
            continue
        files_audited += 1
        if status == "bom":
            findings.append(_finding("utf8-bom", "file starts with a UTF-8 byte-order mark", full))
        findings.extend(audit_text(text, full))

    return findings, files_audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = ["COMPONENT LIBRARY API AUDIT - audit_component_api.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + item["check"] + "] " + item["path"] + " - " + item["detail"])
    else:
        lines.append("RESULT: PASS - no blockers found")
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_component_api.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_component_api.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_target(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
