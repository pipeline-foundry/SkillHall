#!/usr/bin/env python3
"""verify_hello_contract.py -- L2 verifier-backed contract lint for hello-contract.

Validates a skill or contract markdown/JSON file for required structure:
  - non-empty scope/summary
  - explicit input/output contract
  - negative boundary "Do not use for"
  - degraded / stop condition
  - zero placeholder tokens (TBD, TODO, FIXME, XXX, PLACEHOLDER, STUB)

Python 3.10+ standard library only. UTF-8 without BOM. Zero network.

Usage:
    python verify_hello_contract.py <target> [--format {text,json}] [--dry-run]

Exit codes:
    0 PASS (no findings)
    1 FAIL / findings (fail-closed)
    2 usage error or unreadable target
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\b(?:TODO|TBD|FIXME|XXX|PLACEHOLDER|STUB)\b", re.IGNORECASE)
DONT_USE_FOR_RE = re.compile(r"do\s+not\s+use\s+for", re.IGNORECASE)
STOP_OR_DEGRADED_RE = re.compile(r"\b(?:STOP|ESCALATE|degraded|fallback|degraded-mode)\b", re.IGNORECASE)

BLOCKER = "BLOCKER"


class Finding:
    __slots__ = ("severity", "check", "message")

    def __init__(self, severity: str, check: str, message: str) -> None:
        self.severity = severity
        self.check = check
        self.message = message

    def as_dict(self) -> dict:
        return {"severity": self.severity, "check": self.check, "message": self.message}


def read_text(path: Path):
    raw = path.read_bytes()
    findings = []
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(
            Finding(
                BLOCKER,
                "encoding",
                "UTF-8 BOM present; file must be UTF-8 without BOM",
            )
        )
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(Finding(BLOCKER, "encoding", f"not valid UTF-8: {exc}"))
        text = raw.decode("utf-8", errors="replace")
    return text, findings


def parse_frontmatter(text: str):
    fm = {}
    lines = text.split("\n")
    body = text
    if lines and lines[0].strip() == "---":
        for i, line in enumerate(lines[1:], start=1):
            if line.strip() == "---":
                body = "\n".join(lines[i + 1 :])
                break
            if ":" in line and not line[:1].isspace():
                key, _, value = line.partition(":")
                fm[key.strip()] = value.strip().strip('"').strip("'")
        else:
            # frontmatter never closed; treat whole file as body
            return {}, text
    return fm, body


def headings(body: str):
    return [
        re.sub(r"^#+\s*", "", line).strip()
        for line in body.split("\n")
        if line.lstrip().startswith("#")
    ]


def check_markdown(path: Path, text: str):
    del path  # unused beyond interface symmetry with check_json
    findings = []
    fm, body = parse_frontmatter(text)

    # 1. non-empty scope/summary
    summary = (fm.get("description") or "").strip()
    if not summary:
        if not any(
            h.lower() in {"summary", "scope", "purpose", "overview"} for h in headings(body)
        ):
            findings.append(
                Finding(
                    BLOCKER,
                    "scope_summary",
                    "missing non-empty scope/summary (frontmatter description or Summary/Scope section)",
                )
            )

    # 2. explicit input/output contract
    heads = [h.lower() for h in headings(body)]
    if not any("contract" in h for h in heads):
        findings.append(
            Finding(BLOCKER, "input_output_contract", "missing explicit input/output contract section")
        )
    elif not (
        re.search(r"\binput\b", body, re.IGNORECASE)
        and re.search(r"\boutput\b", body, re.IGNORECASE)
    ):
        findings.append(
            Finding(
                BLOCKER,
                "input_output_contract",
                "contract section does not address both input and output",
            )
        )

    # 3. negative boundary
    if not DONT_USE_FOR_RE.search(text):
        findings.append(
            Finding(BLOCKER, "negative_boundary", "missing negative boundary 'Do not use for'")
        )

    # 4. degraded / stop condition
    if not STOP_OR_DEGRADED_RE.search(text):
        findings.append(
            Finding(
                BLOCKER,
                "stop_degraded",
                "missing degraded or stop condition (STOP / degraded / fallback / escalate)",
            )
        )

    # 5. zero placeholder tokens
    for match in PLACEHOLDER_RE.finditer(text):
        line_no = text[: match.start()].count("\n") + 1
        findings.append(
            Finding(
                BLOCKER,
                "placeholder_token",
                f"placeholder token '{match.group(0)}' on line {line_no}",
            )
        )

    return findings


def collect_strings(node, acc):
    if isinstance(node, str):
        acc.append(node)
    elif isinstance(node, dict):
        for value in node.values():
            collect_strings(value, acc)
    elif isinstance(node, list):
        for value in node:
            collect_strings(value, acc)
    return acc


def check_json(path: Path, text: str):
    del path  # unused beyond interface symmetry with check_markdown
    findings = []
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        findings.append(Finding(BLOCKER, "json_parse", f"invalid JSON: {exc}"))
        return findings

    blob = "\n".join(collect_strings(data, []))

    # 1. non-empty scope/summary
    summary = (data.get("description") or data.get("summary") or "").strip()
    if not summary:
        findings.append(
            Finding(
                BLOCKER,
                "scope_summary",
                "missing non-empty scope/summary (description/summary field)",
            )
        )

    # 2. explicit input/output contract
    keys = json.dumps(data).lower()
    if "contract" not in keys:
        findings.append(
            Finding(BLOCKER, "input_output_contract", "missing explicit input/output contract")
        )
    elif not ("input" in keys and "output" in keys):
        findings.append(
            Finding(
                BLOCKER,
                "input_output_contract",
                "contract does not address both input and output",
            )
        )

    # 3. negative boundary
    if not DONT_USE_FOR_RE.search(blob):
        findings.append(
            Finding(BLOCKER, "negative_boundary", "missing negative boundary 'Do not use for'")
        )

    # 4. degraded / stop condition
    if not STOP_OR_DEGRADED_RE.search(blob):
        findings.append(
            Finding(
                BLOCKER,
                "stop_degraded",
                "missing degraded or stop condition (STOP / degraded / fallback / escalate)",
            )
        )

    # 5. zero placeholder tokens
    for match in PLACEHOLDER_RE.finditer(blob):
        findings.append(
            Finding(BLOCKER, "placeholder_token", f"placeholder token '{match.group(0)}'")
        )

    return findings


def verify(target: Path, dry_run: bool):
    findings = []
    text, enc_findings = read_text(target)
    findings.extend(enc_findings)
    if target.suffix.lower() == ".json":
        findings.extend(check_json(target, text))
    else:
        findings.extend(check_markdown(target, text))
    # dry-run is read-only: it changes nothing about the validation result
    return findings


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="verify_hello_contract.py",
        description="L2 verifier-backed contract lint for hello-contract.",
    )
    parser.add_argument("target", help="Path to the skill/contract markdown or JSON file to validate.")
    parser.add_argument(
        "--format",
        choices=["text", "json"],
        default="text",
        help="Report format (default: text).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Report findings without making changes (validation is read-only).",
    )
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.is_file():
        print(f"verify_hello_contract.py: target not found: {target}", file=sys.stderr)
        return 2

    try:
        findings = verify(target, args.dry_run)
    except OSError as exc:
        print(f"verify_hello_contract.py: cannot read {target}: {exc}", file=sys.stderr)
        return 2

    result = "PASS" if not findings else "FAIL"
    exit_code = 0 if not findings else 1

    if args.format == "json":
        report = {
            "target": str(target),
            "dry_run": bool(args.dry_run),
            "result": result,
            "exit_code": exit_code,
            "findings": [f.as_dict() for f in findings],
        }
        print(json.dumps(report, indent=2))
    else:
        print(f"verify_hello_contract.py: target={target}")
        print(f"mode: {'dry-run (no mutations)' if args.dry_run else 'validate'}")
        print(f"RESULT: {result}")
        if findings:
            for finding in findings:
                print(f"  - [{finding.severity}] {finding.check}: {finding.message}")
        else:
            print("  no findings")

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
