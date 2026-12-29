#!/usr/bin/env python3
"""audit_token_names.py

Deterministic, standard-library-only verifier for token naming audit
Markdown specs. Implements the blocker checks of
references/token-naming-rubric.md.

Audits a token audit target (Markdown file or directory of Markdown files)
for:

  * missing token inventory or layer classification
  * missing lowercase kebab-case convention or category prefixes
  * missing migration mapping or PURE_ALIAS / VALUE_CHANGE_REVIEW split
  * missing deprecated alias plan or acyclic alias graph check
  * missing staged consumer rollout plan
  * invalid proposed token definitions (uppercase or underscore names,
    theme leaks, value literals in semantic names, raw color leaves in
    component names, duplicate conflicting definitions, semantic hex
    literals duplicating a primitive, unresolved var() references,
    alias cycles)
  * breaking token deletion instructions and conflicts merged as pure aliases
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM

Token-name validity checks apply to proposed CSS definitions in the spec,
not to legacy names discussed in findings prose or migration tables.

CLI: python audit_token_names.py <target.md> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Set, Tuple

PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
TOKEN_DEF_RE = re.compile(r"^\s*(--[A-Za-z0-9_-]+)\s*:\s*([^;]+);", re.MULTILINE)
VAR_REF_RE = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)")
VALID_NAME_RE = re.compile(r"^--[a-z0-9]+(-[a-z0-9]+)*$")
SEMANTIC_NUMERIC_RE = re.compile(r"^--color-[a-z0-9-]+-\d+$")
THEME_LEAK_NAME_RE = re.compile(r"^--(dark|light)-[a-z0-9-]+$")
HEX_VALUE_RE = re.compile(r"^#[0-9a-fA-F]{3,8}$")
BREAKING_DELETE_RE = re.compile(
    r"(?i)\b(delete|remove)\s+(all\s+)?(old\s+)?(tokens?|aliases?|--[a-z0-9_-]+)\b"
)

COLOR_WORDS = {
    "black", "blue", "gray", "green", "grey", "orange",
    "pink", "purple", "red", "white", "yellow",
}

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)token\s+inventory",
     "missing-token-inventory",
     "no token inventory section listing the audited tokens"),
    (r"(?i)lowercase\s+kebab-case",
     "missing-naming-convention",
     "no lowercase kebab-case naming convention stated"),
    (r"(?i)category\s+prefix",
     "missing-category-prefix",
     "no category prefix rule (color-, space-, radius-, motion-, elevation-, font-) stated"),
    (r"(?i)(migration\s+mapping|old\s+token\s*->)",
     "missing-migration-mapping",
     "no migration mapping table (old token -> canonical token)"),
    (r"(?i)pure[\s_-]*alias",
     "missing-pure-alias-classification",
     "no PURE_ALIAS classification for zero-visual-change renames"),
    (r"(?i)value[\s_-]*change[\s_-]*review",
     "missing-value-change-classification",
     "no VALUE_CHANGE_REVIEW classification separating visual changes from pure renames"),
    (r"(?i)deprecated\s+alias",
     "missing-deprecation-plan",
     "no deprecated alias plan for legacy token names"),
    (r"(?i)(acyclic|cycle\s+check|zero\s+cycles)",
     "missing-acyclic-alias-check",
     "no acyclic alias graph check stated"),
    (r"(?i)(staged\s+rollout|consumer\s+rollout|\brollout\b)",
     "missing-consumer-rollout-plan",
     "no staged rollout or consumer evidence plan"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]


def make_finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "blocker": blocker,
    }


def find_cycle_members(graph: Dict[str, Set[str]]) -> List[str]:
    remaining = set(graph.keys())
    changed = True
    while changed:
        changed = False
        for name in sorted(remaining):
            targets = {target for target in graph.get(name, set()) if target in remaining}
            if not targets:
                remaining.discard(name)
                changed = True
    return sorted(remaining)


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append(make_finding(
                filename, lineno, "unresolved-placeholder",
                f"unresolved placeholder '{placeholder.group(0)}'"))
        if BREAKING_DELETE_RE.search(line) and "never" not in line.lower():
            findings.append(make_finding(
                filename, lineno, "breaking-token-deletion",
                "instruction deletes or removes published tokens without a deprecated alias path"))
        lowered = line.lower()
        has_conflict = "semantic_conflict" in lowered or "semantic conflict" in lowered
        has_pure = "pure_alias" in lowered or "pure alias" in lowered
        if has_conflict and has_pure and "merge" in lowered:
            findings.append(make_finding(
                filename, lineno, "semantic-conflict-merged-as-pure-alias",
                "semantic conflict merged as a pure alias; differing values require VALUE_CHANGE_REVIEW"))

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(make_finding(filename, 1, check, detail))

    for layer in ("primitive", "semantic", "component"):
        if not re.search(r"\b" + layer + r"\b", text, re.IGNORECASE):
            findings.append(make_finding(
                filename, 1, "missing-layer-classification",
                f"no {layer} layer classification in the token inventory"))

    definitions: Dict[str, List[Tuple[str, int]]] = {}
    hex_by_primitive: Dict[str, str] = {}
    parsed_defs: List[Tuple[str, str, int]] = []
    for match in TOKEN_DEF_RE.finditer(text):
        name = match.group(1)
        value = match.group(2).strip()
        lineno = text.count("\n", 0, match.start()) + 1
        parsed_defs.append((name, value, lineno))
        definitions.setdefault(name, []).append((value, lineno))
        if not name.startswith("--color-") and HEX_VALUE_RE.match(value):
            hex_by_primitive.setdefault(value.lower(), name)

    graph: Dict[str, Set[str]] = {}
    for name, value, lineno in parsed_defs:
        if not VALID_NAME_RE.match(name):
            findings.append(make_finding(
                filename, lineno, "invalid-token-name",
                f"proposed token definition {name} is not lowercase kebab-case"))
        if THEME_LEAK_NAME_RE.match(name):
            findings.append(make_finding(
                filename, lineno, "theme-leak-in-name",
                f"proposed token definition {name} bakes a theme into a theme-agnostic name"))
        if SEMANTIC_NUMERIC_RE.match(name):
            findings.append(make_finding(
                filename, lineno, "value-literal-in-semantic-name",
                f"proposed semantic token definition {name} bakes a numeric value into its name"))
        segments = name[2:].split("-")
        is_primitive_palette = (
            len(segments) == 2 and segments[0] in COLOR_WORDS and segments[1].isdigit()
        )
        if not is_primitive_palette and any(segment in COLOR_WORDS for segment in segments[1:]):
            findings.append(make_finding(
                filename, lineno, "raw-color-in-token-name",
                f"proposed token definition {name} bakes a raw color into a semantic or component name"))
        references = VAR_REF_RE.findall(value)
        graph.setdefault(name, set()).update(references)
        for reference in references:
            if reference not in definitions:
                findings.append(make_finding(
                    filename, lineno, "unresolved-alias-reference",
                    f"token definition {name} references undefined token {reference}"))
        if name.startswith("--color-") and HEX_VALUE_RE.match(value):
            primitive = hex_by_primitive.get(value.lower())
            if primitive is not None and primitive != name:
                findings.append(make_finding(
                    filename, lineno, "semantic-hex-literal-duplicate",
                    f"semantic token definition {name} duplicates primitive {primitive} as a hex literal; reference it with var()"))

    for name, entries in definitions.items():
        seen_values: Dict[str, int] = {}
        for value, lineno in entries:
            if value in seen_values:
                findings.append(make_finding(
                    filename, lineno, "duplicate-token-definition",
                    f"token {name} is defined more than once with the same value"))
            elif seen_values:
                findings.append(make_finding(
                    filename, lineno, "duplicate-token-definition",
                    f"token {name} is defined more than once with conflicting values"))
            seen_values[value] = lineno

    cycle_members = find_cycle_members(graph)
    if cycle_members:
        first = cycle_members[0]
        cycle_line = definitions.get(first, [("", 1)])[0][1]
        findings.append(make_finding(
            filename, cycle_line, "alias-cycle",
            "alias cycle detected involving: " + ", ".join(cycle_members)))

    return findings


def read_target_bytes(path: str) -> Optional[bytes]:
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError:
        return None


def decode_target(raw: bytes, path: str, findings: List[Dict]) -> Optional[str]:
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(make_finding(
            path, 1, "utf8-bom", f"file starts with a UTF-8 BOM: {path}"))
        raw = raw[3:]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        findings.append(make_finding(
            path, 1, "unreadable-file", f"could not decode file as UTF-8: {path}"))
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(make_finding(
                path, 1, "no-auditable-files",
                f"directory contains no Markdown token audit files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            raw = read_target_bytes(full)
            if raw is None:
                findings.append(make_finding(
                    full, 1, "unreadable-file", f"could not read file: {full}"))
                continue
            text = decode_target(raw, full, findings)
            if text is None:
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(make_finding(
                path, 1, "target-missing", f"target does not exist: {path}"))
            return findings, 0
        raw = read_target_bytes(path)
        if raw is None:
            findings.append(make_finding(
                path, 1, "unreadable-file", f"could not read file: {path}"))
            return findings, 0
        text = decode_target(raw, path, findings)
        if text is None:
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "TOKEN NAMING AUDIT - audit_token_names.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL - {len(blockers)} blocker(s)")
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} - {finding['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_token_names.py",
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
    parser = argparse.ArgumentParser(prog="audit_token_names.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f.get("blocker") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
