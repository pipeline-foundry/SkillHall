#!/usr/bin/env python3
"""verify_pdf_redaction.py

Deterministic, standard-library-only verifier for PDF redaction verification receipts in Markdown.
Implements the blocker checks of references/pdf-redaction-rubric.md.

Audits a target (Markdown, JSON, YAML, or text file, or a directory of them) for:

  * missing text-layer extraction check
  * missing OCR layer check
  * missing annotations/form-field check
  * missing metadata check
  * missing attachment check
  * missing overlay-vs-true-removal classification
  * missing release verdict
  * forbidden acceptance of a visual-only overlay
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte order mark

CLI: python verify_pdf_redaction.py <target> [--format {text,json}] [--dry-run]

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
    (r"(?i)(text-layer|text\s+layer\s+extraction|extractable\s+text)",
     "missing-text-layer-check",
     "no text-layer extraction check of extractable text described"),
    (r"(?i)(OCR\s+(?:layer|check)|hidden\s+OCR|ocr\s+text\s+layer)",
     "missing-ocr-layer-check",
     "no OCR layer check for hidden OCR text described"),
    (r"(?i)(annotations?|form\s+field)",
     "missing-annotations-check",
     "no annotations or form-field check described"),
    (r"(?i)(metadata|\bXMP\b)",
     "missing-metadata-check",
     "no metadata check described"),
    (r"(?i)(attachments?|embedded\s+files?)",
     "missing-attachment-check",
     "no attachments or embedded-files check described"),
    (r"(?i)(COSMETIC_OVERLAY|TRUE_REMOVAL|true\s+removal|object\s+removal)",
     "missing-overlay-classification",
     "no redaction classification (overlay vs true removal) stated"),
    (r"(?i)(SAFE_TO_RELEASE|DO_NOT_RELEASE|release\s+verdict)",
     "missing-release-verdict",
     "no release verdict (SAFE_TO_RELEASE / DO_NOT_RELEASE) stated"),
]
REQUIRED_RES = [(re.compile(p), check, detail) for p, check, detail in REQUIRED_CHECKS]

FORBIDDEN_CHECKS: List[Tuple[str, str, str]] = [
    (r"(?i)(visual-only|cosmetic\s+overlay\s+(?:is\s+)?(?:sufficient|safe|acceptable)|black\s+box\w*\s+(?:are\s+)?sufficient)",
     "visual-only-overlay",
     "a visual-only black-box overlay over intact text is not a redaction"),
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
        "PDF REDACTION AUDIT — verify_pdf_redaction.py",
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
        "tool": "verify_pdf_redaction.py",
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
    parser = argparse.ArgumentParser(prog="verify_pdf_redaction.py")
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
