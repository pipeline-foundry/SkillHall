#!/usr/bin/env python3
"""audit_storage_portability.py

Deterministic, standard-library-only verifier for cross-platform durable
storage and migration designs. Implements the blocker checks of
references/storage-portability-rubric.md.

Audits a storage design or migration note (Markdown or JSON) for:
  * missing per-platform storage location resolution
  * missing sandbox or permission model statement
  * missing shared record identity scheme
  * missing schema version and upgrade path
  * missing migration atomicity (temp file, rename, journal)
  * missing rollback or backup path
  * missing Unicode normalization or case-sensitivity handling
  * missing path-length or reserved-name handling
  * hardcoded POSIX or Windows absolute paths
  * path construction by string concatenation
  * Unicode normalization assumed away

CLI: python audit_storage_portability.py <note.md|dir> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage or I/O error.
Read-only: never mutates the target. --dry-run is honoured as a no-op.

Failure grounding: data written to a per-user path that a sandboxed app cannot
read, migrations that corrupt on power loss, macOS NFD versus NFC filename
mismatches, and case-insensitive collisions that silently merge two records.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

REQUIRED: List[Tuple[str, str, str]] = [
    (r"""(?i)(appdata|library/application\s+support|xdg|\$home|\.local/share|per-?platform\s+(path|location)|getPath|appDataDir)""", "missing-platform-paths", "no per-platform storage location resolution"),
    (r"""(?i)(sandbox|entitlement|permission|tcc|macos\s+sandbox|container\s+path|scoped\s+bookmark)""", "missing-sandbox-model", "no sandbox or permission model statement"),
    (r"""(?i)(record\s+id|stable\s+id|uuid|primary\s+key|identity\s+scheme)""", "missing-record-identity", "no shared record identity scheme"),
    (r"""(?i)(schema[_ ]?version|migration\s+version|user_version|pragma\s+user_version|version\s*=\s*\d+)""", "missing-schema-version", "no schema version or upgrade path"),
    (r"""(?i)(atomic|temp\s+file|rename|fsync|journal|write[- ]ahead|transaction)""", "missing-migration-atomicity", "no atomic migration (temp file, rename, journal, transaction)"),
    (r"""(?i)(rollback|backup|restore|downgrade|snapshot\s+before)""", "missing-rollback-path", "no rollback or pre-migration backup"),
    (r"""(?i)(nfc|nfd|unicode\s+normaliz|normaliz\w+\s+(the\s+)?(name|path))""", "missing-unicode-normalization", "no Unicode normalization handling"),
    (r"""(?i)(case[- ](sensitive|insensitive)|casefold|reserved\s+(name|character)|path\s+length|max_path|260)""", "missing-case-or-length-handling", "no case-sensitivity, reserved-name, or path-length handling"),
]
FORBIDDEN: List[Tuple[str, str, str]] = [
    (r"""(?i)(assume\s+(all\s+)?(platforms?|filesystems?)\s+(are\s+)?(case[- ]sensitive|case[- ]insensitive|identical))""", "parity-assumed", "filesystem parity assumed instead of handled"),
    (r"""(?i)(hardcod\w+\s+(the\s+)?(path|directory)|["']/Users/[a-z]+|["'][A-Z]:\\\\Users)""", "hardcoded-user-path", "absolute user path hardcoded"),
]
REQUIRED_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in REQUIRED]
FORBIDDEN_RES = [(re.compile(pattern), check, detail) for pattern, check, detail in FORBIDDEN]


CONCAT_PATH_RE = re.compile(r"(?i)(path\s*\+\s*[\x27\"]|[\x27\"]\s*/\s*[\x27\"]\s*\+\s*|\.\./|\.\.\\\\)")
SEPARATOR_RE = re.compile(r"(?i)(os\.path\.join|pathlib|Path\(|File\.separator|joinpath|URL\(fileURLWithPath)")
WRITE_MODE_RE = re.compile(r"(?i)(write[- ]?(only|ahead)|append\s+only|sqlite|leveldb|json\s+file|single\s+file)")


def domain_checks(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    if CONCAT_PATH_RE.search(text) and not SEPARATOR_RE.search(text):
        findings.append(
            _finding(
                "path-string-concatenation",
                "paths are built by string concatenation with literal separators instead of a path API",
                filename,
            )
        )

    if re.search(r"(?i)(rename|replace\s+the\s+file|swap)", text) and not re.search(r"(?i)(same\s+(volume|filesystem|directory)|atomic\s+rename|temp\s+file\s+in\s+the\s+same)", text):
        findings.append(
            _finding(
                "cross-device-rename-risk",
                "atomic swap is described without stating that the temp file lives on the same volume",
                filename,
            )
        )

    if WRITE_MODE_RE.search(text) and not re.search(r"(?i)(fsync|flush|durab|power[- ]?loss|crash)", text):
        findings.append(
            _finding(
                "durability-not-stated",
                "single-file durable store described with no flush or crash-durability statement",
                filename,
            )
        )

    if re.search(r"(?i)(nfc|nfd|normaliz)", text) and not re.search(r"(?i)(stor\w*\s+(the\s+)?(normalized|original)|normaliz\w+\s+(to|before|for)\s+|compar\w+\s+(use\s+)?(the\s+)?normalized|preserve\s+(the\s+)?(original|display))", text):
        findings.append(
            _finding(
                "normalization-policy-unstated",
                "Unicode normalization is mentioned but neither the stored form nor the comparison policy is stated",
                filename,
            )
        )

    return findings



def _finding(check: str, detail: str, path: str = "$") -> Dict[str, Any]:
    return {"check": check, "path": path, "detail": detail, "blocker": True}


def audit_text(text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []

    for lineno, line in enumerate(text.splitlines(), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(
                {
                    "check": "placeholder",
                    "path": filename + ":" + str(lineno),
                    "detail": "unresolved placeholder '" + hit.group(0) + "'",
                    "blocker": True,
                }
            )

    for pattern, check, detail in REQUIRED_RES:
        if not pattern.search(text):
            findings.append(_finding(check, detail, filename))

    for pattern, check, detail in FORBIDDEN_RES:
        match = pattern.search(text)
        if match:
            findings.append(_finding(check, detail + " (matched: '" + match.group(0)[:60] + "')", filename))

    findings.extend(domain_checks(text, filename))
    return findings


def read_text(path: str) -> Tuple[Optional[str], Optional[str]]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None, "could not read file: " + path
    bom = raw.startswith(b"\xef\xbb\xbf")
    try:
        text = raw.decode("utf-8-sig" if bom else "utf-8")
    except UnicodeDecodeError as exc:
        return None, "invalid UTF-8: " + str(exc)
    return text, ("bom" if bom else None)


def audit_target(path: str) -> Tuple[List[Dict[str, Any]], int]:
    findings: List[Dict[str, Any]] = []
    files_audited = 0

    if not os.path.exists(path):
        findings.append(_finding("target-missing", "target does not exist: " + path, path))
        return findings, 0

    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith((".md", ".json", ".yaml", ".yml")))
        if not names:
            findings.append(_finding("no-auditable-files", "directory contains no auditable spec files", path))
            return findings, 0
        targets = [os.path.join(path, name) for name in names]
    else:
        targets = [path]

    for full in targets:
        text, status = read_text(full)
        if text is None:
            findings.append(_finding("unreadable-file", str(status), full))
            continue
        files_audited += 1
        if status == "bom":
            findings.append(_finding("utf8-bom", "file starts with a UTF-8 byte-order mark", full))
        findings.extend(audit_text(text, full))

    return findings, files_audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    lines = ["CROSS-PLATFORM STORAGE AUDIT - audit_storage_portability.py", "Target: " + target, "Dry run: " + str(dry_run), ""]
    if blockers:
        lines.append("RESULT: FAIL - " + str(len(blockers)) + " blocker(s)")
        lines.append("")
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  " + str(number) + ". [" + item["check"] + "] " + item["path"] + " - " + item["detail"])
    else:
        lines.append("RESULT: PASS - no blockers found")
        lines.append("")
        lines.append("No blockers found. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    payload = {
        "tool": "audit_storage_portability.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_storage_portability.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_target(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
