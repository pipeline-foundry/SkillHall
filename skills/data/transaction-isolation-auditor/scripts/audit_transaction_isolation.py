#!/usr/bin/env python3
"""audit_transaction_isolation.py

Deterministic, stdlib-only verifier for transaction isolation audit
artifacts in Markdown or JSON. Enforces the BLOCKER rules of
references/transaction-isolation-rubric.md.

Checks: UTF-8 BOM, unresolved placeholders, missing/invalid isolation level,
missing invariant and read/write mapping, incomplete anomaly matrix, false
write-skew prevention claim, missing lock strategy, missing bounded retry
with fresh read, missing idempotency guard or unsafe retry side effects,
and missing concrete interleaving schedule.

CLI: python audit_transaction_isolation.py <target> [--format {text,json}] [--dry-run]
Exit codes: 0 = PASS; 1 = FAIL (fail-closed on any blocker); 2 = usage error.
Read-only: never mutates the target; --dry-run is an explicit no-op.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
KV_RE = re.compile(r"^\s*([A-Za-z][A-Za-z0-9_ -]*)\s*:\s*(.*?)\s*$")
VALID_LEVELS = {
    "read uncommitted", "read committed", "repeatable read",
    "serializable", "snapshot", "snapshot isolation",
}
ANOMALIES = ("lost_update", "dirty_read", "non_repeatable_read", "phantom", "write_skew")
VERDICT_RE = re.compile(r"(?i)\b(prevented|possible|allowed|blocked)\b")


def _finding(filename: str, line: int, check: str, detail: str, severity: str = "BLOCKER") -> Dict[str, Any]:
    return {"file": filename, "line": line, "check": check, "detail": detail,
            "severity": severity, "blocker": severity == "BLOCKER"}


def _parse(text: str, filename: str) -> Dict[str, str]:
    if filename.lower().endswith(".json"):
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("isolation audit JSON must be an object")
        return {str(k).strip().lower().replace(" ", "_"): str(v) for k, v in data.items()}
    fields: Dict[str, str] = {}
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.startswith("|"):
            continue
        m = KV_RE.match(line)
        if m:
            fields[m.group(1).strip().lower().replace(" ", "_")] = m.group(2).strip().strip('"').strip("'")
    return fields


def _audit_fields(fields: Dict[str, str], text: str, filename: str) -> List[Dict[str, Any]]:
    findings: List[Dict[str, Any]] = []
    line = 1
    normalized = text.lower()

    if not fields.get("invariant") or not (fields.get("read_set") or fields.get("write_set")):
        findings.append(_finding(filename, line, "missing-invariant",
                                 "invariant statement plus read_set and write_set mapping required"))

    level = fields.get("isolation_level", "").strip().lower()
    if not level:
        findings.append(_finding(filename, line, "missing-isolation-level", "no isolation_level declared"))
    elif level not in VALID_LEVELS:
        findings.append(_finding(filename, line, "invalid-isolation-level",
                                 f"isolation_level {level!r} is not a recognized isolation level"))

    verdicts: Dict[str, str] = {}
    for anomaly in ANOMALIES:
        name_pat = r"[ _-]?".join(re.escape(tok) for tok in anomaly.split("_"))
        m = re.search(r"\b" + name_pat + r"\b[^\n]*\b(prevented|possible|allowed|blocked)\b", normalized)
        if m:
            verdicts[anomaly] = m.group(1)
    missing_anomalies = [a for a in ANOMALIES if a not in verdicts]
    if len(missing_anomalies) > 1:
        findings.append(_finding(filename, line, "missing-anomaly-matrix",
                                 "anomaly matrix must give explicit verdicts for at least 4 of 5 anomalies; missing: "
                                 + ", ".join(missing_anomalies)))

    lock_strategy = fields.get("lock_strategy", "").lower()
    if not re.search(r"(constraint|lock|serializable|for update|atomic|predicate|escalat)", lock_strategy):
        findings.append(_finding(filename, line, "missing-lock-strategy",
                                 "lock or enforcing constraint strategy required (constraint, row/predicate lock, serializable)"))

    if level in ("read committed", "repeatable read", "snapshot", "snapshot isolation"):
        if verdicts.get("write_skew") in ("prevented", "blocked") and not re.search(
            r"(predicate|serializable|constraint|materialized conflict)", lock_strategy
        ):
            findings.append(_finding(filename, line, "false-prevention-claim",
                                     f"write skew cannot be prevented by {level} alone without predicate lock, serializable escalation, or constraint"))

    retry = fields.get("retry_strategy", "").lower()
    bounded = bool(re.search(r"\b\d+\s+(attempts?|retries?)\b|bounded|max_attempts", retry))
    fresh_read = bool(re.search(r"fresh\s+read|re-?read|reload|new\s+snapshot", retry))
    if not (bounded and fresh_read):
        findings.append(_finding(filename, line, "missing-retry-strategy",
                                 "retry_strategy must declare bounded attempts/backoff and a fresh read each attempt"))

    guard = fields.get("idempotency_guard", "").lower()
    if not re.search(r"(unique|constraint|dedup|request_id|transaction_id|idempotency\s*key)", guard):
        findings.append(_finding(filename, line, "missing-idempotency-guard",
                                 "idempotency_guard must bind a unique constraint, dedup key, or transaction ID"))
    side_effects = fields.get("side_effects_inside_retry", "").lower()
    if side_effects and not re.search(r"\bnone\b|outbox|deferred|after\s+commit", side_effects):
        findings.append(_finding(filename, line, "unsafe-retry-side-effects",
                                 "non-transactional side effects must be none, outbox, or deferred after commit"))

    schedule = fields.get("interleaving_schedule", fields.get("interleaving", ""))
    if not (re.search(r"\bT1\b", schedule) and re.search(r"\bT2\b", schedule)
            and re.search(r"(?i)\bcommit\b", schedule)):
        findings.append(_finding(filename, line, "missing-interleaving-schedule",
                                 "concrete interleaving schedule with T1, T2, and commit order required"))

    if not fields.get("verification_plan"):
        findings.append(_finding(filename, line, "missing-verification-plan",
                                 "concurrent test schedule and invariant assertion plan recommended", "WARN"))
    return findings


def audit_path(target: str) -> Tuple[List[Dict[str, Any]], int]:
    files = ([os.path.join(target, n) for n in sorted(os.listdir(target))
              if n.lower().endswith((".md", ".json"))]
             if os.path.isdir(target) else [target])
    findings: List[Dict[str, Any]] = []
    audited = 0
    if not files:
        return [_finding(target, 1, "no-auditable-files", "no Markdown/JSON isolation audit found")], 0
    for path in files:
        if not os.path.isfile(path):
            findings.append(_finding(path, 1, "target-missing", "target does not exist"))
            continue
        raw = open(path, "rb").read()
        if raw.startswith(b"\xef\xbb\xbf"):
            findings.append(_finding(path, 1, "utf8-bom", "file contains a UTF-8 BOM"))
            raw = raw[3:]
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            findings.append(_finding(path, 1, "invalid-utf8", f"invalid UTF-8: {exc}"))
            continue
        audited += 1
        for lineno, line in enumerate(text.splitlines(), 1):
            hit = PLACEHOLDER_RE.search(line)
            if hit:
                findings.append(_finding(path, lineno, "unresolved-placeholder",
                                         f"unresolved placeholder {hit.group(0)!r}"))
        try:
            fields = _parse(text, path)
        except (ValueError, json.JSONDecodeError) as exc:
            findings.append(_finding(path, 1, "unparseable-spec", f"could not parse isolation audit: {exc}"))
            continue
        findings.extend(_audit_fields(fields, text, path))
    return findings, audited


def render_text(findings: List[Dict[str, Any]], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    lines = ["TRANSACTION ISOLATION AUDIT - audit_transaction_isolation.py",
             f"Target: {target}", f"Dry run: {dry_run}", "",
             f"RESULT: {'FAIL' if blockers else 'PASS'}" + (f" - {len(blockers)} blocker(s)" if blockers else " - no blockers found"), ""]
    for label, subset in (("Blockers", blockers), ("Warnings", [f for f in findings if not f["blocker"]])):
        if subset:
            lines.append(label + ":")
            for i, f in enumerate(subset, 1):
                lines.append(f"  {i}. [{f['check']}] {f['file']}:{f['line']} - {f['detail']}")
    return "\n".join(lines) + "\n"


def render_json(findings: List[Dict[str, Any]], target: str, dry_run: bool, audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    return json.dumps({
        "tool": "audit_transaction_isolation.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(findings) - len(blockers),
        "files_audited": audited,
        "findings": findings,
    }, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_transaction_isolation.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    findings, audited = audit_path(args.target)
    print(render_json(findings, args.target, args.dry_run, audited)
          if args.format == "json" else render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
