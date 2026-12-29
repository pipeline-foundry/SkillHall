#!/usr/bin/env python3
"""audit_accessibility_claim.py

Deterministic, standard-library-only verifier for public accessibility claims
matched against a supplied audit report / VPAT-ACR. Implements the BLOCKER
checks of references/conformance-claim-rubric.md.

This tool checks the delivered audit document itself (the claim matrix, the
report-evidence section, and the corrected statement), then cross-checks the
claim against the report evidence section. It does not fetch the live site,
call an automated scanner, or judge legal compliance.

Domain checks:
  * claim document declares a verifier-readable claim matrix
  * declared claim level uses the taxonomy (full conformance / partial / supports / commitment)
  * a conformance claim names an evaluated standard and level
  * the standard claimed matches the standard the report states it evaluated
  * open Partially Supports / Does Not Support rows are surfaced when a full claim is made
  * an automated-only method is not paired with a full-conformance claim
  * a certification claim carries an issuer and certificate locator
  * file is UTF-8 without BOM
  * no unresolved TBD / TODO / FIXME placeholders

CLI: python audit_accessibility_claim.py <target> [--format {text,json}] [--dry-run]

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
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme)\b")
BOM = b"\xef\xbb\xbf"

CLAIM_LEVELS = {
    "full": r"(?i)\b(full conformance|fully conformant|fully compliant|100%\s*accessible)\b",
    "partial": r"(?i)\b(partial conformance|partially conformant|partially compliant)\b",
    "supports": r"(?i)\b(vpat|acr)\b.*\bsupports?\b|\bsupports?\b.*\b(vpat|acr)\b",
    "commitment": r"(?i)\b(committed to accessibility|accessibility commitment|aspirational)\b",
}

STANDARD_RE = re.compile(r"(?i)WCAG\s*(2\.[012])\s*(Level\s*)?(A|AA|AAA)\b")
REPORT_STANDARD_RE = re.compile(
    r"(?i)(report|vpat|acr|evaluat|audit)[^\n]*?WCAG\s*(2\.[012])\s*(Level\s*)?(A|AA|AAA)\b"
)
CLAIM_STANDARD_RE = re.compile(
    r"(?i)(claim|statement|marketing|public)[^\n]*?WCAG\s*(2\.[012])\s*(Level\s*)?(A|AA|AAA)\b"
)
LEVEL_RANK = {"a": 1, "aa": 2, "aaa": 3}

CERT_CLAIM_RE = re.compile(r"(?i)\b(certified|certification|official(ly)?\s+(approved|endorsed))\b")
CERT_EVIDENCE_RE = re.compile(r"(?i)\b(issuer|certificate\s*(id|number|locator)?|certifying\s+body)\b")

AUTOMATED_ONLY_RE = re.compile(
    r"(?i)\b(automated[- ]only|automated\s+scan\s+only|scanner\s+only|no\s+manual|"
    r"no\s+assistive\s+technology|without\s+assistive\s+technology)\b"
)
AT_EVIDENCE_RE = re.compile(r"(?i)\b(nvda|jaws|voiceover|talkback|screen\s+reader|screen-reader|keyboard-only)\b")

OPEN_BARRIER_RE = re.compile(
    r"(?i)\b(partially support(s|ed)?|does not support|doesn'?t support|not supported)\b"
)
FULL_CLAIM_RE = re.compile(r"(?i)\b(full conformance|fully conformant|fully compliant|all criteria met|100%\s*accessible)\b")
OPEN_ACK_RE = re.compile(r"(?i)\b(open barrier|open issue|open defect|not met|non-?conformance|exception)\b")

SCOPE_SURFACE_RE = re.compile(r"(?i)\b(surface|scope|url|platform|template|app|pdf|widget|iframe)s?\s*:")
REPORT_EVIDENCE_RE = re.compile(r"(?i)(^|\n)#{1,6}\s*.*(report evidence|supplied report|evidence inventory)")
CLAIM_MATRIX_RE = re.compile(r"(?i)(^|\n)#{1,6}\s*.*(claim (verification )?matrix|claim inventory)")

TESTED_SURFACE_RE = re.compile(r"(?i)\b(tested|evaluated|in-scope)\b[^\n]*\b(surface|url|template|platform|app|pdf|widget)s?\b")
OUTSIDE_SCOPE_RE = re.compile(r"(?i)\b(outside|out\s+of)\s*[- ]?scope\b|\bOUTSIDE_REPORT_SCOPE\b")
REMEDIATION_CLAIM_RE = re.compile(r"(?i)\b(all issues? (are |were )?(now )?resolved|fully remediated|zero open issues)\b")
RETEST_EVIDENCE_RE = re.compile(r"(?i)\b(retest|re-test|re-?evaluation|verification letter|independent test)\b")
DATE_RE = re.compile(r"\b(20\d{2})-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])\b")
STALE_MARK_RE = re.compile(r"(?i)\b(STALE_OR_UNVERIFIED_DATE|UNVERIFIED)\b")


def finding(filename: str, line: int, check: str, detail: str) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": True}


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _declared_claim_level(text: str) -> Optional[str]:
    for level, pattern in CLAIM_LEVELS.items():
        if re.search(pattern, text):
            return level
    return None


def _standard_pairs(pattern: re.Pattern, text: str) -> List[Tuple[str, str, str]]:
    pairs = []
    for match in pattern.finditer(text):
        version = match.group(2)
        level = (match.group(4) or "").upper()
        pairs.append((version, level, match.group(0).strip()))
    return pairs


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    for match in PLACEHOLDER_RE.finditer(text):
        findings.append(
            finding(
                filename,
                _line_of(text, match.start()),
                "placeholder",
                "unresolved placeholder '%s'" % match.group(0),
            )
        )
        break

    if not CLAIM_MATRIX_RE.search(text):
        findings.append(
            finding(filename, 1, "missing-claim-matrix", "no claim matrix section (claim, source, verdict)")
        )

    level = _declared_claim_level(text)
    if level is None:
        findings.append(
            finding(filename, 1, "missing-claim-level", "no declared claim level in the taxonomy")
        )

    claim_standards = _standard_pairs(CLAIM_STANDARD_RE, text)
    report_standards = _standard_pairs(REPORT_STANDARD_RE, text)

    if level == "full" and not STANDARD_RE.search(text):
        findings.append(
            finding(filename, 1, "missing-standard", "full conformance claim names no WCAG version and level")
        )

    if claim_standards and not report_standards:
        findings.append(
            finding(
                filename,
                1,
                "missing-report-evidence",
                "claim names a standard but the report evidence section states none",
            )
        )

    if claim_standards and report_standards:
        claim_version, claim_level, _ = claim_standards[0]
        report_version, report_level, _ = report_standards[0]
        if claim_version != report_version:
            findings.append(
                finding(
                    filename,
                    1,
                    "standard-version-mismatch",
                    "claim cites WCAG %s but report evaluated WCAG %s"
                    % (claim_version, report_version),
                )
            )
        if LEVEL_RANK.get(claim_level.lower(), 0) > LEVEL_RANK.get(report_level.lower(), 0):
            findings.append(
                finding(
                    filename,
                    1,
                    "standard-level-mismatch",
                    "claim cites Level %s but report evaluated Level %s"
                    % (claim_level, report_level),
                )
            )

    if FULL_CLAIM_RE.search(text) and OPEN_BARRIER_RE.search(text) and not OPEN_ACK_RE.search(text):
        findings.append(
            finding(
                filename,
                1,
                "open-barriers-contradiction",
                "full conformance asserted while Partially Supports / Does Not Support rows are present",
            )
        )

    if FULL_CLAIM_RE.search(text) and AUTOMATED_ONLY_RE.search(text) and not AT_EVIDENCE_RE.search(text):
        findings.append(
            finding(
                filename,
                1,
                "method-insufficient-for-claim",
                "full conformance asserted on automated-only evidence with no assistive-technology testing",
            )
        )

    if CERT_CLAIM_RE.search(text) and not CERT_EVIDENCE_RE.search(text):
        findings.append(
            finding(
                filename,
                1,
                "unsupported-certification",
                "certification claim without issuer or certificate locator",
            )
        )

    if REMEDIATION_CLAIM_RE.search(text) and not RETEST_EVIDENCE_RE.search(text):
        findings.append(
            finding(
                filename,
                1,
                "remediation-unverified",
                "remediation claimed as complete without retest or independent verification evidence",
            )
        )

    if SCOPE_SURFACE_RE.search(text) and not (TESTED_SURFACE_RE.search(text) or OUTSIDE_SCOPE_RE.search(text)):
        findings.append(
            finding(
                filename,
                1,
                "unmapped-claimed-surface",
                "claimed surfaces listed without tested-scope or outside-report-scope mapping",
            )
        )

    if DATE_RE.search(text) and not STALE_MARK_RE.search(text):
        findings.append(
            finding(
                filename,
                1,
                "missing-freshness-verdict",
                "report date present but no freshness verdict (marked UNVERIFIED or STALE)",
            )
        )

    return findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0

    def audit_file(full: str) -> None:
        nonlocal files_audited
        try:
            raw = open(full, "rb").read()
        except OSError:
            findings.append(finding(full, 1, "unreadable-file", "could not read file: %s" % full))
            return
        if raw.startswith(BOM):
            findings.append(finding(full, 1, "utf8-bom", "file contains UTF-8 BOM; must be UTF-8 without BOM"))
            raw = raw[3:]
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            findings.append(finding(full, 1, "invalid-utf8", "invalid UTF-8 encoding: %s" % exc))
            return
        files_audited += 1
        findings.extend(audit_text(text, full))

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith((".md", ".txt")))
        if not names:
            findings.append(
                finding(path, 1, "no-auditable-files", "directory contains no claim documents: %s" % path)
            )
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if os.path.isfile(full):
                audit_file(full)
    else:
        if not os.path.exists(path):
            findings.append(finding(path, 1, "target-missing", "target does not exist: %s" % path))
            return findings, 0
        audit_file(path)
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = ["ACCESSIBILITY CLAIM AUDIT - audit_accessibility_claim.py", "Target: %s" % target,
             "Dry run: %s" % dry_run, ""]
    if blockers:
        lines.append("RESULT: FAIL - %d blocker(s)" % len(blockers))
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  %d. [%s] %s:%d - %s" % (number, item["check"], item["file"], item.get("line", 1), item["detail"]))
    else:
        lines.append("RESULT: PASS - no blockers found")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_accessibility_claim.py",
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
    parser = argparse.ArgumentParser(prog="audit_accessibility_claim.py")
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
