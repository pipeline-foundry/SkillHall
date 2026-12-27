#!/usr/bin/env python3
"""audit_radar_evidence.py

Deterministic, standard-library-only verifier for technology-radar evidence
audit reports (Markdown). Implements the BLOCKER checks of
references/tech-radar-evidence-rubric.md.

Audits a report (Markdown file or directory of Markdown files) for:

  * missing ring policy baseline or freshness window numbers
  * missing portfolio finding summary
  * unknown ring, unknown finding tag, or unknown recommended action
  * evidence rows with no parseable evidence date and no missing-source tag
  * freshness findings with no recommended action
  * unresolved placeholders (TBD / TODO / FIXME)
  * UTF-8 BOM (fail-closed on deliverable hygiene)

CLI: python audit_radar_evidence.py <target> [--format {text,json}] [--dry-run]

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

BOM = b"\xef\xbb\xbf"

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme)\b")

KNOWN_RINGS = ("adopt", "trial", "assess", "hold")
KNOWN_FINDINGS = (
    "STALE_TRIAL",
    "STALE_HOLD_CANDIDATE",
    "STALE_DECISION_SYNC",
    "RING_OVERREACH",
    "POLICY_REALITY_GAP",
    "EVIDENCE_MISSING",
)
STALE_FINDINGS = ("STALE_TRIAL", "STALE_HOLD_CANDIDATE", "STALE_DECISION_SYNC")
KNOWN_ACTIONS = (
    "KEEP",
    "REFRESH_EVIDENCE",
    "MOVE_TO_TRIAL",
    "MOVE_TO_HOLD_REVIEW",
    "ESCALATE_GOVERNANCE_GAP",
    "SYNC_TO_ADR",
)
SOURCE_MISSING_TAGS = ("[SOURCE-MISSING]", "[UNRESOLVED]")

BRACKET_TAG_RE = re.compile(r"\[([A-Z][A-Z0-9_-]{2,})\]")
BACKTICK_TAG_RE = re.compile(r"`([A-Z][A-Z0-9_-]{2,})`")
BARE_TAG_RE = re.compile(r"\b([A-Z][A-Z0-9]*_[A-Z0-9_]+)\b")
KNOWN_STATUS_TAGS = frozenset((
    "SOURCE-MISSING",
    "UNRESOLVED",
    "VERIFIED",
    "ASSUMED",
    "ASSUMED-RUBRIC",
    "NONE",
))


def tag_candidates(line):
    """Collect tag-shaped tokens: bracketed, backticked, or underscore-bearing."""
    seen = []
    for regex in (BRACKET_TAG_RE, BACKTICK_TAG_RE, BARE_TAG_RE):
        for match in regex.findall(line):
            if match not in seen:
                seen.append(match)
    return seen

POLICY_RE = re.compile(r"(?i)(ring\s+policy|freshness\s+window|policy\s+baseline)")
WINDOW_RE = re.compile(r"(?i)\b\d{1,3}\s*months?\b")
SUMMARY_RE = re.compile(r"(?i)(portfolio\s+summary|summary\s+counts)")
SUMMARY_COUNT_RE = re.compile(r"([A-Z][A-Z_]{4,})\s*=\s*(\d+)")
DATE_RE = re.compile(r"\b(\d{4}-\d{2}-\d{2})\b")


def finding(filename, line, check, detail):
    return {"file": filename, "line": line, "check": check,
            "detail": detail, "blocker": True}


def unknown_ring_lines(text):
    """Locate ring labels that are not Adopt/Trial/Assess/Hold."""
    hits = []
    for lineno, line in enumerate(text.split("\n"), 1):
        if "|" not in line:
            continue
        cells = [cell.strip().lower() for cell in line.strip().strip("|").split("|")]
        if not cells or cells[0] in ("technology", "entry", "") or set(cells[0]) <= set("-: "):
            continue
        for cell in cells[1:4]:
            word = cell.split()[0] if cell.split() else ""
            if word in ("ring", "status") or not word.isalpha():
                continue
            if word not in KNOWN_RINGS and len(word) > 3:
                hits.append((lineno, cell))
                break
    return hits


def audit_text(text, filename, had_bom):
    findings = []

    if had_bom:
        findings.append(finding(filename, 1, "utf8-bom",
                                "file starts with a UTF-8 BOM; deliverable must be UTF-8 without BOM"))

    for lineno, line in enumerate(text.split("\n"), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(finding(filename, lineno, "placeholder",
                                    "unresolved placeholder '%s'" % hit.group(0)))

    if not POLICY_RE.search(text):
        findings.append(finding(filename, 1, "missing-policy-baseline",
                                "no ring policy baseline or freshness window statement"))
    elif not WINDOW_RE.search(text):
        findings.append(finding(filename, 1, "missing-freshness-window",
                                "policy mentioned but no numeric freshness window in months"))

    summary_match = SUMMARY_RE.search(text)
    if not summary_match:
        findings.append(finding(filename, 1, "missing-portfolio-summary",
                                "no portfolio finding summary block"))
    else:
        tail = text[summary_match.start():]
        counts = dict((name, int(num)) for name, num in SUMMARY_COUNT_RE.findall(tail))
        for tag in KNOWN_FINDINGS:
            present = re.search(r"\b" + tag + r"\b", text)
            if present and tag not in counts:
                findings.append(finding(filename, 1, "summary-count-missing",
                                        "finding %s appears in entries but has no portfolio count" % tag))
        if not counts:
            findings.append(finding(filename, 1, "summary-count-missing",
                                    "portfolio summary contains no TAG=count pairs"))

    for lineno, cell in unknown_ring_lines(text):
        findings.append(finding(filename, lineno, "unknown-ring",
                                "ring %r is outside Adopt/Trial/Assess/Hold" % cell))

    for lineno, line in enumerate(text.split("\n"), 1):
        for word in tag_candidates(line):
            if word in KNOWN_FINDINGS or word in KNOWN_ACTIONS or word in KNOWN_STATUS_TAGS:
                continue
            findings.append(finding(filename, lineno, "unknown-finding-tag",
                                    "unrecognised tag %r" % word))

    for line_no, line in enumerate(text.split("\n"), 1):
        if not line.strip().startswith("|"):
            continue
        if not any(tag in line for tag in STALE_FINDINGS):
            continue
        if not any(action in line.upper() for action in KNOWN_ACTIONS):
            findings.append(finding(filename, line_no, "stale-without-action",
                                    "stale finding row names no recommended action"))

    for line_no, line in enumerate(text.split("\n"), 1):
        if not line.strip().startswith("|"):
            continue
        if not any(ring in line.lower() for ring in KNOWN_RINGS):
            continue
        if DATE_RE.search(line):
            continue
        if any(tag in line for tag in SOURCE_MISSING_TAGS):
            continue
        findings.append(finding(filename, line_no, "evidence-date-missing",
                                "entry row has no parseable evidence date and no [SOURCE-MISSING] tag"))

    return findings


def read_text(path):
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, False
    had_bom = raw.startswith(BOM)
    if had_bom:
        raw = raw[len(BOM):]
    try:
        return raw.decode("utf-8"), had_bom
    except UnicodeDecodeError:
        return None, had_bom


def audit_path(path):
    findings = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(finding(path, 1, "no-auditable-files",
                                    "directory contains no Markdown report files: %s" % path))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, had_bom = read_text(full)
            if text is None:
                findings.append(finding(full, 1, "unreadable-file",
                                        "could not read file as UTF-8: %s" % full))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full, had_bom))
        return findings, files_audited

    if not os.path.exists(path):
        findings.append(finding(path, 1, "target-missing", "target does not exist: %s" % path))
        return findings, 0
    text, had_bom = read_text(path)
    if text is None:
        findings.append(finding(path, 1, "unreadable-file",
                                "could not read file as UTF-8: %s" % path))
        return findings, 0
    return audit_text(text, path, had_bom), 1


def render_text(findings, target, dry_run):
    blockers = [f for f in findings if f.get("blocker")]
    lines = ["RADAR EVIDENCE AUDIT - audit_radar_evidence.py",
             "Target: %s" % target,
             "Dry run: %s" % dry_run,
             ""]
    if blockers:
        lines.append("RESULT: FAIL - %d blocker(s)" % len(blockers))
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  %d. [%s] %s:%s - %s" % (
                number, item["check"], item["file"], item.get("line", 1), item["detail"]))
    else:
        lines.append("RESULT: PASS - no blockers found")
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings, target, dry_run, files_audited):
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": "audit_radar_evidence.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": blockers,
        "blocker_count": len(blockers),
        "files_audited": files_audited,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="audit_radar_evidence.py")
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
