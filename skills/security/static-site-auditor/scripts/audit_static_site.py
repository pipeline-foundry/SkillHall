#!/usr/bin/env python3
"""audit_static_site.py

Deterministic, stdlib-only verifier for static-site security artifacts.
Implements the BLOCKER and WARN checks of references/static-site-rubric.md:
UTF-8 BOM, unresolved placeholders, unsafe inline scripts/handlers, dangerous
HTML/JS sinks, unpinned external CDN loads without SRI, missing CSP, root-
absolute path leaks, Zip Slip extraction, and missing dual-hash SHA-256.

CLI: python audit_static_site.py <target> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error. Read-only; Python 3.10+, no network.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
SINK_RE = re.compile(
    r"(?i)(\.innerHTML\s*=|\.outerHTML\s*=|\bdocument\.write\s*\(|"
    r"\binsertAdjacentHTML\s*\(|\beval\s*\(|\bnew\s+Function\s*\()"
)
INLINE_HANDLER_RE = re.compile(r"(?i)<[a-z][^>]*\bon[a-z]{2,}\s*=")
JS_URL_RE = re.compile(r"(?i)(?:href|src|action)\s*=\s*[\"']\s*javascript:")
REMOTE_ASSET_RE = re.compile(
    r"(?i)(?:src|href)\s*=\s*[\"'](https?://[^\"']+)[\"']|"
    r"@import\s+url\(['\"]?(https?://[^)'\"]+)"
)
SRI_RE = re.compile(r"(?i)\bintegrity\s*=\s*[\"']sha(?:256|384|512)-")
FLOATING_RE = re.compile(r"(?i)(@latest|/latest/|@\*|unpinned)")
CSP_RE = re.compile(r"(?i)<meta\s+http-equiv=[\"']content-security-policy[\"']|content-security-policy\s*:")
ROOT_ABS_RE = re.compile(
    r"(?i)(?:src|href)\s*=\s*[\"']/(?:assets|api|static|js|css)/|"
    r"url\(['\"]?/(?:assets|static)/"
)
SCRIPT_TAG_RE = re.compile(r"(?is)<script\b([^>]*)>(.*?)</script\s*>")
EXTRACT_RE = re.compile(r"(?i)\b(extractall|extract)\s*\(")
CONTAINMENT_RE = re.compile(r"(?i)(commonpath|realpath|\bresolve\b|is_relative_to|normpath|startswith\()")
ARCHIVE_RE = re.compile(r"(?i)(\.zip|\.tar\.gz|\.tgz|\.tar)")
DOWNLOAD_RE = re.compile(r"(?i)(download|urlretrieve|urlopen|fetch\(|requests\.get|wget|curl)")
AUDITABLE_EXT = (".html", ".htm", ".js", ".css", ".json", ".md", ".py")


def finding(filename: str, line: int, check: str, detail: str,
            severity: str = "BLOCKER") -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": severity,
        "blocker": severity == "BLOCKER",
    }


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    lines = text.split("\n")
    ext = os.path.splitext(filename)[1].lower()

    for lineno, line in enumerate(lines, 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(finding(filename, lineno, "placeholder",
                                    f"unresolved placeholder '{placeholder.group(0)}'"))
        if SINK_RE.search(line):
            findings.append(finding(filename, lineno, "dangerous-html-sink",
                                    "unsafe DOM/script sink without safe text rendering"))
        if INLINE_HANDLER_RE.search(line):
            findings.append(finding(filename, lineno, "unsafe-inline-handler",
                                    "inline HTML event handler violates script-src policy"))
        if JS_URL_RE.search(line):
            findings.append(finding(filename, lineno, "javascript-url",
                                    "javascript: URL in href/src/action"))
        for match in REMOTE_ASSET_RE.finditer(line):
            url = match.group(1) or match.group(2) or ""
            if not SRI_RE.search(line):
                findings.append(finding(filename, lineno, "external-cdn-no-sri",
                                        f"external asset '{url}' loaded without SRI hash"))
            if FLOATING_RE.search(url):
                findings.append(finding(filename, lineno, "unpinned-cdn-version",
                                        f"floating CDN version in '{url}'"))
        if ROOT_ABS_RE.search(line):
            findings.append(finding(filename, lineno, "root-absolute-path",
                                    "root-absolute path leaks under subpath hosting", "WARN"))

    if ext in (".html", ".htm") and not CSP_RE.search(text):
        findings.append(finding(filename, 1, "missing-csp",
                                "HTML has no Content-Security-Policy meta or header declaration"))

    for match in SCRIPT_TAG_RE.finditer(text):
        attrs, body = match.group(1), match.group(2).strip()
        if "src=" in attrs.lower() or not body:
            continue
        if re.search(r'(?i)type\s*=\s*["\']application/(?:ld\+json|json)', attrs):
            continue
        lineno = text[:match.start()].count("\n") + 1
        if re.search(r"[;=()]|document\.|window\.", body):
            findings.append(finding(filename, lineno, "unsafe-inline-script",
                                    "inline executable script body outside CSP allowlist"))

    if EXTRACT_RE.search(text) and not CONTAINMENT_RE.search(text):
        lineno = next((i for i, line in enumerate(lines, 1) if EXTRACT_RE.search(line)), 1)
        findings.append(finding(filename, lineno, "zip-slip",
                                "archive extraction without destination containment checks"))

    if ARCHIVE_RE.search(text) and DOWNLOAD_RE.search(text):
        if len(re.findall(r"(?i)sha256", text)) < 2:
            findings.append(finding(filename, 1, "missing-dual-sha256",
                                    "archive download without dual SHA-256 digest verification"))
    return findings


def read_text(path: str) -> Optional[Tuple[bytes, str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
        return raw, raw.decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files: List[str] = []
    if os.path.isdir(path):
        files = [os.path.join(path, name) for name in sorted(os.listdir(path))
                 if name.lower().endswith(AUDITABLE_EXT) and os.path.isfile(os.path.join(path, name))]
        if not files:
            return [finding(path, 1, "no-auditable-files",
                            "directory contains no auditable static-site files")], 0
    else:
        if not os.path.exists(path):
            return [finding(path, 1, "target-missing", f"target does not exist: {path}")], 0
        files = [path]

    count = 0
    for full in files:
        payload = read_text(full)
        if payload is None:
            findings.append(finding(full, 1, "unreadable-file", f"could not read UTF-8 file: {full}"))
            continue
        count += 1
        raw, text = payload
        if raw.startswith(b"\xef\xbb\xbf"):
            findings.append(finding(full, 1, "utf8-bom", "file starts with UTF-8 BOM (EF BB BF)"))
        findings.extend(audit_text(text, full))
    return findings, count


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisories = [f for f in findings if not f["blocker"]]
    lines = ["STATIC SITE AUDIT — audit_static_site.py",
             f"Target: {target}", f"Dry run: {dry_run}", ""]
    lines.append(f"RESULT: FAIL — {len(blockers)} blocker(s)" if blockers
                 else "RESULT: PASS — no blockers found")
    lines.append("")
    for label, items in (("Blockers", blockers), ("Advisories", advisories)):
        if items:
            lines.append(f"{label}:")
            for n, item in enumerate(items, 1):
                lines.append(f"  {n}. [{item['check']}] {item['file']}:{item['line']} — {item['detail']}")
            lines.append("")
    if not blockers:
        lines.append("No blockers found. PASS.")
    return "\n".join(lines) + "\n"


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    return json.dumps({
        "tool": "audit_static_site.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_static_site.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    findings, count = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, count))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
