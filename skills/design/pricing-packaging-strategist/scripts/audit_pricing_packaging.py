#!/usr/bin/env python3
"""audit_pricing_packaging.py

Deterministic, standard-library-only verifier for pricing and packaging
deliverables in Markdown. Implements the BLOCKER checks of
references/pricing-packaging-rubric.md.

Audits a deliverable (Markdown file or directory of Markdown files) for:

  * UTF-8 BOM / unreadable encoding
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * missing plan matrix with priced rows
  * missing billing period / currency statement
  * missing entitlement statement
  * missing upgrade boundary
  * missing value metric
  * missing scenario arithmetic (margin treatment)
  * missing stated assumptions
  * missing experiment hypothesis, primary metric, guardrails, or decision rule
  * deceptive transparency defects (false scarcity, hidden price, preselected annual)

CLI: python audit_pricing_packaging.py <target> [--format {text,json}] [--dry-run]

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
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")

CURRENCY_RE = re.compile(r"(?i)([$\u20ac\u00a3]\s?\d|\d+\s?(?:usd|eur|gbp))")
PERIOD_RE = re.compile(
    r"(?i)(per\s+(month|user|seat|workspace|year)|/\s*(mo|month|user|seat|year|yr)|monthly|annual(ly)?\s+price)"
)
ENTITLEMENT_RE = re.compile(r"(?i)\b(entitlement|entitlements|includes|included|allowance|quota|limit|cap)\b")
UPGRADE_RE = re.compile(r"(?i)(upgrade\s+(trigger|boundary|boundaries|path)|upgrade\s+when|moves?\s+to|threshold\s+to\s+upgrade)")
VALUE_METRIC_RE = re.compile(r"(?i)(value\s+metric|metered|usage[-\s]based|per[-\s]seat\s+pricing|per[-\s]workspace)")
SCENARIO_RE = re.compile(r"(?i)\bscenario")
MARGIN_RE = re.compile(r"(?i)(gross\s+margin|margin\s+floor|margin\s+target|cost[-\s]to[-\s]serve|cost\s+per\s+(export|seat|unit|workspace))")
ARITHMETIC_RE = re.compile(r"(?m)^.*(?:\d+(?:\.\d+)?\s*(?:x|\*|\/)\s*\d+(?:\.\d+)?|=\s*[\d$])")
ASSUMPTION_RE = re.compile(r"(?i)\bassumption(s)?\b|\bassume(s|d)?\b")
HYPOTHESIS_RE = re.compile(r"(?i)\bhypothes(is|es)\b")
PRIMARY_METRIC_RE = re.compile(r"(?i)primary\s+metric")
GUARDRAIL_RE = re.compile(r"(?i)\bguardrail(s)?\b")
DECISION_RE = re.compile(r"(?i)(decision\s+(threshold|rule|criteri(a|on))|ship\s+(if|when)|revert\s+(if|when))")
TRANSPARENCY_RE = re.compile(r"(?i)(transparen|no\s+hidden\s+fee|price\s+visible|shown?\s+on\s+the\s+plan\s+page)")
ROUTING_RE = re.compile(r"(?i)(finance|legal|tax|contract\s+review)")

FALSE_SCARCITY_RE = re.compile(r"(?i)(only\s+\d+\s+(seats?|spots?|licen[cs]es?)\s+left|last\s+chance\s+today)")
HIDDEN_PRICE_RE = re.compile(r"(?i)(price\s+(hidden|revealed)\s+(until|at)\s+checkout|only\s+at\s+checkout)")
PRESELECT_RE = re.compile(r"(?i)(preselect(ed)?\s+(the\s+)?annual|annual\s+(plan\s+)?(is\s+)?(auto-?selected|preselected))")

REQUIRED_CHECKS: List[Tuple[re.Pattern, str, str]] = [
    (PERIOD_RE, "missing-billing-period", "no billing period, price unit, or currency statement"),
    (ENTITLEMENT_RE, "missing-entitlement", "no entitlement, allowance, or limit statement per plan"),
    (UPGRADE_RE, "missing-upgrade-boundary", "no upgrade boundary or upgrade trigger"),
    (VALUE_METRIC_RE, "missing-value-metric", "no named value metric or metering basis"),
    (SCENARIO_RE, "missing-scenario", "no worked user scenario"),
    (MARGIN_RE, "missing-margin-treatment", "no gross-margin, margin floor, or cost-to-serve treatment"),
    (ASSUMPTION_RE, "missing-assumptions", "no stated assumptions for the scenario arithmetic"),
    (HYPOTHESIS_RE, "missing-hypothesis", "no falsifiable pricing-experiment hypothesis"),
    (PRIMARY_METRIC_RE, "missing-primary-metric", "no single primary metric"),
    (GUARDRAIL_RE, "missing-guardrails", "no guardrail metrics with thresholds"),
    (DECISION_RE, "missing-decision-rule", "no pre-registered decision threshold"),
    (TRANSPARENCY_RE, "missing-transparency", "no transparency statement for prices and fees"),
]

ADVISORY_CHECKS: List[Tuple[re.Pattern, str, str]] = [
    (ROUTING_RE, "no-finance-legal-routing", "tax, contract, or regulated pricing not routed to finance or legal review"),
    (re.compile(r"(?i)(willingness[-\s]to[-\s]pay|wtp)"), "no-willingness-estimate", "no willingness-to-pay estimate or pricing conversation plan"),
]

DECEPTION_CHECKS: List[Tuple[re.Pattern, str, str]] = [
    (FALSE_SCARCITY_RE, "false-scarcity", "false scarcity claim about seat availability"),
    (HIDDEN_PRICE_RE, "hidden-price", "price hidden until checkout"),
    (PRESELECT_RE, "preselected-annual", "annual plan preselected or auto-selected without labeling"),
]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool) -> Dict:
    return {"file": filename, "line": line, "check": check, "detail": detail, "blocker": blocker}


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []
    for lineno, line in enumerate(text.split("\n"), 1):
        hit = PLACEHOLDER_RE.search(line)
        if hit:
            findings.append(_finding(filename, lineno, "placeholder", f"unresolved placeholder '{hit.group(0)}'", True))

    priced_rows = [
        line for line in text.splitlines()
        if line.strip().startswith("|") and line.count("|") >= 3 and CURRENCY_RE.search(line)
    ]
    if len(priced_rows) < 2:
        findings.append(
            _finding(filename, 1, "missing-plan-matrix",
                     "no priced plan matrix (need >= 2 table rows carrying a currency amount)", True)
        )

    for pattern, check, detail in REQUIRED_CHECKS:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, True))

    if SCENARIO_RE.search(text) and not ARITHMETIC_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-arithmetic",
                     "scenarios stated without visible arithmetic (unit cost x units = price)", True)
        )

    for pattern, check, detail in DECEPTION_CHECKS:
        if pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, True))

    for pattern, check, detail in ADVISORY_CHECKS:
        if not pattern.search(text):
            findings.append(_finding(filename, 1, check, detail, False))
    return findings


def read_text(path: str) -> Optional[str]:
    try:
        raw = open(path, "rb").read()
    except OSError:
        return None
    if raw.startswith(b"\xef\xbb\xbf"):
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    audited = 0
    if os.path.isdir(path):
        names = sorted(n for n in os.listdir(path) if n.lower().endswith(".md"))
        if not names:
            findings.append(_finding(path, 1, "no-auditable-files", f"directory has no Markdown deliverables: {path}", True))
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text = read_text(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file",
                                         "file is missing, not UTF-8, or carries a UTF-8 BOM", True))
                continue
            audited += 1
            findings.extend(audit_text(text, full))
        return findings, audited

    if not os.path.exists(path):
        findings.append(_finding(path, 1, "target-missing", f"target does not exist: {path}", True))
        return findings, 0
    text = read_text(path)
    if text is None:
        findings.append(_finding(path, 1, "unreadable-file",
                                 "file is missing, not UTF-8, or carries a UTF-8 BOM", True))
        return findings, 0
    return audit_text(text, path), 1


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    advisories = [f for f in findings if not f["blocker"]]
    lines = ["PRICING PACKAGING AUDIT - audit_pricing_packaging.py", f"Target: {target}", f"Dry run: {dry_run}", ""]
    lines.append(f"RESULT: {'FAIL' if blockers else 'PASS'} - {len(blockers)} blocker(s), {len(advisories)} advisory(ies)")
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}")
    if advisories:
        lines.append("Advisories:")
        for number, finding in enumerate(advisories, 1):
            lines.append(f"  {number}. [{finding['check']}] {finding['file']}:{finding['line']} - {finding['detail']}")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    payload = {
        "tool": "audit_pricing_packaging.py",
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
    parser = argparse.ArgumentParser(prog="audit_pricing_packaging.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(f["blocker"] for f in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
