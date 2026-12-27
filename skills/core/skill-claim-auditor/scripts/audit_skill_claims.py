#!/usr/bin/env python3
"""audit_skill_claims.py

Layer 1 static claim auditor for SkillHall skill packages.
Quality-First Methodology v2.4 — L2 Verifier-Backed.
Companion spec: references/claim-audit-rubric.md

Scans markdown/JSON skill docs for unsubstantiated claims:

  B3 - `status: VERIFIED` / "2x2 verified" badge without a sibling, SHA-pinned
       promotion-receipt.json (missing, unparseable, missing skill_md_sha256, or
       stale hash versus the current SKILL.md)
  B4 - placeholder (TBD/TODO/FIXME/LOREM) in a frontmatter/data field
  B1 - unbacked numeric benchmark/detection/speed claim without an evidence anchor
  B2 - guarantee language ("zero errors", "guaranteed", "100% safe/secure/reliable")
       without an evidence anchor

  W1 - placeholder in body prose
  I1 - vague hype/superlative without a numeric claim
  I2 - anchored benchmark/guarantee claim (contents unverified by this script)
  I3 - receipt valid and hash-matched (contents unverified by this script)

Exit 0 = PASS (no blockers); exit 1 = any BLOCKER (fail-closed).
--dry-run reports findings only and always exits 0.

Usage: python scripts/audit_skill_claims.py <target> [--format {text,json}] [--dry-run]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\b(TBD|TODO|FIXME|LOREM)\b", re.IGNORECASE)
VERIFIED_BADGE = re.compile(r"\bstatus\s*:\s*\"?VERIFIED\"?\b", re.IGNORECASE)
TWO_X_TWO = re.compile(r'"?\b2\s*x\s*2\b[-\s]*verified\b"?', re.IGNORECASE)
ANCHOR = re.compile(
    r"promotion-receipt\.json|\bsha256\b|\breceipts?\b|\bevidence\b|https?://"
    r"|/([A-Za-z0-9._-]+/)*[A-Za-z0-9._-]+",
    re.IGNORECASE,
)
CLAIM_CONTEXT = re.compile(
    r"\b(accuracy|detection|coverage|precision|recall|lift|speed|faster|slower|secure|"
    r"safety|error|bug|vulnerab|failure rate|success rate|reduction|improvement)\b",
    re.IGNORECASE,
)
NUMERIC_CLAIM = re.compile(
    r"\d+(?:\.\d+)?\s*(%|percent|x|times|fold)"
    r"|(?:\+|-)?\d+(?:\.\d+)?\s*%\s*(lift|reduction|improvement|faster)",
    re.IGNORECASE,
)
GUARANTEE = re.compile(
    r"\b(zero\s+errors|guaranteed|guarantees\s+zero|100%\s*(safe|secure|reliable|accurate))\b",
    re.IGNORECASE,
)
VAGUE_SUPERLATIVE = re.compile(
    r"\b(comprehensive|best.in.class|revolutionary|industry.leading|flawless|"
    r"battle.tested|all.encompassing|foolproof)\b",
    re.IGNORECASE,
)
SCAN_EXTENSIONS = {".md", ".markdown", ".json"}
MAX_FILE_BYTES = 2_000_000


def finding(fpath, line_no, severity, code, message):
    return {"file": str(fpath), "line": int(line_no), "severity": severity, "code": code, "message": message}


def fence_ranges(lines):
    """Return (start, end) line ranges of fenced code blocks (out of script scope)."""
    ranges = []
    inside = False
    start = None
    for i, line in enumerate(lines):
        if line.lstrip().startswith("```"):
            if not inside:
                inside = True
                start = i
            else:
                ranges.append((start, i))
                inside = False
                start = None
    if inside:
        ranges.append((start, len(lines) - 1))
    return ranges


def in_ranges(line_no, ranges):
    return any(start <= line_no <= end for start, end in ranges)


def frontmatter_lines(lines):
    if not lines or lines[0].strip() != "---":
        return set()
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return set(range(1, i))
    return set()


def anchor_near(lines, i, fence):
    for j in (i - 1, i, i + 1):
        if 0 <= j < len(lines) and not in_ranges(j, fence):
            if ANCHOR.search(lines[j]):
                return True
    return False


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        # Defensive: never crash the audit on an unreadable file; caller emits a blocker.
        return None


def scan_document(path, lines, is_json, badge_locations, findings):
    fence = fence_ranges(lines)
    fm = frontmatter_lines(lines) if not is_json else None
    for i, line in enumerate(lines):
        if in_ranges(i, fence):
            continue
        line_no = i + 1
        in_front = bool(is_json) or i in fm
        if PLACEHOLDER.search(line):
            word = PLACEHOLDER.search(line).group(0).upper()
            if in_front:
                findings.append(finding(path, line_no, "BLOCKER", "B4",
                                        "placeholder `%s` in frontmatter/data field" % word))
            else:
                findings.append(finding(path, line_no, "WARNING", "W1",
                                        "placeholder `%s` in body prose" % word))
        if VERIFIED_BADGE.search(line) or TWO_X_TWO.search(line):
            badge_locations.append((path, line_no, line.strip()))
        if NUMERIC_CLAIM.search(line) and CLAIM_CONTEXT.search(line):
            if not anchor_near(lines, i, fence):
                findings.append(finding(path, line_no, "BLOCKER", "B1",
                                        "unbacked numeric benchmark/accuracy/detection/speed claim without an evidence anchor"))
            else:
                findings.append(finding(path, line_no, "INFO", "I2",
                                        "anchored benchmark/guarantee claim; receipt contents unverified by this script"))
        elif GUARANTEE.search(line):
            if not anchor_near(lines, i, fence):
                findings.append(finding(path, line_no, "BLOCKER", "B2",
                                        "guarantee language without an evidence anchor"))
            else:
                findings.append(finding(path, line_no, "INFO", "I2",
                                        "anchored benchmark/guarantee claim; receipt contents unverified by this script"))
        elif VAGUE_SUPERLATIVE.search(line) and not NUMERIC_CLAIM.search(line):
            findings.append(finding(path, line_no, "INFO", "I1",
                                    "vague hype/superlative without a numeric claim"))


def validate_receipt(receipt_path, manifest):
    if not receipt_path.exists():
        return False, "promotion-receipt.json missing"
    try:
        data = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        # Defensive: a malformed receipt cannot substantiate any badge.
        return False, "promotion-receipt.json unparseable"
    if not isinstance(data, dict):
        return False, "promotion-receipt.json is not a JSON object"
    pinned = data.get("skill_md_sha256")
    if not isinstance(pinned, str) or not pinned.strip():
        return False, "promotion-receipt.json lacks skill_md_sha256"
    if manifest is None or not manifest.exists():
        return False, "no current SKILL.md to hash against"
    actual = hashlib.sha256(manifest.read_bytes()).hexdigest()
    if pinned.strip().lower() != actual.lower():
        return False, "stale receipt (STALE_RECEIPT_SHA): pinned %s... != current SKILL.md SHA-256 %s..." % (pinned.strip()[:12], actual[:12])
    return True, "ok"


def locate_files(target):
    if target.is_dir():
        files = []
        for p in sorted(target.rglob("*")):
            if not p.is_file():
                continue
            if p.suffix.lower() not in SCAN_EXTENSIONS:
                continue
            rel = p.relative_to(target).parts
            if "fixtures" in rel or "references" in rel:
                # Companion evidence reviewed by the human auditor per the rubric;
                # the script targets SKILL.md/README.md and loose package docs.
                continue
            if p.stat().st_size > MAX_FILE_BYTES:
                continue
            files.append(p)
        return files, target
    if target.is_file() and target.suffix.lower() in SCAN_EXTENSIONS:
        return [target], target.parent
    return [], target.parent


def locate_manifest(scan_root, target):
    sk = scan_root / "SKILL.md"
    if sk.exists():
        return sk
    if target.is_file() and target.suffix.lower() in {".md", ".markdown"}:
        return target
    return None


def rel_path(path):
    try:
        return path.relative_to(Path.cwd())
    except ValueError:
        return path


def render_text(report):
    out = ["Claim Audit Report — %s" % report["target"],
           "dry-run: %s" % report["dry_run"],
           ""]
    if not report["findings"]:
        out.append("No findings.")
    else:
        for f in report["findings"]:
            out.append("%s:%d %s %s: %s" % (rel_path(Path(f["file"])), f["line"], f["severity"], f["code"], f["message"]))
    out.append("")
    c = report["counts"]
    out.append("Summary: %d findings (%d blockers, %d warnings, %d info)" % (c["findings"], c["blockers"], c["warnings"], c["info"]))
    out.append("Verdict: %s — exit %d (fail-closed)" % (report["verdict"], report["exit_code"]))
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="audit_skill_claims.py",
        description="Layer 1 static claim auditor (Quality-First Methodology v2.4, L2 Verifier-Backed).",
    )
    parser.add_argument("target", help="SKILL.md file or skill directory to audit")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true", help="report findings only; always exit 0")
    args = parser.parse_args(argv)

    target = Path(args.target)
    files, scan_root = locate_files(target)
    findings = []
    badge_locations = []
    for p in files:
        text = read_text(p)
        if text is None:
            findings.append(finding(p, 0, "BLOCKER", "UNREADABLE", "cannot read %s as UTF-8" % p))
            continue
        scan_document(p, text.splitlines(), p.suffix.lower() == ".json", badge_locations, findings)

    manifest = locate_manifest(scan_root, target)
    receipt_path = scan_root / "promotion-receipt.json"
    if badge_locations:
        ok, reason = validate_receipt(receipt_path, manifest)
        receipt_hint = ""
        try:
            receipt_hint = " (expected at %s)" % rel_path(receipt_path)
        except ValueError:
            receipt_hint = ""
        for path, line_no, _ in badge_locations:
            if ok:
                findings.append(finding(path, line_no, "INFO", "I3",
                                        "verified badge with valid, hash-matched promotion-receipt.json; contents unverified by this script"))
            else:
                findings.append(finding(path, line_no, "BLOCKER", "B3",
                                        "verified badge without a valid promotion-receipt.json (%s)%s" % (reason, receipt_hint)))

    blockers = sum(1 for f in findings if f["severity"] == "BLOCKER")
    warnings = sum(1 for f in findings if f["severity"] == "WARNING")
    info = sum(1 for f in findings if f["severity"] == "INFO")
    verdict = "BLOCKED" if blockers else "PASS"
    exit_code = 0 if args.dry_run or verdict == "PASS" else 1

    report = {
        "target": str(target),
        "dry_run": args.dry_run,
        "findings": findings,
        "counts": {"findings": len(findings), "blockers": blockers, "warnings": warnings, "info": info},
        "verdict": verdict,
        "exit_code": exit_code,
    }
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print(render_text(report))
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
