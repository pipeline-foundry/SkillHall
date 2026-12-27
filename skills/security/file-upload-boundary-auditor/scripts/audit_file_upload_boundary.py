#!/usr/bin/env python3
"""audit_file_upload_boundary.py

Deterministic, standard-library-only verifier for authorized file-upload boundary reviews in Markdown.
Implements the blocker checks of references/file-upload-boundary-rubric.md.

Audits a target (Markdown, JSON, YAML, or text file, or a directory of them) for:

  * missing authorization check
  * missing size cap
  * missing magic-byte check / type allowlist
  * missing path-traversal guard
  * missing quarantine, scan, or sandboxed processing
  * missing tenant isolation
  * missing safe-download control
  * forbidden anti-patterns (extension-only check, public storage access)
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte order mark

CLI: python audit_file_upload_boundary.py <target> [--format {text,json}] [--dry-run]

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

PLACEHOLDER_LINE_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
AUDIT_SUFFIXES = (".md", ".json", ".yaml", ".yml", ".txt")

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(authorization\s+check|authorize\s+(every|upload|download)|access\s+control)",
     "missing-authorization-check",
     "no authorization check before accepting or serving uploaded files"),
    (r"(?i)(size\s+cap|max(?:imum)?\s+(?:file\s+)?size|byte\s+limit|file-size\s+limit)",
     "missing-size-cap",
     "no explicit maximum file size cap or byte limit at ingress"),
    (r"(?i)(magic\s*bytes?|content\s+sniff|X-Content-Type-Options|nosniff)",
     "missing-magic-byte-check",
     "no magic-byte content check or anti-sniffing control described"),
    (r"(?i)(allowlist|allowed\s+types?)",
     "missing-type-allowlist",
     "no type allowlist; extension or client-declared type alone is insufficient"),
    (r"(?i)(path\s+traversal|saniti[sz]ed\s+(?:file\s*)?name|server-generated\s+(?:unguessable\s+)?(?:object\s+)?key|generated\s+object\s+key)",
     "missing-path-traversal-guard",
     "no path-traversal guard or server-generated object key described"),
    (r"(?i)(quarantine|malware\s+scan(?:ner)?|virus\s+scan|sandbox(?:ed|ing)?\s+(?:processing|worker))",
     "missing-quarantine-or-scan",
     "no quarantine, malware scan, or sandboxed processing boundary described"),
    (r"(?i)(tenant\s+isolation|tenant-scoped|per-tenant|object-level\s+authorization)",
     "missing-tenant-isolation",
     "no tenant isolation or tenant-scoped storage described"),
    (r"(?i)(content-disposition|signed\s+url|isolated\s+domain|serve\s+from)",
     "missing-safe-download",
     "no safe-download control (content-disposition, scoped signed URL, or isolated domain)"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

FORBIDDEN_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)extension[-\s]only",
     "extension-only-check",
     "extension-only validation is an anti-pattern; require allowlist plus magic-byte check"),
    (r"(?i)public\s+(?:bucket|read\s+access|object\s+access)",
     "public-storage-access",
     "public bucket or object access bypasses per-file authorization"),
]
FORBIDDEN_RES = [(re.compile(p), check, detail) for p, check, detail in FORBIDDEN_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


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

    for pattern, check, detail in FORBIDDEN_RES:
        for match in pattern.finditer(text):
            line_no = text.count("\n", 0, match.start()) + 1
            findings.append(_finding(filename, line_no, check, detail))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file"
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "invalid UTF-8"
    if has_bom:
        text = text.lstrip("\ufeff")
    return text, ("utf8-bom" if has_bom else None)


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(AUDIT_SUFFIXES))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files",
                                     f"directory contains no auditable files: {path}"))
            return findings, 0
        candidates = [os.path.join(path, name) for name in names]
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing",
                                     f"target does not exist: {path}"))
            return findings, 0
        candidates = [path]
    for full in candidates:
        if not os.path.isfile(full):
            continue
        text, error = read_text(full)
        if text is None:
            findings.append(_finding(full, 1, "unreadable-file",
                                     error or f"could not read file: {full}"))
            continue
        files_audited += 1
        if error == "utf8-bom":
            findings.append(_finding(full, 1, "utf8-bom",
                                     "file contains a UTF-8 byte order mark; save as UTF-8 without BOM"))
        findings.extend(audit_text(text, full))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        "FILE UPLOAD BOUNDARY AUDIT — audit_file_upload_boundary.py",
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
        "tool": "audit_file_upload_boundary.py",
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
    parser = argparse.ArgumentParser(prog="audit_file_upload_boundary.py")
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
