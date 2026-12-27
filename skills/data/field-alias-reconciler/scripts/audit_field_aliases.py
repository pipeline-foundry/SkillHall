#!/usr/bin/env python3
"""audit_field_aliases.py

Deterministic, standard-library-only verifier for canonical field-alias
mapping registries. Implements the blocker checks of
references/field-alias-rubric.md.

Audits a mapping target (Markdown, JSON, CSV, or YAML text file, or a
directory of such files) for:

  * missing canonical field registry
  * missing explicit alias mapping
  * missing type mapping or cast rule
  * missing unit or scale conversion
  * missing collision and ambiguity guard
  * missing unmapped-field handling
  * missing timezone convention
  * missing key-format normalization
  * UTF-8 BOM at byte level
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * ambiguous-alias-collision: one normalized alias (lowercase, with
    underscore and hyphen removed) mapping to two different canonicals

CLI: python audit_field_aliases.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. The dry-run flag is honoured as a
no-op because the audit never writes. Python 3.10+, stdlib imports only,
no network.
"""

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)\bcanonical\b",
     "missing-canonical-field",
     "no canonical field registry or canonical field named"),
    (r"(?i)\balias\b",
     "missing-alias-mapping",
     "no explicit alias mapping stated"),
    (r"(?i)(data\s+type|type\s+mapping|cast)",
     "missing-type-mapping",
     "no data type, type mapping, or cast rule stated"),
    (r"(?i)(unit|scale\s+factor|conversion)",
     "missing-unit-scale-conversion",
     "no unit, scale factor, or conversion rule stated"),
    (r"(?i)(ambiguous|collision|many-to-one|one-to-many)",
     "missing-collision-ambiguity-guard",
     "no ambiguous, collision, many-to-one, or one-to-many guard stated"),
    (r"(?i)(unmapped|quarantine|reject\s+unmapped)",
     "missing-unmapped-handling",
     "no unmapped-field or quarantine handling stated"),
    (r"(?i)(timezone|time\s+zone)",
     "missing-timezone-convention",
     "no timezone or time zone convention stated"),
    (r"(?i)(key\s+format|normali[sz]ation|case-insensitive)",
     "missing-key-format-normalization",
     "no key format, normalization, or case-insensitive rule stated"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

TOKEN = r"[A-Za-z0-9]+(?:[_\-.][A-Za-z0-9]+)*"
ALIAS_PAIR_RE = re.compile(
    r"(?P<alias>" + TOKEN + r")\s*(?:->|=>)\s*`?(?P<canonical>" + TOKEN + r")`?"
)

AUDITABLE_SUFFIXES = {".md", ".json", ".csv", ".yaml", ".yml", ".txt"}
UTF8_BOM = b"\xef\xbb\xbf"


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def _normalize(token: str) -> str:
    return token.lower().replace("_", "").replace("-", "")


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_LINE_RE.search(line)
        if placeholder:
            findings.append({
                "file": filename,
                "line": lineno,
                "check": "placeholder",
                "detail": f"unresolved placeholder '{placeholder.group(0)}'",
                "blocker": True,
            })

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))

    seen: Dict[str, Tuple[str, str]] = {}
    for lineno, line in enumerate(lines, 1):
        for match in ALIAS_PAIR_RE.finditer(line):
            alias = match.group("alias")
            canonical = match.group("canonical")
            norm_alias = _normalize(alias)
            norm_canonical = _normalize(canonical)
            previous = seen.get(norm_alias)
            if previous is None:
                seen[norm_alias] = (norm_canonical, canonical)
            elif previous[0] != norm_canonical:
                findings.append(_finding(
                    filename, lineno, "ambiguous-alias-collision",
                    f"normalized alias '{alias}' maps to both "
                    f"'{previous[1]}' and '{canonical}'",
                ))
    return findings


def _audit_file(full: str) -> Tuple[List[Dict], bool]:
    try:
        with open(full, "rb") as handle:
            raw = handle.read()
    except OSError:
        return [_finding(full, 1, "unreadable-file",
                         f"could not read file: {full}")], False
    findings: List[Dict] = []
    body = raw
    if raw.startswith(UTF8_BOM):
        findings.append(_finding(
            full, 1, "utf8-bom-blocker",
            "file starts with a UTF-8 BOM; rewrite as UTF-8 without BOM",
        ))
        body = raw[len(UTF8_BOM):]
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError:
        return findings + [_finding(full, 1, "unreadable-file",
                                     f"could not read file: {full}")], False
    findings.extend(audit_text(text, full))
    return findings, True


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(
            name for name in os.listdir(path)
            if os.path.splitext(name)[1].lower() in AUDITABLE_SUFFIXES
        )
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no auditable files: {path}"))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            file_findings, ok = _audit_file(full)
            findings.extend(file_findings)
            if ok:
                files_audited += 1
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        file_findings, ok = _audit_file(path)
        findings.extend(file_findings)
        if ok:
            files_audited = 1
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "FIELD ALIAS AUDIT — audit_field_aliases.py",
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


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_field_aliases.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": 0,
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_field_aliases.py")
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