#!/usr/bin/env python3
"""review_dependency_provenance.py

DEPENDENCY PROVENANCE REVIEW verifier.

Deterministic, standard-library-only verifier. Implements the blocker
checks of the companion rubric. Audits a target file or a directory of
Markdown/JSON/YAML/text artifacts.

Audits a dependency-provenance record for:
  * floating/unpinned version specimens (ranges, latest, branch refs)
  * missing lockfile integrity checksum or exact pin
  * mutable git dependency references
  * unreviewed install-script execution risk
  * unexplained publisher/repository changes
  * missing registry/repository origin or attestation evidence
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)

CLI: python review_dependency_provenance.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. Python 3.10+, stdlib only, no network.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(TBD|TODO|FIXME|XXX|PLACEHOLDER)\b")
AUDIT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".txt", ".toml"}
TOOL_NAME = "review_dependency_provenance.py"
TOOL_LABEL = "DEPENDENCY PROVENANCE REVIEW"

REQUIRED_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)(version\\s*[:=]\\s*\\d+\\.\\d+\\.\\d+|==\\s*\\d+\\.\\d+\\.\\d+|@\\d+\\.\\d+\\.\\d+)", "missing-exact-pin", "no exact pinned version (x.y.z) recorded"),
    ("(?i)lockfile", "missing-lockfile", "no lockfile recorded"),
    ("(?i)(integrity (hash|checksum|digest)|sha256|checksum[^\\n]{0,30}enforced|digest[^\\n]{0,30}enforced)", "missing-integrity-checksum", "no lockfile integrity checksum/digest recorded"),
    ("(?i)(registry|repository)\\s*[:=]", "missing-origin", "no registry/repository origin recorded"),
    ("(?i)(publisher|maintainer|signing identity)", "missing-publisher-evidence", "no publisher/maintainer/signing identity recorded"),
    ("(?i)(attestation|signed release|signature)", "missing-attestation", "no release attestation or signature evidence recorded"),
]
FORBIDDEN_LINE_CHECKS: List[Tuple[str, str, str]] = [
    ("(?i)(version|dependency|depends?|spec)\\s*[:=][^\\n]{0,50}([\\^~]\\d|>=?\\s*\\d|latest|\\*\\s*$|\\bmain\\b|\\bmaster\\b)", "floating-version-spec", "floating/unpinned version specimen (range, latest, wildcard, or branch)"),
    ("(?i)(no lockfile|lockfile (is )?(missing|absent)|without a lockfile)", "missing-lockfile-stated", "record states there is no lockfile"),
    ("(?i)(git\\+|github\\.com[:/])[^\\n]{0,90}@(main|master|latest)\\b", "mutable-git-reference", "mutable branch git dependency reference"),
    ("(?i)(postinstall|preinstall|install script)[^\\n]{0,100}(remote|download|curl|shell|execute|runs?)\\b", "install-script-risk", "install script appears to fetch or execute code at install time"),
]
REQUIRED_RES = [(re.compile(p), c, d) for p, c, d in REQUIRED_CHECKS]
FORBIDDEN_RES = [(re.compile(p), c, d) for p, c, d in FORBIDDEN_LINE_CHECKS]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "blocker": blocker, "severity": "BLOCKER" if blocker else "WARN"}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")
    for lineno, line in enumerate(lines, 1):
        m = PLACEHOLDER_RE.search(line)
        if m:
            findings.append(_finding(filename, lineno, "placeholder",
                                     "unresolved placeholder '" + m.group(0) + "'"))
        for pattern, check, detail in FORBIDDEN_RES:
            if pattern.search(line):
                findings.append(_finding(filename, lineno, check, detail))
    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail))
    for lineno, line in enumerate(lines, 1):
        low = line.lower()
        if re.search(r"(?i)\b(publisher|maintainer|repository|signing)\b[^\n]{0,40}\b(changed|moved|transferred)\b", line):
            if not any(w in low for w in ("attestation", "confirmed", "evidence", "verified", "explained")):
                findings.append(_finding(filename, lineno, "unexplained-provenance-change",
                                         "publisher/repository/signing change without confirming evidence on the line"))

    return findings


def audit_file(path: Path) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    try:
        raw = path.read_bytes()
    except OSError:
        findings.append(_finding(str(path), 1, "unreadable-file",
                                 "could not read file: " + str(path)))
        return findings, 0
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(_finding(str(path), 1, "utf-8-bom",
                                 "file contains UTF-8 BOM; must be UTF-8 without BOM"))
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(_finding(str(path), 1, "invalid-utf8",
                                 "invalid UTF-8: " + str(exc)))
        return findings, 0
    findings.extend(audit_text(text, str(path)))
    return findings, 1


def audit_path(target: str) -> Tuple[List[Dict], int]:
    p = Path(target)
    findings: List[Dict] = []
    files_audited = 0
    if p.is_dir():
        names = sorted(f for f in p.iterdir()
                       if f.is_file() and f.suffix.lower() in AUDIT_SUFFIXES)
        if not names:
            findings.append(_finding(str(p), 1, "no-auditable-files",
                                     "directory contains no auditable files: " + str(p)))
            return findings, 0
        for f in names:
            fs, a = audit_file(f)
            findings.extend(fs)
            files_audited += a
    elif p.is_file():
        findings, files_audited = audit_file(p)
    else:
        findings.append(_finding(str(p), 1, "target-missing",
                                 "target does not exist: " + str(p)))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    lines = [
        TOOL_LABEL + " — " + TOOL_NAME,
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL — " + str(len(blockers)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS — no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + finding["check"] + "] "
                         + finding["file"] + ":" + str(finding.get("line", 1))
                         + " — " + finding["detail"])
    else:
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f.get("blocker")]
    payload = {
        "tool": TOOL_NAME,
        "target": str(Path(target).absolute()),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog=TOOL_NAME)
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
