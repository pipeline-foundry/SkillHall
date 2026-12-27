#!/usr/bin/env python3
"""audit_detection_rules.py

Deterministic, standard-library-only verifier for Sigma, YARA, KQL and
JSON/YAML detection rule packs. Implements the blocker checks of
references/detection-rule-audit-rubric.md.

Audits a rule target (single rule file or directory of rule files) for:

  * overly broad wildcards / match-all patterns
  * missing MITRE ATT&CK tactic and technique mapping
  * missing false-positive notes
  * missing logsource (or log-source/table anchor) or test-case anchor
  * missing severity or status metadata

CLI: python audit_detection_rules.py <rule.yml|dir> [--format {text,json}] [--dry-run]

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
from typing import Dict, List, Optional, Tuple

AUDITABLE_EXTS = {".yml", ".yaml", ".json", ".kql", ".yar", ".yara"}

MITRE_TACTIC_RE = re.compile(r"\b(?:attack\.)?ta\d{4}\b", re.I)
MITRE_TECHNIQUE_RE = re.compile(
    r"\battack\.t\d{4}\b|\bT(?!(?:19|20)\d\d)\d{4}(?:\.\d{3})?\b",
    re.I,
)
FALSE_POSITIVE_RE = re.compile(r"(?i)false.?positiv")
TEST_CASE_RE = re.compile(r"(?i)test.?case")

WILDCARD_SCALAR_RE = re.compile(r"(?m)^\s*[A-Za-z_][\w\-]*\s*[:=]\s*(['\"]?)\*(['\"]?)\s*$")
WILDCARD_REGEX_RE = re.compile(r"(?m)^\s*[A-Za-z_][\w\-]*\s*[:=]\s*(['\"]?)\.\*(['\"]?)\s*$")
YARA_STAR_RE = re.compile(r"(?m)^\s*\$\w+\s*=\s*(['\"])\*\1\s*$")
YARA_REGEX_RE = re.compile(r"(?m)^\s*\$\w+\s*=\s*(['\"])\.\*\1\s*$")
KQL_STAR_RE = re.compile(r"(?m)^\s*\*\s*\||\bwhere\s+\*\b|\bsearch\s+\*\b")
KQL_MATCH_ALL_RE = re.compile(r"matches\s+regex\s+(?:@)?(['\"])\.\*\1")
KQL_SEVERITY_RE = re.compile(r"(?m)^\s*//\s*severity\s*:\s*(\S+)")
KQL_STATUS_RE = re.compile(r"(?m)^\s*//\s*status\s*:\s*(\S+)")
KQL_TABLE_RE = re.compile(r"(?m)\b([A-Za-z_][\w]*)\s*\|\s*(?:where|search|project|take|limit|summarize|count|extend)\b")
YARA_META_ASSIGN_RE = re.compile(r"(?m)^\s*([A-Za-z_]\w*)\s*=\s*(['\"])(.*?)\2\s*$")
RULE_NAME_RE = re.compile(r"(?m)^\s*rule\s+([A-Za-z_]\w*)")


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def naive_yaml_sections(text: str) -> Dict[str, List[str]]:
    """Very small indentation-based YAML section extractor (no PyYAML)."""
    sections: Dict[str, List[str]] = {}
    current: Optional[str] = None
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        if indent == 0 and not stripped.startswith("-") and ":" in stripped:
            key = stripped.split(":", 1)[0].strip()
            current = key
            sections.setdefault(key, [])
            rest = stripped.split(":", 1)[1].strip()
            if rest:
                sections[key].append(rest)
        elif current is not None and indent > 0:
            sections[current].append(stripped)
    return sections


def section_inline(sections: Dict[str, List[str]], key: str) -> Optional[str]:
    for value in sections.get(key, []) or []:
        if not value.startswith("-"):
            return value
    return None


def section_list(sections: Dict[str, List[str]], key: str) -> List[str]:
    out: List[str] = []
    for value in sections.get(key, []) or []:
        if value.startswith("- "):
            out.append(value[2:].strip())
        elif value:
            out.append(value)
    return out


def leaf_scalars(node, prefix: str = "") -> List[Tuple[str, str]]:
    found: List[Tuple[str, str]] = []
    if isinstance(node, dict):
        for key, value in node.items():
            name = f"{prefix}.{key}" if prefix else key
            found.extend(leaf_scalars(value, name))
    elif isinstance(node, list):
        for index, value in enumerate(node):
            found.extend(leaf_scalars(value, f"{prefix}[{index}]"))
    elif isinstance(node, str):
        found.append((prefix, node))
    return found


def sigma_rule(sections: Dict[str, List[str]], filename: str, full_text: str) -> Dict:
    detection_text = "\n".join(sections.get("detection", []) or [])
    return {
        "fmt": "sigma",
        "file": filename,
        "title": section_inline(sections, "title") or os.path.basename(filename),
        "level": section_inline(sections, "level"),
        "status": section_inline(sections, "status"),
        "tags": section_list(sections, "tags"),
        "references": section_list(sections, "references"),
        "detection_text": detection_text,
        "falsepositives": section_list(sections, "falsepositives"),
        "logsource": "logsource" in sections,
        "logsource_table": None,
        "tests": section_list(sections, "tests") + section_list(sections, "test_cases"),
        "raw_text": full_text,
    }


def yara_rule(text: str, filename: str) -> Dict:
    meta: Dict[str, str] = {}
    for match in YARA_META_ASSIGN_RE.finditer(text):
        meta[match.group(1).lower()] = match.group(3)
    name_match = RULE_NAME_RE.search(text)
    return {
        "fmt": "yara",
        "file": filename,
        "title": name_match.group(1) if name_match else os.path.basename(filename),
        "level": meta.get("severity"),
        "status": meta.get("status"),
        "tags": [],
        "references": [],
        "detection_text": "",
        "falsepositives": [meta[k] for k in ("false_positive", "falsepositives", "fp_notes") if k in meta],
        "logsource": None,
        "logsource_table": None,
        "tests": [meta[k] for k in ("test_case", "test_cases") if k in meta],
        "raw_text": text,
    }


def kql_rule(text: str, filename: str) -> Dict:
    severity_match = KQL_SEVERITY_RE.search(text)
    status_match = KQL_STATUS_RE.search(text)
    table_match = KQL_TABLE_RE.search(text)
    return {
        "fmt": "kql",
        "file": filename,
        "title": os.path.basename(filename),
        "level": severity_match.group(1) if severity_match else None,
        "status": status_match.group(1) if status_match else None,
        "tags": [],
        "references": [],
        "detection_text": "",
        "falsepositives": [],
        "logsource": None,
        "logsource_table": table_match.group(1) if table_match else None,
        "tests": [],
        "raw_text": text,
    }


def pack_rule_from_dict(data: Dict, filename: str) -> Dict:
    tags: List[str] = []
    for key in ("tags", "attack", "mitre", "techniques", "tactics"):
        value = data.get(key)
        if isinstance(value, str):
            tags.extend(re.findall(r"[^\s,;]+", value))
        elif isinstance(value, list):
            tags.extend(str(item) for item in value)
    fps = data.get("false_positives") or data.get("falsepositives") or data.get("false-positives")
    if isinstance(fps, str):
        fps = [fps]
    elif not isinstance(fps, list):
        fps = []
    tests = data.get("tests") or data.get("test_cases") or data.get("validation")
    if isinstance(tests, str):
        tests = [tests]
    elif not isinstance(tests, list):
        tests = []
    leaf_wildcards = [name for name, value in leaf_scalars(data) if value in ("*", ".*")]
    return {
        "fmt": "pack",
        "file": filename,
        "title": str(data.get("title") or data.get("name") or data.get("id") or os.path.basename(filename)),
        "level": str(data.get("severity") or data.get("level") or ""),
        "status": str(data.get("status") or ""),
        "tags": tags,
        "references": [],
        "detection_text": "",
        "falsepositives": fps,
        "logsource": bool(data.get("logsource") or data.get("source") or data.get("data_source")),
        "logsource_table": None,
        "tests": tests,
        "raw_text": json.dumps(data, ensure_ascii=False),
        "_leaf_wildcards": leaf_wildcards,
    }


def json_pack_rules(data, filename: str) -> List[Dict]:
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        rules_key = data.get("rules")
        if isinstance(rules_key, list):
            items = rules_key
        elif any(key in data for key in ("id", "title", "name", "rule", "detection", "query", "severity")):
            items = [data]
        else:
            items = []
    else:
        items = []
    rules: List[Dict] = []
    for item in items:
        if isinstance(item, dict):
            rules.append(pack_rule_from_dict(item, filename))
    return rules


def yaml_pack_rules(text: str, filename: str) -> List[Dict]:
    chunks = re.split(r"(?m)^- ", text)[1:]
    rules: List[Dict] = []
    for chunk in chunks:
        indented = "\n".join("  " + line for line in chunk.splitlines())
        sections = naive_yaml_sections(indented)
        rule = {
            "fmt": "pack",
            "file": filename,
            "title": section_inline(sections, "title") or os.path.basename(filename),
            "level": section_inline(sections, "severity") or section_inline(sections, "level") or "",
            "status": section_inline(sections, "status") or "",
            "tags": section_list(sections, "tags"),
            "references": section_list(sections, "references"),
            "detection_text": "\n".join(sections.get("detection", []) or []),
            "falsepositives": section_list(sections, "falsepositives"),
            "logsource": "logsource" in sections,
            "logsource_table": None,
            "tests": section_list(sections, "tests") + section_list(sections, "test_cases"),
            "raw_text": chunk,
        }
        rules.append(rule)
    return rules


def is_yara_text(text: str) -> bool:
    return bool(RULE_NAME_RE.search(text) or re.search(r"(?m)^\s*(meta|strings|condition)\s*:", text))


def parse_file(path: str) -> Tuple[List[Dict], List[Dict]]:
    """Return (rules, error_findings). Empty rules with no errors = not auditable."""
    ext = os.path.splitext(path)[1].lower()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError):
        finding = {
            "file": path, "line": 1, "check": "unreadable-file",
            "detail": f"could not read file: {path}", "blocker": True,
        }
        return [], [finding]
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if data is not None:
        return json_pack_rules(data, path), []
    if ext in (".yar", ".yara") or is_yara_text(text):
        return [yara_rule(text, path)], []
    if ext == ".kql":
        return [kql_rule(text, path)], []
    if ext in (".yml", ".yaml"):
        sections = naive_yaml_sections(text)
        if sections and "detection" in sections:
            return [sigma_rule(sections, path, text)], []
        if text.lstrip().startswith("- "):
            return yaml_pack_rules(text, path), []
        if sections and any(key in sections for key in ("title", "id", "name", "query", "rule")):
            return [pack_rule_from_dict(
                {key: section_inline(sections, key) for key in sections if section_inline(sections, key)},
                path,
            )], []
        return [], []
    return [], []


def audit_rule(rule: Dict) -> List[Dict]:
    findings: List[Dict] = []
    filename = rule["file"]
    text = rule.get("raw_text") or ""
    fmt = rule.get("fmt", "unknown")
    label = rule.get("title") or os.path.basename(filename)

    # --- severity / status metadata ---
    if fmt == "kql":
        if not KQL_SEVERITY_RE.search(text):
            findings.append(_finding(filename, 1, "missing-severity",
                                     f"rule '{label}': no severity metadata (comment '// severity: ...')"))
        if not KQL_STATUS_RE.search(text):
            findings.append(_finding(filename, 1, "missing-status",
                                     f"rule '{label}': no status metadata (comment '// status: ...')"))
    else:
        if not rule.get("level"):
            findings.append(_finding(filename, 1, "missing-severity",
                                     f"rule '{label}': no severity/level metadata"))
        if not rule.get("status"):
            findings.append(_finding(filename, 1, "missing-status",
                                     f"rule '{label}': no status metadata"))

    # --- MITRE ATT&CK tactic + technique mapping ---
    tactics = MITRE_TACTIC_RE.findall(text)
    techniques = MITRE_TECHNIQUE_RE.findall(text)
    if not tactics:
        findings.append(_finding(filename, 1, "missing-mitre-mapping",
                                 f"rule '{label}': no MITRE ATT&CK tactic mapping (attack.ta####)"))
    if not techniques:
        findings.append(_finding(filename, 1, "missing-mitre-mapping",
                                 f"rule '{label}': no MITRE ATT&CK technique mapping (attack.T####)"))

    # --- overly broad wildcards / match-all patterns ---
    wildcards: List[Tuple[int, str]] = []
    detection_text = rule.get("detection_text") or ""
    if fmt == "sigma":
        for match in WILDCARD_SCALAR_RE.finditer(detection_text):
            wildcards.append((line_of(detection_text, match.start()), match.group(0).strip()))
        for match in WILDCARD_REGEX_RE.finditer(detection_text):
            wildcards.append((line_of(detection_text, match.start()), match.group(0).strip()))
    elif fmt == "yara":
        for match in YARA_STAR_RE.finditer(text):
            wildcards.append((line_of(text, match.start()), match.group(0).strip()))
        for match in YARA_REGEX_RE.finditer(text):
            wildcards.append((line_of(text, match.start()), match.group(0).strip()))
    elif fmt == "kql":
        for match in KQL_STAR_RE.finditer(text):
            wildcards.append((line_of(text, match.start()), match.group(0).strip()))
        for match in KQL_MATCH_ALL_RE.finditer(text):
            wildcards.append((line_of(text, match.start()), match.group(0).strip()))
    elif fmt == "pack":
        for match in rule.get("_leaf_wildcards", []):
            wildcards.append((1, f"leaf value '{match}'"))
    if wildcards:
        snippets = "; ".join(f"line {lineno}: {snippet}" for lineno, snippet in wildcards[:5])
        findings.append(_finding(filename, wildcards[0][0], "broad-wildcard",
                                 f"rule '{label}': overly broad wildcard / match-all pattern ({snippets})"))

    # --- false-positive notes ---
    false_positives = rule.get("falsepositives") or []
    if not false_positives and not FALSE_POSITIVE_RE.search(text):
        findings.append(_finding(filename, 1, "missing-false-positives",
                                 f"rule '{label}': no documented false-positive notes"))

    # --- logsource / log-source anchor ---
    if fmt == "sigma" and not rule.get("logsource"):
        findings.append(_finding(filename, 1, "missing-logsource",
                                 f"rule '{label}': no logsource block"))
    elif fmt == "kql" and not rule.get("logsource_table"):
        findings.append(_finding(filename, 1, "missing-logsource",
                                 f"rule '{label}': no log-source table anchor"))
    elif fmt == "pack" and not rule.get("logsource"):
        findings.append(_finding(filename, 1, "missing-logsource",
                                 f"rule '{label}': no logsource / source / data_source declaration"))

    # --- test-case anchor ---
    tests = rule.get("tests") or []
    if not tests and not TEST_CASE_RE.search(text):
        findings.append(_finding(filename, 1, "missing-test-cases",
                                 f"rule '{label}': no test-case anchor (positive/negative/edge cases)"))

    return findings


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0

    def consume(file_path: str) -> None:
        nonlocal files_audited
        rules, errors = parse_file(file_path)
        findings.extend(errors)
        if not rules and not errors:
            return  # not a rule file: skip silently
        files_audited += 1
        for rule in rules:
            findings.extend(audit_rule(rule))

    if os.path.isdir(path):
        any_auditable = False
        for root, _dirs, names in os.walk(path):
            for name in sorted(names):
                full = os.path.join(root, name)
                if os.path.splitext(name)[1].lower() not in AUDITABLE_EXTS:
                    continue
                rules, _errors = parse_file(full)
                if rules:
                    any_auditable = True
                consume(full)
        if not any_auditable:
            findings.append({
                "file": path, "line": 1, "check": "no-auditable-files",
                "detail": f"directory contains no auditable rule files: {path}",
                "blocker": True,
            })
    else:
        if not os.path.exists(path):
            findings.append({
                "file": path, "line": 1, "check": "target-missing",
                "detail": f"target does not exist: {path}",
                "blocker": True,
            })
            return findings, 0
        rules, errors = parse_file(path)
        findings.extend(errors)
        if rules:
            files_audited = 1
            for rule in rules:
                findings.extend(audit_rule(rule))
        elif not errors:
            findings.append({
                "file": path, "line": 1, "check": "not-a-rule-file",
                "detail": f"target is not an auditable Sigma/YARA/KQL/JSON rule: {path}",
                "blocker": True,
            })
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "DETECTION RULE AUDIT — audit_detection_rules.py",
        f"Target: {target}",
        f"Dry run: {dry_run}",
        "",
    ]
    if blockers:
        lines.append(f"RESULT: FAIL — {len(blockers)} blocker(s)")
    else:
        lines.append("RESULT: PASS — no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                f"  {number}. [{finding['check']}] {finding['file']}:{finding.get('line', 1)} — {finding['detail']}"
            )
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_detection_rules.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": 0,
        "files_audited": len({f["file"] for f in findings}),
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_detection_rules.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, _files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f.get("blocker") for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
