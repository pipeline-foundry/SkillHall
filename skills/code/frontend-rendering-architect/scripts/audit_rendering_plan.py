#!/usr/bin/env python3
"""Deterministic verifier for per-route rendering and hydration plans.

Audits a delivered plan against the Layer-1 contract in
references/rendering-mode-rubric.md: route inventory, an explicit rendering mode
per route, cache isolation for personalized output, server-scoped auth data,
hydration boundaries, failure states, a verification plan, and file hygiene
(UTF-8 without BOM, no unresolved placeholders).

No network access, no third-party packages, no writes to the target.
Exit codes: 0 = PASS, 1 = one or more BLOCKER findings, 2 = usage or I/O error.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

BLOCKER = "BLOCKER"
WARN = "WARN"
INFO = "INFO"

PLACEHOLDER_RE = re.compile(r"\b(TBD|TODO|FIXME|XXX|PLACEHOLDER|TKTK)\b")
ROUTE_PATH_RE = re.compile(
    r"(?<![\w])/(?:[A-Za-z0-9_\-\.:]|\{[A-Za-z0-9_]+\})+(?![\w])"
)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
SCOPE_HEADING_RE = re.compile(r"(?i)(route|inventory|matrix|surfaces|pages)")

RENDERING_MODES: Tuple[Tuple[str, str], ...] = (
    ("revalidated-static", r"\b(isr|incremental static|revalidat\w*|stale-while-revalidate)\b"),
    ("streaming-ssr", r"\bstream\w*\b"),
    ("static", r"\b(static|ssg|prebuilt|build[- ]time|generated at build)\b"),
    ("server-rendered", r"\b(ssr|server[- ]rendered|server[- ]side render\w*|server render\w*|per request|request[- ]time)\b"),
    ("client-rendered", r"\b(csr|client[- ]rendered|client[- ]side render\w*|client[- ]only|browser[- ]only)\b"),
    ("hybrid", r"\b(hybrid|island\w*|partial prerender\w*)\b"),
)

CACHE_ISOLATION = (
    r"cache key|cache-key|vary|no-store|never cache|do not cache|not cached|"
    r"by tenant|tenant key|per-user key|per-tenant|keyed by user"
)
AUTH_TRIGGER = r"\b(auth|authn|authz|session|cookie|login|signed-in|bearer|credential\w*)\b"
AUTH_SERVER_SCOPE = (
    r"server[- ]side|server[- ]only|request[- ]scoped|request scoped|httponly|"
    r"never (send|ship|expose)d?|not trusted in the browser|behind the gateway"
)
HYDRATION_TRIGGER = r"\b(interactive|hydrat\w*|filter|toggle|widget|client component\w*)\b"
HYDRATION_BOUNDARY = (
    r"hydration boundary|client island|island\w*|hydrated client|client component\w*|"
    r"mismatch|hydrate\w* only|boundary around"
)
FAILURE_STATES: Tuple[str, ...] = (
    r"error boundar\w*",
    r"error state",
    r"loading (state|skeleton|placeholder)",
    r"skeleton",
    r"not[- ]found",
    r"slow[- ]data|slow (response|service|api)",
    r"retry",
    r"partial failure",
)
VERIFICATION_TRIGGER = r"\b(verif\w*|evidence|assert\w*|checked by|tested by)\b"
REJECTED_ALTERNATIVE = r"\b(reject\w*|instead of|rather than|alternative)\b"
PROVISIONAL_LABEL = r"\b(assumption\w*|provisional\w*|pending|unverified)\b"


@dataclass
class Finding:
    code: str
    severity: str
    message: str


def _has(pattern: str, text: str) -> bool:
    return re.search(pattern, text, re.IGNORECASE | re.MULTILINE) is not None


def detect_modes(line: str) -> List[str]:
    return [mode for mode, pattern in RENDERING_MODES if re.search(pattern, line, re.IGNORECASE)]


def split_sections(text: str) -> List[Tuple[str, List[str]]]:
    sections: List[Tuple[str, List[str]]] = [("", [])]
    for line in text.splitlines():
        heading = HEADING_RE.match(line)
        if heading:
            sections.append((heading.group(2), []))
        else:
            sections[-1][1].append(line)
    return sections


def collect_routes(text: str) -> List[Tuple[str, List[str]]]:
    routes: List[Tuple[str, List[str]]] = []
    for title, lines in split_sections(text):
        if not title or not SCOPE_HEADING_RE.search(title):
            continue
        for line in lines:
            path = ROUTE_PATH_RE.search(line)
            if path:
                routes.append((path.group(0), detect_modes(line)))
    return routes


def audit_text(text: str) -> List[Finding]:
    findings: List[Finding] = []
    if not text.strip():
        findings.append(Finding("empty-document", BLOCKER, "Target file is empty; there is no rendering plan to audit."))
        return findings

    placeholders = sorted({match.group(0) for match in PLACEHOLDER_RE.finditer(text)})
    if placeholders:
        findings.append(
            Finding("unresolved-placeholder", BLOCKER, "Unresolved placeholder token(s): " + ", ".join(placeholders) + ".")
        )

    routes = collect_routes(text)
    if not routes:
        findings.append(
            Finding(
                "missing-route-inventory",
                BLOCKER,
                "No route inventory section with route paths was found; each route needs its own mode assignment.",
            )
        )
    unassigned = [path for path, modes in routes if not modes]
    if unassigned:
        findings.append(
            Finding(
                "route-without-rendering-mode",
                BLOCKER,
                "Route(s) without an explicit rendering mode: " + ", ".join(unassigned) + ".",
            )
        )

    if _has(r"\bcach(e|ed|es|ing)\b", text) and not _has(CACHE_ISOLATION, text):
        findings.append(
            Finding(
                "missing-cache-isolation",
                BLOCKER,
                "Caching is claimed but no cache key, vary dimension, or no-store rule separates personal or tenant output.",
            )
        )

    if _has(AUTH_TRIGGER, text) and not _has(AUTH_SERVER_SCOPE, text):
        findings.append(
            Finding(
                "auth-data-not-server-scoped",
                BLOCKER,
                "Authenticated or session data is planned without stating that it stays server-scoped and off shared caches.",
            )
        )

    if _has(HYDRATION_TRIGGER, text) and not _has(HYDRATION_BOUNDARY, text):
        findings.append(
            Finding(
                "missing-hydration-boundary",
                BLOCKER,
                "Interactive behaviour is planned without a hydration boundary or client island definition.",
            )
        )

    failure_hits = [pattern for pattern in FAILURE_STATES if _has(pattern, text)]
    if len(failure_hits) < 2:
        findings.append(
            Finding(
                "missing-failure-states",
                BLOCKER,
                "Fewer than two failure states are defined; loading, error, not-found, and slow-data behaviour must each be named.",
            )
        )

    if not _has(VERIFICATION_TRIGGER, text):
        findings.append(
            Finding(
                "missing-verification-plan",
                BLOCKER,
                "No verification or evidence step is described, so the plan cannot be checked before delivery.",
            )
        )

    if not _has(REJECTED_ALTERNATIVE, text):
        findings.append(
            Finding("missing-rejected-alternative", WARN, "No rejected alternative or rationale is recorded for any route.")
        )

    if not _has(PROVISIONAL_LABEL, text):
        findings.append(
            Finding("missing-provisional-labels", WARN, "No assumption or provisional label is present for unverified inputs.")
        )

    modes_used = sorted({mode for _path, modes in routes for mode in modes})
    findings.append(
        Finding(
            "route-summary",
            INFO,
            "Audited " + str(len(routes)) + " route entries; modes detected: " + (", ".join(modes_used) or "none") + ".",
        )
    )
    return findings


def read_target(path: Path) -> Tuple[Optional[str], List[Finding]]:
    findings: List[Finding] = []
    raw = path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        findings.append(Finding("utf8-bom", BLOCKER, "Target begins with a UTF-8 BOM; deliverables must be UTF-8 without BOM."))
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(Finding("invalid-encoding", BLOCKER, "Target is not valid UTF-8: " + str(exc) + "."))
        return None, findings
    return text, findings


def render_text(target: Path, findings: Sequence[Finding], dry_run: bool) -> None:
    blockers = [item for item in findings if item.severity == BLOCKER]
    warnings = [item for item in findings if item.severity == WARN]
    status = "FAIL" if blockers else "PASS"
    print("RESULT: " + status)
    print("TARGET: " + str(target))
    print("STATUS: " + status + " (blockers=" + str(len(blockers)) + ", warnings=" + str(len(warnings)) + ")")
    if dry_run:
        print("MODE: dry-run (read-only; the verifier never writes to the target)")
    for finding in findings:
        print("  [" + finding.severity + "] " + finding.code + ": " + finding.message)


def render_json(target: Path, findings: Sequence[Finding], dry_run: bool) -> None:
    blockers = [item for item in findings if item.severity == BLOCKER]
    warnings = [item for item in findings if item.severity == WARN]
    payload = {
        "target": str(target),
        "status": "FAIL" if blockers else "PASS",
        "result": "FAIL" if blockers else "PASS",
        "blocker_count": len(blockers),
        "warning_count": len(warnings),
        "dry_run": bool(dry_run),
        "findings": [asdict(item) for item in findings],
    }
    print(json.dumps(payload, indent=2))


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a per-route rendering and hydration plan.")
    parser.add_argument("target", help="Path to the rendering plan (Markdown or plain text)")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format")
    parser.add_argument("--dry-run", action="store_true", help="Read-only audit mode (default behaviour, accepted for CLI parity)")
    args = parser.parse_args(argv)

    target = Path(args.target)
    if not target.is_file():
        message = "Target not found: " + str(target)
        if args.format == "json":
            print(json.dumps({"target": str(target), "error": message}, indent=2))
        else:
            print("ERROR: " + message, file=sys.stderr)
        return 2

    text, findings = read_target(target)
    if text is not None:
        findings.extend(audit_text(text))

    if args.format == "json":
        render_json(target, findings, args.dry_run)
    else:
        render_text(target, findings, args.dry_run)

    return 1 if any(item.severity == BLOCKER for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
