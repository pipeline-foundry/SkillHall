#!/usr/bin/env python3
"""Deterministic, offline skill-claim auditor (Python 3.10+ stdlib only).

Scans Markdown and JSON skill artifacts for semantic capability overclaims:

- `VERIFIED` / `2x2 Verified` / `status: "VERIFIED"` stamps without a valid,
  SHA-pinned `promotion-receipt.json` bound to the current file.
- Unbacked empirical metrics / fabricated percentages (accuracy, detection,
  lift, precision, recall, coverage claims carrying a `%` figure) without a
  matching promotion receipt.
- Placeholder strings (TODO, TBD, FIXME, PLACEHOLDER, XXX, lorem ipsum).
- Marketing superlatives ("100%", "zero false positives", guarantees of
  detection/prevention/safety, "all OWASP risks/vectors").

Exit codes:
  0 = PASS (no blockers), or --dry-run
  1 = One or more blocker findings found (fail-closed)
  2 = Usage or I/O error
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

VERIFIED_PATTERNS: List[str] = [
    r"\bverified_2x2\b",
    r"(?i)2\u00d72\s*verified",
    r"(?i)2x2\s*verified",
    r'(?i)status\s*[:=]\s*["\']?verified["\']?',
]

UNBACKED_METRIC_PATTERNS: List[str] = [
    r"(?i)\b(?:accuracy|detection|lift|precision|recall|coverage|prevent|catches?|reduce|improve|guarantee)\b[^.]*\d+(?:\.\d+)?%",
    r"(?i)\d+(?:\.\d+)?%[^.]*\b(?:accuracy|detection|lift|precision|recall|coverage|prevent|catches?|reduce|improve|guarantee)\b",
]

PLACEHOLDER_PATTERNS: List[str] = [
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"\bPLACEHOLDER\b",
    r"\bXXX\b",
    r"(?i)lorem\s+ipsum",
]

SUPERLATIVE_PATTERNS: List[str] = [
    r"\b100%\b",
    r"(?i)zero\s+false\s+positives",
    r"(?i)\bguarantee\w*\s+(?:detection|prevention|safety|accuracy)\b",
    r"(?i)\ball\s+(?:owasp|risks?|vulnerabilities?|vectors?)\b",
]


@dataclass
class ClaimFinding:
    severity: str
    rule: str
    path: str
    line: int
    message: str


def read_text(path: Path) -> Tuple[Optional[str], Optional[str], bool]:
    """Return (text, decode_error, has_bom)."""
    raw = path.read_bytes()
    has_bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return None, str(exc), has_bom
    return text, None, has_bom


def load_receipt(directory: Path) -> Tuple[Optional[dict], Optional[str]]:
    """Load and validate `promotion-receipt.json` from a directory."""
    receipt = directory / "promotion-receipt.json"
    if not receipt.is_file():
        return None, "promotion-receipt.json missing"
    try:
        data = json.loads(receipt.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return None, f"promotion-receipt.json invalid JSON: {exc}"
    if not isinstance(data, dict):
        return None, "promotion-receipt.json is not a JSON object"
    return data, None


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_artifact(path: Path, rel_path: str, receipt_dir: Path) -> List[ClaimFinding]:
    findings: List[ClaimFinding] = []
    text, decode_error, has_bom = read_text(path)
    if decode_error is not None:
        findings.append(ClaimFinding("CRITICAL", "ENCODING_ERROR", rel_path, 0, f"Invalid UTF-8 encoding: {decode_error}"))
        return findings
    if has_bom:
        findings.append(ClaimFinding("CRITICAL", "UTF8_BOM", rel_path, 0, "File contains a UTF-8 BOM; must be UTF-8 without BOM."))

    lines = text.splitlines()

    verified_hits = [p for p in VERIFIED_PATTERNS if re.search(p, text)]
    if verified_hits:
        receipt, receipt_err = load_receipt(receipt_dir)
        hash_ok = False
        if receipt is not None and path.name.lower() == "skill.md":
            hash_ok = receipt.get("skill_md_sha256") == sha256_of(path)
        if receipt is None or (path.name.lower() == "skill.md" and not hash_ok):
            detail = receipt_err or ("skill_md_sha256 mismatch" if path.name.lower() == "skill.md" else "")
            findings.append(ClaimFinding("CRITICAL", "VERIFIED_WITHOUT_RECEIPT", rel_path, 0,
                                         f"VERIFIED stamp without a valid SHA-pinned promotion-receipt.json {detail}".strip()))

    for index, line in enumerate(lines, start=1):
        for pattern in UNBACKED_METRIC_PATTERNS:
            if re.search(pattern, line):
                findings.append(ClaimFinding("CRITICAL", "UNBACKED_METRIC", rel_path, index,
                                             f"Unbacked empirical metric/fabricated percentage: {line.strip()}"))
                break

    for index, line in enumerate(lines, start=1):
        for pattern in PLACEHOLDER_PATTERNS:
            if re.search(pattern, line):
                findings.append(ClaimFinding("MODERATE", "PLACEHOLDER_CONTENT", rel_path, index,
                                             f"Placeholder/incomplete content: {line.strip()}"))
                break

    for index, line in enumerate(lines, start=1):
        for pattern in SUPERLATIVE_PATTERNS:
            if re.search(pattern, line):
                findings.append(ClaimFinding("MODERATE", "MARKETING_SUPERLATIVE", rel_path, index,
                                             f"Marketing superlative claim: {line.strip()}"))
                break

    return findings


def iter_target_files(target: Path) -> Iterable[Path]:
    if target.is_file():
        yield target
        return
    for item in sorted(target.iterdir()):
        if item.is_file() and item.suffix.lower() in (".md", ".json"):
            yield item


def format_text(target: str, verdict: str, dry_run: bool, counts: Dict[str, int], files_scanned: int,
                findings: List[dict]) -> str:
    lines = [
        f"Claim Audit: {target}",
        f"Verdict: {verdict} | Mode: {'dry-run' if dry_run else 'gate'}",
        f"Files scanned: {files_scanned} | CRITICAL: {counts['critical']} | total findings: {counts['total']}",
    ]
    if not findings:
        lines.append("Findings: none")
    else:
        for item in findings:
            lines.append(f"[{item['severity']}] {item['rule']} {item['path']}:{item['line']} - {item['message']}")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Offline deterministic skill-claim auditor.")
    parser.add_argument("target", help="Markdown/JSON skill artifact file or directory to audit.")
    parser.add_argument("--dry-run", action="store_true", help="Report findings without failing exit code.")
    parser.add_argument("--format", choices=("json", "text"), default="text", help="Output format.")
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.exists():
        print(f"ERROR: Target path does not exist: {args.target}", file=sys.stderr)
        return 2

    receipt_dir = target if target.is_dir() else target.parent
    all_findings: List[dict] = []
    files_scanned = 0
    for item in iter_target_files(target):
        rel_path = item.name if target.is_dir() else str(item)
        file_findings = validate_artifact(item, rel_path, receipt_dir)
        all_findings.extend(asdict(f) for f in file_findings)
        files_scanned += 1

    critical = sum(1 for f in all_findings if f["severity"] == "CRITICAL")
    total = len(all_findings)
    verdict = "FAIL" if critical > 0 else "PASS"
    counts = {"critical": critical, "total": total}

    if args.format == "json":
        payload = {
            "target": str(args.target),
            "dry_run": bool(args.dry_run),
            "verdict": verdict,
            "files_scanned": files_scanned,
            "counts": counts,
            "findings": all_findings,
            "skipped": [],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_text(str(args.target), verdict, bool(args.dry_run), counts, files_scanned, all_findings))

    if args.dry_run:
        return 0
    return 1 if critical > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
