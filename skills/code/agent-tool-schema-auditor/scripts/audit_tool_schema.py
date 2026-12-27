#!/usr/bin/env python3
"""audit_tool_schema.py

Deterministic, standard-library-only verifier for machine-callable tool and
function parameter schemas. Implements the blocker checks of
references/tool-schema-rubric.md.

Audits a JSON tool schema for:
  * missing tool name, description, or parameters object
  * a parameter without a declared JSON type
  * a parameter without a description
  * an optional parameter whose omitted-versus-null semantics are unstated
  * a numeric parameter without a unit
  * a date/time parameter without a timezone rule
  * an enum with an empty or non-list vocabulary
  * an array without an items schema
  * a mutating tool without a dry-run or confirmation parameter
  * an unbounded limit, page-size, or timeout parameter
  * unresolved placeholders (TBD/TODO/FIXME/XXX/PLACEHOLDER) and UTF-8 BOMs

CLI: python audit_tool_schema.py <schema.json> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Research grounding: JSON Schema draft 2020-12 (type/enum/items/required),
OpenAI function-calling parameter conventions (description-per-parameter,
strict required lists), and Model Context Protocol tool annotations
(readOnlyHint / destructiveHint).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

NUMERIC_TYPES = {"integer", "number"}
UNIT_RE = re.compile(
    r"(?i)(\bms\b|millisecond|\bsec(ond)?s?\b|\bs\b|minute|\bmin\b|\bhour|\bday|\bkb\b|\bmb\b|\bgb\b"
    r"|byte|\bcount\b|\bnumber of\b|\bratio\b|\bpercent|\bpct\b|\btokens?\b|\bcharacters?\b|\bbasis points\b"
    r"|\bcents?\b|\bdollars?\b|\busd\b|\beuros?\b)"
)
TIME_NAME_RE = re.compile(r"(?i)(^|_)(at|date|datetime|time|timestamp|deadline|expires?|since|until|start|end)($|_)")
TIME_HINT_RE = re.compile(r"(?i)(date|time|timestamp|deadline|expire|schedule)")
TZ_RE = re.compile(r"(?i)(utc|gmt|iso\s*8601|rfc\s*3339|timezone|time zone|tz\b|offset|epoch|unix time)")
OPTIONAL_RE = re.compile(r"(?i)(optional|omitted|if\s+(absent|missing|not\s+provided)|defaults?\s+to|null\s+means)")
NULL_RE = re.compile(r"(?i)(null|nil)")
MUTATING_RE = re.compile(
    r"(?i)(delete|remove|drop|purge|write|update|create|insert|send|execute|run|deploy|apply|patch|kill|terminate|rotate|mutate|upsert|post|charge|refund|archive)"
)
DRY_RUN_RE = re.compile(r"(?i)(dry[-_ ]?run|preview|no[-_ ]?op|confirm)")
BOUNDED_NAMES = {"limit", "page_size", "pagesize", "per_page", "timeout", "max_results", "count", "retries", "batch_size"}


def _finding(check: str, detail: str, path: str = "$") -> Dict[str, Any]:
    return {"check": check, "path": path, "detail": detail, "blocker": True}


def _types(node: Dict[str, Any]) -> List[str]:
    raw = node.get("type")
    if isinstance(raw, str):
        return [raw]
    if isinstance(raw, list):
        return [item for item in raw if isinstance(item, str)]
    return []


def _text_of(node: Dict[str, Any]) -> str:
    parts = [str(node.get("description", "")), str(node.get("title", ""))]
    return " ".join(parts)


def _check_param(name: str, node: Any, findings: List[Dict[str, Any]], required_names: List[str]) -> None:
    path = "$.parameters.properties." + name
    if not isinstance(node, dict):
        findings.append(_finding("param-not-object", "parameter schema is not a JSON object", path))
        return

    types = _types(node)
    if not types:
        findings.append(_finding("param-missing-type", "parameter declares no JSON type", path))

    description = str(node.get("description", "")).strip()
    if not description:
        findings.append(_finding("param-missing-description", "parameter has no description for an automated caller", path))

    required = name in required_names
    if not required:
        has_default = "default" in node
        if not has_default and not OPTIONAL_RE.search(description):
            findings.append(
                _finding(
                    "optionality-ambiguous",
                    "optional parameter neither declares a default nor states the omitted-value behaviour",
                    path,
                )
            )

    if "null" in types and not NULL_RE.search(description):
        findings.append(_finding("null-semantics-unstated", "null is accepted but never explained", path))

    if any(item in NUMERIC_TYPES for item in types):
        haystack = name + " " + description
        if not UNIT_RE.search(haystack):
            findings.append(_finding("numeric-unit-missing", "numeric parameter declares no unit", path))
        base = name.lower()
        if base in BOUNDED_NAMES and "maximum" not in node and "enum" not in node:
            findings.append(_finding("unbounded-limit", "bound-bearing parameter has no maximum", path))

    if any(item == "string" for item in types):
        if (TIME_NAME_RE.search(name) or TIME_HINT_RE.search(description)) and not TZ_RE.search(description):
            findings.append(_finding("datetime-timezone-missing", "date/time parameter does not state a timezone or format", path))

    if "enum" in node:
        enum = node.get("enum")
        if not isinstance(enum, list) or not enum:
            findings.append(_finding("empty-enum", "enum must be a non-empty list of allowed values", path))
        elif description and "enum" in description.lower() and len(description) < 5:
            findings.append(_finding("empty-enum", "enum description is not informative", path))

    if "array" in types:
        items = node.get("items")
        if not isinstance(items, dict) or not _types(items):
            findings.append(_finding("array-missing-items", "array parameter has no typed items schema", path))

    if "object" in types:
        props = node.get("properties")
        if not isinstance(props, dict) or not props:
            findings.append(_finding("object-missing-properties", "object parameter has no declared properties", path))


def audit_schema(data: Any, findings: List[Dict[str, Any]]) -> None:
    if not isinstance(data, dict):
        findings.append(_finding("schema-not-object", "tool schema root must be a JSON object"))
        return

    name = str(data.get("name", "")).strip()
    if not name:
        findings.append(_finding("schema-missing-name", "tool schema has no name"))
    elif not re.match(r"^[A-Za-z_][A-Za-z0-9_.-]*$", name):
        findings.append(_finding("schema-invalid-name", "tool name must be a stable identifier", "$.name"))

    description = str(data.get("description", "")).strip()
    if not description:
        findings.append(_finding("schema-missing-description", "tool has no description for an automated caller", "$.description"))
    elif len(description) < 20:
        findings.append(_finding("schema-description-thin", "tool description is too short to disambiguate usage", "$.description"))

    params = data.get("parameters")
    if not isinstance(params, dict):
        findings.append(_finding("schema-missing-parameters", "tool has no parameters object", "$.parameters"))
        return
    if params.get("type") != "object":
        findings.append(_finding("parameters-not-object", "parameters.type must be 'object'", "$.parameters.type"))

    props = params.get("properties")
    if not isinstance(props, dict) or not props:
        findings.append(_finding("schema-missing-properties", "parameters declare no properties", "$.parameters.properties"))
        return

    required = params.get("required", [])
    if not isinstance(required, list):
        findings.append(_finding("required-not-list", "parameters.required must be a list", "$.parameters.required"))
        required = []
    required_names = [str(item) for item in required]

    for item in required_names:
        if item not in props:
            findings.append(_finding("required-unknown-property", "required lists a property that is not defined", "$.parameters.required"))
    if len(set(required_names)) != len(required_names):
        findings.append(_finding("required-duplicate", "parameters.required contains duplicates", "$.parameters.required"))

    for prop_name in sorted(props):
        _check_param(prop_name, props[prop_name], findings, required_names)

    annotations = data.get("annotations") if isinstance(data.get("annotations"), dict) else {}
    destructive = bool(annotations.get("destructiveHint")) or bool(data.get("mutating"))
    haystack = name + " " + description
    mutating = destructive or bool(MUTATING_RE.search(haystack))
    if mutating:
        prop_names = {key.lower() for key in props}
        has_guard = bool(prop_names & {"dry_run", "dryrun", "preview", "confirm", "confirmation"})
        if not has_guard and not DRY_RUN_RE.search(json.dumps(props, sort_keys=True)):
            findings.append(
                _finding(
                    "mutating-without-dry-run",
                    "mutating tool exposes no dry-run, preview, or confirmation parameter",
                    "$.parameters.properties",
                )
            )


def read_target(path: str) -> Tuple[Optional[str], Optional[str]]:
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
    text, status = read_target(path)
    if text is None:
        findings.append(_finding("unreadable-target", str(status), path))
        return findings, 0

    if status == "bom":
        findings.append(_finding("utf8-bom", "file starts with a UTF-8 byte-order mark", path))

    for lineno, line in enumerate(text.splitlines(), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                {
                    "check": "placeholder",
                    "path": path + ":" + str(lineno),
                    "detail": "unresolved placeholder '" + hit.group(0) + "'",
                    "blocker": True,
                }
            )

    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        findings.append(_finding("unparseable-json", "schema is not valid JSON: " + str(exc), path))
        return findings, 1

    audit_schema(data, findings)
    return findings, 1


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = ["TOOL SCHEMA AUDIT - audit_tool_schema.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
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
        "tool": "audit_tool_schema.py",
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
    parser = argparse.ArgumentParser(prog="audit_tool_schema.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if not os.path.exists(args.target):
        print("ERROR: target does not exist: " + args.target, file=sys.stderr)
        return 2

    findings, files_audited = audit_target(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
