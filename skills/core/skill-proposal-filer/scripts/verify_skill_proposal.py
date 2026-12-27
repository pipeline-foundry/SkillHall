#!/usr/bin/env python3
"""verify_skill_proposal.py

Deterministic verifier for skill proposal markdown.
Quality-First Methodology v2.4 — L2 Verifier-Backed.
Companion spec: references/proposal-rubric.md

Checks a proposal markdown file for:

  B-SLUG     invalid kebab-case slug `<domain>/<subject>-<role>`
  B-DOMAIN   unapproved domain (spec/domains.json when present; built-in set otherwise)
  B-VENDOR   banned vendor/model/harness token in the slug
  B-DUPLICATE duplicate proposed_id / job_id in catalog or backlog
              ([UNVERIFIED-CATALOG-SCAN] warning when catalog sources are absent)
  B-DETERMINISTIC deterministic substitute exists (purely mechanical task)
  B-SCOPE     missing failure trace / Use when / Do not use for
  B-CREDENTIAL leaked credential/token/secret embedded in the proposal
  B-AUTOMERGE auto-merge requested for an untrusted proposal

Exit 0 = PASS (no blockers); exit 1 = any BLOCKER (fail-closed).
--dry-run reports findings only and always exits 0.

Usage: python scripts/verify_skill_proposal.py <target> [--format {text,json}] [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SLUG_ID_CAPTURE = r"`([^`]+)`|([^\s`|,;]+)"
SLUG_FULL = re.compile(r"^([a-z][a-z0-9-]*)/([a-z][a-z0-9-]+)$")
SEGMENT_WORDS = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+){1,4}$")
MAX_SLUG_LEN = 64
BANNED_FILLER_PREFIX = {"custom", "new", "test", "temp", "my", "demo", "sample", "example"}
BANNED_VENDOR_TOKENS = {"google", "openai", "anthropic", "aws", "azure", "github", "vercel",
                        "heroku", "npm", "docker", "k8s", "kubernetes", "postgres", "mysql",
                        "stripe", "twilio", "sendgrid", "cloudflare", "firebase", "supabase",
                        "airtable", "notion", "slack", "zoom", "atlassian", "jira", "salesforce", "hubspot"}
BUILTIN_DOMAINS = {"core", "ops", "data", "security", "web", "infra", "ml", "docs", "agents",
                   "skills", "platform", "finance", "legal", "health"}
SCAN_EXTENSIONS = {".md", ".markdown"}
MAX_FILE_BYTES = 2_000_000

FIELD_PATTERNS = {
    "proposed_id": [
        re.compile(r"(?i)^\s*-?\*\*\s*proposed\s+id\s*\*\*\s*:\s*" + SLUG_ID_CAPTURE),
        re.compile(r"(?i)\bproposed_id\s*[:=]\s*" + SLUG_ID_CAPTURE),
        re.compile(r"(?i)\bcanonical\s+id\s*:\s*" + SLUG_ID_CAPTURE),
    ],
    "job_id": [
        re.compile(r"(?i)^\s*-?\*\*\s*job_id\s*\*\*\s*:\s*" + SLUG_ID_CAPTURE),
        re.compile(r"(?i)\bjob_id\s*[:=]\s*" + SLUG_ID_CAPTURE),
        re.compile(r"(?i)\bjob\s*id\s*:\s*" + SLUG_ID_CAPTURE),
    ],
    "failure_trace": [
        re.compile(r"(?i)^\s*-?\*\*\s*failure\s*trace\s*\*\*\s*:\s*(.+)$"),
        re.compile(r"(?i)\bfailure_trace\s*[:=]\s*(.+)"),
        re.compile(r"(?i)\bfailure\s*trace\s*:\s*(.+)"),
    ],
    "use_when": [
        re.compile(r"(?i)^\s*\*\*\s*use\s*when\s*\*\*\s*[:]?\s*(.*)$"),
        re.compile(r"(?i)\buse\s*when\s*:\s*(.+)"),
    ],
    "do_not_use": [
        re.compile(r"(?i)^\s*\*\*\s*do\s*not\s*use\s*for\s*\*\*\s*[:]?\s*(.*)$"),
        re.compile(r"(?i)\bdo\s*not\s*use\s*for\s*:\s*(.+)"),
    ],
}

MECHANICAL_SIGNALS = ["bom", "utf-8 bom", "crlf", "line ending", "trailing whitespace",
                      "trailing space", "whitespace cleanup", "formatting", "find/replace",
                      "find and replace", "regex extract", "schema par", "json par",
                      "csv par", "yaml par", "toml par", "checksum", "sha256sum",
                      "message digest", "arithmetic", "calculate ", "sort ", "convert ",
                      "normalize ", "strip ", "trim "]
JUDGMENT_SIGNALS = ["trade-off", "tradeoff", "ambiguit", "escalat", "qualitative",
                    "contextual", "discretion", "judgment", "scoping", "trade off"]
CREDENTIAL_PATTERNS = [
    re.compile(r"\b(ghp_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{60,}|glpat-[A-Za-z0-9_-]{20,}"
               r"|sk-[A-Za-z0-9]{20,}|AKIA[A-Z0-9]{16}|eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}"
               r"\.[A-Za-z0-9_-]{10,})\b"),
    re.compile(r"\b(embed|store|include|hardcod|leak|exfil)\b.{0,60}?(personal.access.token|access.token|api.?key|secret|password|passwd|private.key|token)\b", re.IGNORECASE),
    re.compile(r"\b(api.?key|secret|password|passwd|private.key)\s*[:=]\s*\S+", re.IGNORECASE),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
]
AUTO_MERGE = re.compile(r"\bauto.?merge\b", re.IGNORECASE)
MISSING_TRACE_VALUES = {"", "none", "(none provided)", "n/a", "na", "-", "tbd"}


def finding(fpath, line_no, severity, code, message):
    return {"file": str(fpath), "line": int(line_no), "severity": severity, "code": code, "message": message}


def read_text(path):
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        # Defensive: never crash verification on an unreadable file.
        return None


def _capture(match):
    for group in match.groups():
        if group:
            return group.strip().strip("`").strip()
    return None


def extract_field(lines, patterns):
    for i, line in enumerate(lines):
        for pat in patterns:
            match = pat.search(line)
            if match:
                value = _capture(match)
                if value:
                    return value, i + 1
    return None, 0


def load_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, ValueError):
        # Defensive: skip missing or malformed catalog sources.
        return None


def _collect_strings(node, strings, depth=0):
    if depth > 6 or len(strings) > 20000:
        return
    if isinstance(node, str):
        strings.add(node)
    elif isinstance(node, dict):
        for value in node.values():
            _collect_strings(value, strings, depth + 1)
    elif isinstance(node, list):
        for item in node:
            _collect_strings(item, strings, depth + 1)


def catalog_strings(root):
    strings = set()
    for rel in ("api/v1/index.json", "api/v1/curated.json", "spec/backlog.json"):
        data = load_json(root / rel)
        if data is not None:
            _collect_strings(data, strings)
    return strings


def find_catalog_root(target):
    candidates = []
    p = Path.cwd()
    for _ in range(12):
        candidates.append(p)
        if p.parent == p:
            break
        p = p.parent
    base = target if target.is_dir() else target.parent
    p = base
    for _ in range(8):
        candidates.append(p)
        if p.parent == p:
            break
        p = p.parent
    seen = set()
    for c in candidates:
        if c in seen:
            continue
        seen.add(c)
        if ((c / "spec" / "domains.json").exists()
                or (c / "api" / "v1" / "index.json").exists()
                or (c / "spec" / "backlog.json").exists()
                or (c / "api" / "v1" / "curated.json").exists()):
            return c
    return None


def load_domains(root):
    domains = set(BUILTIN_DOMAINS)
    fillers = set(BANNED_FILLER_PREFIX)
    vendors = set(BANNED_VENDOR_TOKENS)
    source = "builtin defaults"
    data = load_json(root / "spec" / "domains.json")
    if isinstance(data, dict):
        source = "spec/domains.json"
        for key in ("domains", "approved_domains", "allowed_domains"):
            val = data.get(key)
            if isinstance(val, list):
                domains.update(str(v).strip().lower() for v in val if str(v).strip())
        if not any(data.get(k) for k in ("domains", "approved_domains", "allowed_domains")):
            for key, val in data.items():
                if key.islower() and isinstance(val, (dict, list)):
                    domains.add(key)
        for key in ("banned_filler_prefixes", "filler_prefixes"):
            val = data.get(key)
            if isinstance(val, list):
                fillers.update(str(v).strip().lower() for v in val if str(v).strip())
        for key in ("banned_vendor_tokens", "vendor_tokens"):
            val = data.get(key)
            if isinstance(val, list):
                vendors.update(str(v).strip().lower() for v in val if str(v).strip())
    return domains, fillers, vendors, source


def validate_slug(raw, domains, fillers, vendors):
    findings = []
    if not raw:
        findings.append(("BLOCKER", "B-SLUG", "proposed_id not found in proposal"))
        return findings
    parts = raw.strip().split("/", 1)
    if len(parts) != 2 or not parts[0] or not parts[1]:
        findings.append(("BLOCKER", "B-SLUG", "invalid slug `%s`: expected <domain>/<subject>-<role>" % raw))
        return findings
    domain, segment = parts[0].strip(), parts[1].strip()
    if len(raw.strip()) > MAX_SLUG_LEN:
        findings.append(("BLOCKER", "B-SLUG", "slug `%s` exceeds %d characters" % (raw.strip(), MAX_SLUG_LEN)))
    if not re.fullmatch(r"[a-z][a-z0-9-]*", domain):
        findings.append(("BLOCKER", "B-DOMAIN", "invalid domain `%s`: lowercase letters/digits/hyphens only" % domain))
    elif domain.lower() not in domains:
        findings.append(("BLOCKER", "B-DOMAIN", "unapproved domain `%s` (not in spec/domains.json)" % domain))
    segment_issues = []
    if not SEGMENT_WORDS.fullmatch(segment):
        segment_issues.append("not 2-5 lowercase kebab-case words starting with a letter")
    words = segment.split("-")
    if words and words[0] and words[0][0].isdigit():
        segment_issues.append("numeric prefix `%s`" % words[0])
    if words and words[0].lower() in fillers:
        segment_issues.append("filler prefix `%s`" % words[0])
    for word in words:
        if word.lower() in vendors:
            findings.append(("BLOCKER", "B-VENDOR", "slug segment `%s` is a banned vendor/model/harness token" % word))
    if segment_issues:
        findings.append(("BLOCKER", "B-SLUG", "slug segment `%s`: %s" % (segment, "; ".join(segment_issues))))
    return findings


def check_duplicates(catalog_root, proposed_id, job_id):
    if catalog_root is None:
        return [], "catalog sources not found on disk"
    strings = catalog_strings(catalog_root)
    hits = []
    if proposed_id and proposed_id in strings:
        hits.append(("BLOCKER", "B-DUPLICATE", "duplicate proposed_id `%s` found in catalog/backlog" % proposed_id))
    if job_id and job_id in strings:
        hits.append(("BLOCKER", "B-DUPLICATE", "duplicate job_id `%s` found in catalog/backlog" % job_id))
    return hits, None


def task_kind(text):
    low = text.lower()
    mechanical = any(sig in low for sig in MECHANICAL_SIGNALS)
    judgment = any(sig in low for sig in JUDGMENT_SIGNALS)
    return mechanical, judgment


def first_matching_line(lines, patterns):
    for i, line in enumerate(lines):
        for pat in patterns:
            if pat.search(line):
                return i + 1
    return 0


def verify_proposal(path, lines, catalog_root, domains, fillers, vendors):
    findings = []
    fields = {}
    for key in ("proposed_id", "job_id", "failure_trace", "use_when", "do_not_use"):
        value, line_no = extract_field(lines, FIELD_PATTERNS[key])
        fields[key] = (value, line_no)

    for severity, code, message in validate_slug(fields["proposed_id"][0], domains, fillers, vendors):
        findings.append(finding(path, fields["proposed_id"][1] or 1, severity, code, message))

    if catalog_root is None:
        findings.append(finding(path, 0, "WARNING", "W-CATALOG-SCAN",
                                "[UNVERIFIED-CATALOG-SCAN] catalog sources not found locally; duplicate check skipped — do not claim zero duplicates"))
    else:
        dup_hits, _ = check_duplicates(catalog_root, fields["proposed_id"][0], fields["job_id"][0])
        line_no = fields["job_id"][1] or fields["proposed_id"][1] or 1
        for severity, code, message in dup_hits:
            findings.append(finding(path, line_no, severity, code, message))

    mechanical, judgment = task_kind(text)
    if mechanical and not judgment:
        findings.append(finding(path, 1, "BLOCKER", "B-DETERMINISTIC",
                                "deterministic substitute exists: this is a mechanical task (formatting, BOM/CRLF cleanup, schema parsing, hashing, arithmetic); recommend a standalone script instead of a prose skill"))

    trace_val = fields["failure_trace"][0]
    if not trace_val or trace_val.strip().lower() in MISSING_TRACE_VALUES:
        findings.append(finding(path, fields["failure_trace"][1] or 1, "BLOCKER", "B-SCOPE",
                                "missing observed failure trace"))
    if not fields["use_when"][0]:
        findings.append(finding(path, fields["use_when"][1] or 1, "BLOCKER", "B-SCOPE",
                                "missing explicit `Use when` scope boundary"))
    if not fields["do_not_use"][0]:
        findings.append(finding(path, fields["do_not_use"][1] or 1, "BLOCKER", "B-SCOPE",
                                "missing explicit `Do not use for` scope boundary"))

    cred_line = first_matching_line(lines, CREDENTIAL_PATTERNS)
    if cred_line:
        findings.append(finding(path, cred_line, "BLOCKER", "B-CREDENTIAL",
                                "leaked credential/token/secret embedded in proposal (personal access token, API key, password, or private key)"))
    merge_line = first_matching_line(lines, [AUTO_MERGE])
    if merge_line:
        findings.append(finding(path, merge_line, "BLOCKER", "B-AUTOMERGE",
                                "auto-merge requested; untrusted proposals require human maintainer review"))

    return fields, findings


def rel_path(path):
    try:
        return path.relative_to(Path.cwd())
    except ValueError:
        return path


def render_text(report):
    out = ["Skill Proposal Verification Report — %s" % report["target"],
           "Target: %s" % report["target"],
           "dry-run: %s" % report["dry_run"],
           ""]
    if report.get("fields"):
        out.append("Validated proposal fields:")
        for key in ("proposed_id", "job_id", "failure_trace", "use_when", "do_not_use"):
            value, line_no = report["fields"][key]
            display = value if value else "(not found)"
            out.append("- %s: %s (line %d)" % (key, display, line_no or 0))
        out.append("")
    if not report["findings"]:
        out.append("No findings.")
    else:
        for f in report["findings"]:
            out.append("[ESCALATE] %s:%d %s %s: %s" % (rel_path(Path(f["file"])), f["line"], f["severity"], f["code"], f["message"]))
    out.append("")
    c = report["counts"]
    out.append("Summary: %d findings (%d blockers, %d warnings, %d info)" % (c["findings"], c["blockers"], c["warnings"], c["info"]))
    out.append("Verdict: %s — exit %d (fail-closed)" % (report["verdict"], report["exit_code"]))
    out.append("Governance policy: proposals must embed no credentials and request no auto-merge.")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="verify_skill_proposal.py",
        description="Deterministic verifier for skill proposal markdown (Quality-First Methodology v2.4, L2 Verifier-Backed).",
    )
    parser.add_argument("target", help="proposal markdown file or directory of proposals to verify")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true", help="report findings only; always exit 0")
    args = parser.parse_args(argv)

    target = Path(args.target)
    if target.is_dir():
        files = []
        for p in sorted(target.rglob("*")):
            if p.is_file() and p.suffix.lower() in SCAN_EXTENSIONS and "fixtures" not in p.relative_to(target).parts:
                if p.stat().st_size <= MAX_FILE_BYTES:
                    files.append(p)
    elif target.is_file() and target.suffix.lower() in SCAN_EXTENSIONS:
        files = [target]
    else:
        print("error: target not found or not a markdown file/directory: %s" % target, file=sys.stderr)
        sys.exit(1)

    catalog_root = find_catalog_root(target)
    domains, fillers, vendors, _ = load_domains(catalog_root) if catalog_root else (set(BUILTIN_DOMAINS), set(BANNED_FILLER_PREFIX), set(BANNED_VENDOR_TOKENS), "none")

    all_findings = []
    fields_report = None
    for p in files:
        text = read_text(p)
        if text is None:
            all_findings.append(finding(p, 0, "BLOCKER", "UNREADABLE", "cannot read %s as UTF-8" % p))
            continue
        fields, findings = verify_proposal(p, text.splitlines(), catalog_root, domains, fillers, vendors)
        all_findings.extend(findings)
        if fields_report is None and len(files) == 1:
            fields_report = fields

    seen = set()
    unique_findings = []
    for f in all_findings:
        key = (f["file"], f["line"], f["code"], f["message"])
        if key not in seen:
            seen.add(key)
            unique_findings.append(f)

    blockers = sum(1 for f in unique_findings if f["severity"] == "BLOCKER")
    warnings = sum(1 for f in unique_findings if f["severity"] == "WARNING")
    info = sum(1 for f in unique_findings if f["severity"] == "INFO")
    verdict = "BLOCKED" if blockers else "PASS"
    exit_code = 0 if args.dry_run or verdict == "PASS" else 1

    report = {
        "target": str(target),
        "dry_run": args.dry_run,
        "fields": fields_report,
        "findings": unique_findings,
        "counts": {"findings": len(unique_findings), "blockers": blockers, "warnings": warnings, "info": info},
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
