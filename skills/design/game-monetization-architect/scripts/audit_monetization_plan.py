#!/usr/bin/env python3
"""audit_monetization_plan.py

Deterministic, standard-library-only verifier for game monetization decision
memos and economy specs in Markdown. Implements the blocker checks of
references/monetization-model-rubric.md.

Audits a deliverable (Markdown file or directory of Markdown files) for:

  * missing decision status (READY / DRAFT / STOP)
  * missing all-in cost for the player or for the developer
  * no observed-versus-assumption separation
  * no stated price basis (amount without currency) or unit basis
  * no fee and refund basis (double-counting risk)
  * break-even arithmetic that does not reconcile with contribution and
    fixed costs, or a finite break-even claimed on nonpositive contribution
  * manipulative or regulated mechanics: hidden odds, loot boxes, escalating
    spend, artificial scarcity, time pressure, pay-to-win, paid power boosts
  * missing progression/fairness classification for paid content
  * missing competitive separation when multiplayer or ranked scope exists
  * scenario presented as a forecast instead of a labelled hypothesis
  * unresolved placeholders (TBD / TODO / FIXME / XXX / PLACEHOLDER)
  * UTF-8 byte-order mark or stray U+FEFF

CLI: python audit_monetization_plan.py <target.md> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error.
Read-only: never mutates the target. --dry-run is honoured as a no-op because
the audit never writes. Python 3.10+, stdlib imports only, no network.
"""

import argparse
import json
import math
import os
import re
import sys
from typing import Dict, List, Optional, Tuple

PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme|xxx|placeholder)\b")
CURRENCY_RE = re.compile(r"(?i)\b(usd|eur|gbp|jpy|cad|aud|chf|brl|inr|krw|sek|nok|mxn)\b\s?\d")
NEGATION_RE = re.compile(
    r"(?i)\b(no|not|never|reject\w*|avoid\w*|without|exclud\w*|prohibit\w*|banned|non)\b"
)

DECISION_STATUS_RE = re.compile(r"(?i)decision\s+status\s*[:|-]\s*(ready|draft|stop)")
ALL_IN_PLAYER_RE = re.compile(r"(?i)all-in cost[^\n]{0,40}player")
ALL_IN_DEVELOPER_RE = re.compile(r"(?i)all-in cost[^\n]{0,40}developer")
OBSERVED_RE = re.compile(r"(?i)\bobserved\b")
ASSUMPTION_RE = re.compile(r"(?i)\b(assumption|assumed|assumptions)\b")
UNIT_BASIS_RE = re.compile(r"(?i)(unit basis|paid units per (week|month|quarter|year)|units per (week|month|quarter|year))")
FEE_RE = re.compile(r"(?i)\b(fee|fees|revenue share|platform cut)\b")
REFUND_RE = re.compile(r"(?i)\brefund(s|ed)?\b")
FAIRNESS_RE = re.compile(r"(?i)\b(progression|fairness|fair play)\b")
FAIRNESS_DETAIL_RE = re.compile(
    r"(?i)(cosmetic|no gameplay advantage|no paid advantage|content not power|convenience only|convenience, no advantage)"
)
COMPETITIVE_SCOPE_RE = re.compile(r"(?i)\b(pvp|player-versus-player|ranked|leaderboard|competitive multiplayer|esports)\b")
COMPETITIVE_SEPARATION_RE = re.compile(r"(?i)(competitive separation|separate matchmaking|matchmaking separation|no cross-play ranking)")
HYPOTHESIS_LABEL_RE = re.compile(r"(?i)(not a forecast|not forecast|offline hypothesis|offline scenario|hypothesis, not|scenario hypothesis)")
FORECAST_CLAIM_RE = re.compile(r"(?i)(will earn|guaranteed revenue|we forecast|projected revenue of|expected revenue of)")
REGIONAL_RE = re.compile(r"(?i)\b(regional|territor\w*|localiz\w*|localis\w*)\b")
OPEN_QUESTIONS_RE = re.compile(r"(?i)open questions?")
OWNER_RE = re.compile(r"(?i)\bowner\b")
TEST_PLAN_RE = re.compile(r"(?i)(verification tests?|test plan|a/b test|price test)")
DENOMINATOR_RE = re.compile(r"(?i)(denominator|sample size|n\s*=|from \d+)")

DARK_PATTERN_RULES: List[Tuple[str, str, str]] = [
    (r"(?i)hidden odds", "hidden-odds", "odds or drop probabilities withheld from players"),
    (r"(?i)loot\s?-?box(es)?", "loot-box", "randomized paid reward container"),
    (r"(?i)escalating spend", "escalating-spend", "spend escalation pressure on players"),
    (r"(?i)artificial scarcity", "artificial-scarcity", "fabricated scarcity to force purchase"),
    (r"(?i)\bfomo\b", "fomo-pressure", "time-pressure nudging"),
    (r"(?i)pay[\s-]to[\s-]win", "pay-to-win", "purchasable competitive advantage"),
    (r"(?i)\bxp boost\b", "paid-power-boost", "paid progression or power boost"),
]
DARK_PATTERN_RES = [(re.compile(p), code, detail) for p, code, detail in DARK_PATTERN_RULES]

CONTRIBUTION_RE = re.compile(
    r"(?i)contribution per (?:paid )?unit[^0-9\-]{0,40}(-?\d+(?:,\d{3})*(?:\.\d+)?)"
)
FIXED_COST_RE = re.compile(r"(?i)fixed costs?[^0-9\-]{0,40}(\d+(?:,\d{3})*(?:\.\d+)?)")
BREAK_EVEN_VALUE_RE = re.compile(
    r"(?i)break-even[^0-9\n]{0,40}(\d+(?:,\d{3})*(?:\.\d+)?)"
)


def _finding(filename: str, line: int, check: str, detail: str, severity: str = "BLOCKER") -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "severity": severity,
        "detail": detail,
        "blocker": severity == "BLOCKER",
    }


def _number(match: Optional[re.Match]) -> Optional[float]:
    if match is None:
        return None
    try:
        return float(match.group(1).replace(",", ""))
    except (TypeError, ValueError):
        return None


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    if "\ufeff" in text:
        findings.append(_finding(filename, 1, "utf8-bom", "file contains a UTF-8 byte-order mark or stray U+FEFF"))

    for lineno, line in enumerate(text.split("\n"), 1):
        placeholder = PLACEHOLDER_RE.search(line)
        if placeholder:
            findings.append(
                _finding(filename, lineno, "placeholder", "unresolved placeholder '%s'" % placeholder.group(0))
            )

    if not DECISION_STATUS_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-decision-status", "no 'Decision status: READY|DRAFT|STOP' line")
        )

    if not ALL_IN_PLAYER_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-all-in-cost-player", "no all-in cost stated for the player")
        )
    if not ALL_IN_DEVELOPER_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-all-in-cost-developer", "no all-in cost stated for the developer")
        )

    if not OBSERVED_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-observed-inputs", "no observed inputs section; observations and assumptions are not separated")
        )
    if not ASSUMPTION_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-assumptions", "no assumptions section; scenario inputs are unlabelled")
        )

    if not CURRENCY_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-price-basis", "no price with an explicit currency code")
        )

    if not UNIT_BASIS_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-unit-basis", "no unit basis (paid units per defined period) stated")
        )

    if not FEE_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-fee-basis", "no platform/payment fee basis stated")
        )
    if not REFUND_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-refund-basis", "no refund basis stated; fee and refund double counting risk")
        )

    contribution = _number(CONTRIBUTION_RE.search(text))
    fixed_cost = _number(FIXED_COST_RE.search(text))
    break_even = _number(BREAK_EVEN_VALUE_RE.search(text))

    if fixed_cost is not None and contribution is not None:
        if contribution > 0:
            expected = math.ceil(fixed_cost / contribution)
            if break_even is None:
                findings.append(
                    _finding(
                        filename,
                        1,
                        "missing-break-even",
                        "fixed costs of %s and contribution per unit of %s are supplied but no break-even figure is stated (expected %d)"
                        % (_fmt(fixed_cost), _fmt(contribution), expected),
                    )
                )
            else:
                tolerance = max(1.0, expected * 0.01)
                if abs(break_even - expected) > tolerance:
                    findings.append(
                        _finding(
                            filename,
                            _line_of(text, BREAK_EVEN_VALUE_RE.search(text).start()),
                            "break-even-mismatch",
                            "break-even %s does not reconcile with ceil(%s / %s) = %d"
                            % (_fmt(break_even), _fmt(fixed_cost), _fmt(contribution), expected),
                        )
                    )
        elif break_even is not None:
            findings.append(
                _finding(
                    filename,
                    _line_of(text, BREAK_EVEN_VALUE_RE.search(text).start()),
                    "nonpositive-contribution",
                    "break-even %s is claimed although contribution per unit %s is nonpositive"
                    % (_fmt(break_even), _fmt(contribution)),
                )
            )

    for lineno, line in enumerate(text.split("\n"), 1):
        if NEGATION_RE.search(line):
            continue
        for pattern, code, detail in DARK_PATTERN_RES:
            if pattern.search(line):
                findings.append(
                    _finding(filename, lineno, code, "manipulative or regulated mechanic: %s" % detail)
                )

    if not FAIRNESS_RE.search(text) or not FAIRNESS_DETAIL_RE.search(text):
        findings.append(
            _finding(
                filename,
                1,
                "missing-progression-fairness",
                "no progression/fairness classification of paid content (cosmetic versus advantage)",
            )
        )

    if COMPETITIVE_SCOPE_RE.search(text) and not COMPETITIVE_SEPARATION_RE.search(text):
        findings.append(
            _finding(
                filename,
                1,
                "missing-competitive-separation",
                "competitive scope is present but no competitive separation or matchmaking rule is stated",
            )
        )

    if not HYPOTHESIS_LABEL_RE.search(text):
        findings.append(
            _finding(
                filename,
                1,
                "missing-scenario-label",
                "scenario numbers are not labelled as an offline hypothesis rather than a forecast",
            )
        )
    forecast = FORECAST_CLAIM_RE.search(text)
    if forecast:
        findings.append(
            _finding(
                filename,
                _line_of(text, forecast.start()),
                "forecast-claim",
                "revenue presented as a committed forecast ('%s')" % forecast.group(0).strip(),
            )
        )

    if not REGIONAL_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-regional-price-note", "no regional pricing or territory note", "WARN")
        )
    if not (OPEN_QUESTIONS_RE.search(text) and OWNER_RE.search(text)):
        findings.append(
            _finding(filename, 1, "missing-open-questions-owner", "no open questions with a named owner", "WARN")
        )
    if not (TEST_PLAN_RE.search(text) and DENOMINATOR_RE.search(text)):
        findings.append(
            _finding(
                filename,
                1,
                "missing-test-denominator",
                "no verification test with a stated denominator",
                "WARN",
            )
        )

    return findings


def _fmt(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return "%d" % int(round(value))
    return "%.4f" % value


def read_text(path: str) -> Optional[str]:
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(".md"))
        if not names:
            findings.append(
                _finding(path, 1, "no-auditable-files", "directory contains no Markdown deliverables: %s" % path)
            )
            return findings, 0
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text = read_text(full)
            if text is None:
                findings.append(_finding(full, 1, "unreadable-file", "could not read file as UTF-8: %s" % full))
                continue
            files_audited += 1
            findings.extend(audit_text(text, full))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing", "target does not exist: %s" % path))
            return findings, 0
        text = read_text(path)
        if text is None:
            findings.append(_finding(path, 1, "unreadable-file", "could not read file as UTF-8: %s" % path))
            return findings, 0
        files_audited = 1
        findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [f for f in findings if f["blocker"]]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    lines = [
        "GAME MONETIZATION AUDIT — audit_monetization_plan.py",
        "Target: %s" % target,
        "Dry run: %s" % dry_run,
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL — %d blocker(s), %d warning(s)" % (len(blockers), len(warnings)))
    else:
        lines.append("RESULT: PASS — no blockers found (%d warning(s))" % len(warnings))
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, finding in enumerate(blockers, 1):
            lines.append(
                "  %d. [%s] %s:%d — %s"
                % (number, finding["check"], finding["file"], finding["line"], finding["detail"])
            )
    if warnings:
        lines.append("")
        lines.append("Warnings:")
        for number, finding in enumerate(warnings, 1):
            lines.append(
                "  %d. [%s] %s:%d — %s"
                % (number, finding["check"], finding["file"], finding["line"], finding["detail"])
            )
    if not blockers and not warnings:
        lines.append("No blockers and no warnings. PASS.")
    lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [f for f in findings if f["blocker"]]
    warnings = [f for f in findings if f["severity"] == "WARN"]
    payload = {
        "tool": "audit_monetization_plan.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "warnings": len(warnings),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_monetization_plan.py")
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
