#!/usr/bin/env python3
"""audit_pattern_benchmark.py

Deterministic, standard-library-only verifier for interaction-pattern
benchmark deliverables. Implements the blocker checks of
references/interaction-benchmark-rubric.md.

Audits a benchmark report (Markdown file or a directory of Markdown files) for:

  * missing canonical task script
  * missing per-product evidence coverage labels
  * missing comparison-matrix dimensions
  * missing archetype / tradeoff synthesis
  * missing recommendation tied to product constraints
  * untagged unverified claims when evidence is partial or missing
  * a sample below three evidenced products without LIMITED_SAMPLE_BENCHMARK
  * majority-mandate reasoning and unsupported negative keyboard claims
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 BOM

CLI: python audit_pattern_benchmark.py <target.md> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is a no-op because the audit
never writes. Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
COVERAGE_RE = re.compile(r"\bEVIDENCE_(?:COMPLETE|PARTIAL|MISSING)\b")
UNVERIFIED_TAG_RE = re.compile(r"\[UNVERIFIED\]|NOT_OBSERVED")
CANONICAL_TASK_RE = re.compile(r"(?i)(canonical\s+task|task\s+script)")
ARCHETYPE_RE = re.compile(r"(?i)(archetype|friction[- ]before|recovery[- ]after)")
RECOMMENDATION_RE = re.compile(r"(?i)(recommend(?:ed|ation)?|proposed\s+option|design\s+option)")
LIMITED_SAMPLE_RE = re.compile(r"\bLIMITED_SAMPLE_BENCHMARK\b")
MAJORITY_MANDATE_RE = re.compile(
    r"(?i)(industry\s+standard|everyone\s+else\s+does|(the\s+)?majority\s+(of\s+)?"
    r"(the\s+)?(industry|market|products)\s+(uses|does|shows)|so\s+we\s+must\s+(adopt|copy))"
)
KEYBOARD_NEGATIVE_RE = re.compile(
    r"(?i)((?:do|does|did)\s+not\s+support\s+keyboard|no\s+keyboard\s+support"
    r"|keyboard\s+(?:navigation\s+)?(?:is\s+)?unsupported)"
)
ASSUMPTION_WORD_RE = re.compile(r"(?i)\bassum(e|ed|ption)\b")

DIMENSIONS: List[Tuple[str, re.Pattern]] = [
    ("steps", re.compile(r"(?i)\b(step\s*count|steps?|clicks?|keystrokes?)\b")),
    ("feedback", re.compile(r"(?i)(active[- ]state\s+feedback|state\s+feedback|feedback)")),
    ("prevention", re.compile(r"(?i)(error\s+prevention|prevention|confirm|guardrail)")),
    ("recovery", re.compile(r"(?i)(recovery|undo|restore|reversible)")),
    ("disclosure", re.compile(r"(?i)(progressive\s+disclosure|disclosure)")),
]

MIN_EVIDENCED_PRODUCTS = 3
MIN_DIMENSIONS = 3


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "blocker": blocker,
        "severity": "BLOCKER" if blocker else "WARN",
    }


def _line_of(pattern: re.Pattern, text: str) -> int:
    for lineno, line in enumerate(text.split("\n"), 1):
        if pattern.search(line):
            return lineno
    return 1


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    for lineno, line in enumerate(text.split("\n"), 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(
                _finding(
                    filename,
                    lineno,
                    "placeholder",
                    "unresolved placeholder '" + placeholder.group(0) + "'",
                )
            )

    if not CANONICAL_TASK_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-canonical-task", "no canonical task script defined for the compared products")
        )

    coverage_labels = COVERAGE_RE.findall(text)
    if not coverage_labels:
        findings.append(
            _finding(
                filename,
                1,
                "missing-evidence-coverage",
                "no EVIDENCE_COMPLETE / EVIDENCE_PARTIAL / EVIDENCE_MISSING label per product",
            )
        )
    elif len(coverage_labels) < MIN_EVIDENCED_PRODUCTS and not LIMITED_SAMPLE_RE.search(text):
        findings.append(
            _finding(
                filename,
                _line_of(COVERAGE_RE, text),
                "undeclared-limited-sample",
                "only " + str(len(coverage_labels)) + " coverage label(s); declare LIMITED_SAMPLE_BENCHMARK below "
                + str(MIN_EVIDENCED_PRODUCTS) + " products",
            )
        )

    present = [name for name, pattern in DIMENSIONS if pattern.search(text)]
    if len(present) < MIN_DIMENSIONS:
        findings.append(
            _finding(
                filename,
                1,
                "missing-comparison-matrix",
                "comparison matrix covers " + str(len(present)) + " of " + str(len(DIMENSIONS))
                + " dimensions (steps, feedback, prevention, recovery, disclosure); at least "
                + str(MIN_DIMENSIONS) + " required",
            )
        )

    if not ARCHETYPE_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-archetype-tradeoff", "no mechanism archetype or tradeoff statement")
        )

    if not RECOMMENDATION_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-recommendation", "no recommendation tied to our product constraints")
        )

    partial = re.search(r"\bEVIDENCE_(?:PARTIAL|MISSING)\b", text)
    if partial and not UNVERIFIED_TAG_RE.search(text):
        findings.append(
            _finding(
                filename,
                _line_of(re.compile(r"\bEVIDENCE_(?:PARTIAL|MISSING)\b"), text),
                "untagged-unverified-claim",
                "partial or missing evidence is reported without [UNVERIFIED] or NOT_OBSERVED tagging",
            )
        )

    mandate = MAJORITY_MANDATE_RE.search(text)
    if mandate:
        findings.append(
            _finding(
                filename,
                _line_of(MAJORITY_MANDATE_RE, text),
                "majority-mandate",
                "majority-wins adoption reasoning '" + mandate.group(0) + "' is not evidence for our constraints",
            )
        )

    negative = KEYBOARD_NEGATIVE_RE.search(text)
    if negative:
        findings.append(
            _finding(
                filename,
                _line_of(KEYBOARD_NEGATIVE_RE, text),
                "unsupported-negative-claim",
                "absence of a captured focus cue does not prove '" + negative.group(0) + "'",
            )
        )

    if ASSUMPTION_WORD_RE.search(text) and "[ASSUMED]" not in text:
        findings.append(
            _finding(
                filename,
                _line_of(ASSUMPTION_WORD_RE, text),
                "untagged-assumption",
                "assumption stated without the [ASSUMED] tag",
                blocker=False,
            )
        )

    return findings


def load_text(path: Path) -> Tuple[Optional[str], Optional[str]]:
    try:
        raw = path.read_bytes()
    except OSError:
        return None, "unreadable-file"
    if raw.startswith(b"\xef\xbb\xbf"):
        return None, "utf8-bom"
    try:
        return raw.decode("utf-8"), None
    except UnicodeDecodeError:
        return None, "invalid-utf8"


def audit_path(target: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    root = Path(target)
    if not root.exists():
        findings.append(_finding(target, 1, "target-missing", "target does not exist: " + target))
        return findings, 0

    if root.is_dir():
        names = sorted(item for item in root.iterdir() if item.is_file() and item.suffix.lower() == ".md")
        if not names:
            findings.append(_finding(target, 1, "no-auditable-files", "directory contains no Markdown reports: " + target))
            return findings, 0
        files = names
    else:
        files = [root]

    files_audited = 0
    for item in files:
        text, error = load_text(item)
        if text is None:
            detail = "file contains a UTF-8 BOM; re-save without BOM" if error == "utf8-bom" else "could not read file as UTF-8"
            findings.append(_finding(str(item), 1, error or "unreadable-file", detail))
            continue
        files_audited += 1
        findings.extend(audit_text(text, str(item)))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item["blocker"]]
    warnings = [item for item in findings if not item["blocker"]]
    lines = [
        "INTERACTION BENCHMARK AUDIT — audit_pattern_benchmark.py",
        "Target: " + target,
        "Dry run: " + str(dry_run),
        "Files audited: " + str(files_audited),
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL — " + str(len(blockers)) + " blocker(s)")
    else:
        lines.append("RESULT: PASS — no blockers found")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append(
                "  " + str(number) + ". [" + item["check"] + "] " + item["file"] + ":" + str(item["line"])
                + " — " + item["detail"]
            )
    if warnings:
        lines.append("")
        lines.append("Warnings:")
        for number, item in enumerate(warnings, 1):
            lines.append(
                "  " + str(number) + ". [" + item["check"] + "] " + item["file"] + ":" + str(item["line"])
                + " — " + item["detail"]
            )
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item["blocker"]]
    payload = {
        "tool": "audit_pattern_benchmark.py",
        "target": str(Path(target).resolve()),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(findings) - len(blockers),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_pattern_benchmark.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run, files_audited))
    return 1 if any(item["blocker"] for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
