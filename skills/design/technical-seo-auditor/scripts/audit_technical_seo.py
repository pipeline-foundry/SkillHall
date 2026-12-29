#!/usr/bin/env python3
"""audit_technical_seo.py

Deterministic, standard-library-only verifier for technical SEO audit
deliverable specs. Implements the BLOCKER checks of
references/technical-seo-rubric.md.

The target is a Markdown/HTML deliverable spec (or a directory of spec files
concatenated). The verifier checks concrete metadata declarations, OpenGraph
and Twitter tags, JSON-LD serialization, robots.txt and sitemap.xml snippets,
non-JS fallback, subpath-safe asset paths, UTF-8 BOM, and unresolved
TBD/TODO/FIXME placeholders. It never touches the network and never mutates
the target.

CLI: python audit_technical_seo.py <target> [--format {text,json}] [--dry-run]

Exit codes: 0 = PASS (no blockers); 1 = FAIL (fail-closed on any blocker);
            2 = usage error. --dry-run is a no-op because the audit is
read-only. Python 3.10+, stdlib only, no network.
"""

import argparse
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from typing import Dict, List, Optional, Tuple

BOM = b"\xef\xbb\xbf"
PLACEHOLDER_RE = re.compile(r"(?i)\b(tbd|todo|fixme)\b")
META_TAG_RE = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
ATTR_RE = re.compile(r"([a-zA-Z_:][-a-zA-Z0-9_:.]*)\s*=\s*[\"']([^\"']*)[\"']")
LINK_TAG_RE = re.compile(r"<link\b[^>]*>", re.IGNORECASE)
SCRIPT_OPEN_RE = re.compile(
    r"<script\b[^>]*\btype\s*=\s*[\"']application/ld\+json[\"'][^>]*>",
    re.IGNORECASE,
)
SCRIPT_CLOSE_RE = re.compile(r"</script\s*>", re.IGNORECASE)
TITLE_RE = re.compile(r"<title\b[^>]*>(.*?)</title\s*>", re.IGNORECASE | re.DOTALL)
HTML_LANG_RE = re.compile(r"<html\b[^>]*\blang\s*=\s*[\"']([a-zA-Z]{2}(?:-[a-zA-Z0-9]+)*)[\"']", re.IGNORECASE)
NOSCRIPT_RE = re.compile(r"<noscript\b[^>]*>(.*?)</noscript\s*>", re.IGNORECASE | re.DOTALL)
ROBOTS_SITEMAP_RE = re.compile(r"(?im)^\s*Sitemap\s*:\s*(\S+)\s*$")
ROBOTS_UA_RE = re.compile(r"(?im)^\s*User-agent\s*:\s*\S+")
SITEMAP_BLOCK_RE = re.compile(r"<urlset\b[^>]*>.*?</urlset\s*>", re.IGNORECASE | re.DOTALL)
BASE_URL_RE = re.compile(
    r"(?im)^\s*[-*]?\s*(?:canonical\s+base\s+url|base\s+url)\s*:\s*`?([^\s`]+)`?"
)
SUBPATH_RE = re.compile(
    r"(?im)^\s*[-*]?\s*(?:deployment\s+path|subpath)\s*:\s*`?([^\s`]+)`?"
)
ROOT_RELATIVE_RE = re.compile(r"""(?:src|href)\s*=\s*["'](/[^/"'][^"']*)["']""", re.IGNORECASE)
FETCH_ROOT_RELATIVE_RE = re.compile(r"""fetch\(\s*["'](/[^/"'][^"']*)["']""", re.IGNORECASE)
HTTPS_URL_RE = re.compile(r"^https://[a-z0-9.-]+\.[a-z]{2,}(?::\d+)?(?:/\S*)?$", re.IGNORECASE)
ORIGIN_RE = re.compile(r"^(https?://[^/]+)", re.IGNORECASE)

ALLOWED_SCHEMA_TYPES = {"WebSite", "DataCatalog", "ItemList"}

REQUIRED_SECTIONS: List[Tuple[str, str, str]] = [
    ("missing-scope-base-url-section", r"(?im)^#{1,6}\s+.*\b(scope|base\s+url)\b",
     "no scope and canonical base URL section"),
    ("missing-findings-section", r"(?im)^#{1,6}\s+.*\bfindings\b",
     "no findings section"),
    ("missing-crawlability-section", r"(?im)^#{1,6}\s+.*\b(crawlability|structured\s+data)\b",
     "no crawlability and structured data checklist section"),
    ("missing-verification-evidence-section", r"(?im)^#{1,6}\s+.*\bverification\s+evidence\b",
     "no verification evidence section"),
    ("missing-escalations-section", r"(?im)^#{1,6}\s+.*\b(escalations?|risks?)\b",
     "no escalations and risks section"),
    ("missing-next-step-section", r"(?im)^#{1,6}\s+.*\bnext\s+step\b",
     "no next step section"),
]


def _finding(filename: str, line: int, check: str, detail: str, blocker: bool = True) -> Dict:
    return {
        "file": filename,
        "line": line,
        "check": check,
        "detail": detail,
        "severity": "BLOCKER" if blocker else "WARN",
        "blocker": blocker,
    }


def _line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _parse_attrs(tag: str) -> Dict[str, str]:
    attrs: Dict[str, str] = {}
    for match in ATTR_RE.finditer(tag):
        attrs[match.group(1).lower()] = match.group(2)
    return attrs


def _meta_map(text: str) -> Dict[str, str]:
    metas: Dict[str, str] = {}
    for match in META_TAG_RE.finditer(text):
        attrs = _parse_attrs(match.group(0))
        key = attrs.get("property") or attrs.get("name")
        if key and "content" in attrs:
            metas.setdefault(key.lower(), attrs["content"])
    return metas


def _links(text: str) -> List[Dict[str, str]]:
    return [_parse_attrs(match.group(0)) for match in LINK_TAG_RE.finditer(text)]


def _clean_url(value: str) -> str:
    return value.strip().strip("`'\"<>()[]").rstrip(".,;)")


def _origin(url: str) -> Optional[str]:
    match = ORIGIN_RE.match(url)
    if not match:
        return None
    return match.group(1).lower()


def _schema_types(payload: object) -> List[str]:
    types: List[str] = []
    if isinstance(payload, dict):
        raw_type = payload.get("@type")
        if isinstance(raw_type, str):
            types.append(raw_type)
        elif isinstance(raw_type, list):
            types.extend(str(item) for item in raw_type)
        graph = payload.get("@graph")
        if isinstance(graph, list):
            for node in graph:
                types.extend(_schema_types(node))
    elif isinstance(payload, list):
        for node in payload:
            types.extend(_schema_types(node))
    return types


def audit_text(text: str, filename: str) -> List[Dict]:
    findings: List[Dict] = []

    for match in PLACEHOLDER_RE.finditer(text):
        findings.append(
            _finding(
                filename,
                _line_of(text, match.start()),
                "placeholder",
                "unresolved placeholder '%s'" % match.group(0).lower(),
            )
        )

    for check, pattern, detail in REQUIRED_SECTIONS:
        if not re.search(pattern, text):
            findings.append(_finding(filename, 1, check, detail))

    metas = _meta_map(text)
    links = _links(text)

    base_match = BASE_URL_RE.search(text)
    base_url = _clean_url(base_match.group(1)) if base_match else ""
    canonical_links = [link for link in links if "canonical" in link.get("rel", "").lower().split()]
    canonical_href = _clean_url(canonical_links[0].get("href", "")) if canonical_links else ""
    if not base_url and canonical_href:
        base_url = canonical_href

    if not base_url:
        findings.append(
            _finding(filename, 1, "missing-canonical-base-url",
                     "no canonical public base URL declared; absolute URLs cannot be verified")
        )
    elif not base_url.lower().startswith("https://"):
        findings.append(
            _finding(filename, 1, "insecure-base-url",
                     "canonical base URL must be absolute HTTPS: %s" % base_url)
        )
    elif not HTTPS_URL_RE.match(base_url):
        findings.append(
            _finding(filename, 1, "invalid-base-url",
                     "canonical base URL is not a valid absolute HTTPS URL: %s" % base_url)
        )

    if not HTML_LANG_RE.search(text):
        findings.append(_finding(filename, 1, "missing-html-lang", "no <html lang=...> declaration"))

    title_match = TITLE_RE.search(text)
    if not title_match or not title_match.group(1).strip():
        findings.append(_finding(filename, 1, "missing-title", "no non-empty <title> element"))
    else:
        title = re.sub(r"\s+", " ", title_match.group(1)).strip()
        if not (50 <= len(title) <= 60):
            findings.append(
                _finding(filename, _line_of(text, title_match.start()), "title-length",
                         "<title> is %d chars (target 50-60)" % len(title), blocker=False)
            )

    description = metas.get("description", "").strip()
    if not description:
        findings.append(_finding(filename, 1, "missing-meta-description", "no <meta name=\"description\"> content"))
    elif not (120 <= len(description) <= 160):
        findings.append(
            _finding(filename, 1, "description-length",
                     "meta description is %d chars (target 120-160)" % len(description), blocker=False)
        )

    if not canonical_links:
        findings.append(_finding(filename, 1, "missing-canonical", "no <link rel=\"canonical\"> element"))
    else:
        if not canonical_href.lower().startswith("https://"):
            findings.append(
                _finding(filename, 1, "canonical-not-absolute",
                         "canonical href must be an absolute HTTPS URL: %s" % canonical_href)
            )
        elif base_url and _origin(canonical_href) != _origin(base_url):
            findings.append(
                _finding(filename, 1, "canonical-origin-mismatch",
                         "canonical origin %s differs from base origin %s"
                         % (_origin(canonical_href), _origin(base_url)))
            )

    if "robots" not in metas:
        findings.append(
            _finding(filename, 1, "missing-robots-directive",
                     "no <meta name=\"robots\"> directive declaring intentional indexing", blocker=False)
        )

    for key, label in (
        ("og:title", "og-title"),
        ("og:description", "og-description"),
        ("og:type", "og-type"),
        ("og:url", "og-url"),
        ("og:image", "og-image"),
    ):
        if not metas.get(key, "").strip():
            findings.append(_finding(filename, 1, "missing-%s" % label, "missing OpenGraph tag %s" % key))

    og_url = metas.get("og:url", "").strip()
    if og_url and not og_url.lower().startswith("https://"):
        findings.append(_finding(filename, 1, "og-url-not-absolute", "og:url must be an absolute HTTPS URL"))

    og_image = metas.get("og:image", "").strip()
    if og_image:
        lowered = og_image.lower().split("?", 1)[0]
        if lowered.endswith(".svg"):
            findings.append(
                _finding(filename, 1, "svg-og-image",
                         "og:image uses SVG (%s); major social crawlers require a raster PNG or JPEG" % og_image)
            )
        elif not re.search(r"\.(png|jpe?g)$", lowered):
            findings.append(
                _finding(filename, 1, "non-raster-og-image",
                         "og:image must be a raster PNG or JPEG asset: %s" % og_image)
            )

    for key, label, minimum in (("og:image:width", "og-image-width", 600),
                                ("og:image:height", "og-image-height", 315)):
        raw = metas.get(key, "").strip()
        if not raw:
            findings.append(_finding(filename, 1, "missing-%s" % label, "missing %s" % key))
            continue
        if not raw.isdigit() or int(raw) <= 0:
            findings.append(_finding(filename, 1, "invalid-%s" % label, "%s must be a positive integer: %s" % (key, raw)))
        elif int(raw) < minimum:
            findings.append(
                _finding(filename, 1, "small-%s" % label,
                         "%s is %s (recommended minimum %d)" % (key, raw, minimum), blocker=False)
            )

    if not metas.get("og:image:alt", "").strip():
        findings.append(_finding(filename, 1, "missing-og-image-alt", "missing og:image:alt description"))

    twitter_card = metas.get("twitter:card", "").strip().lower()
    if not twitter_card:
        findings.append(_finding(filename, 1, "missing-twitter-card", "missing <meta name=\"twitter:card\"> tag"))
    elif twitter_card != "summary_large_image":
        findings.append(
            _finding(filename, 1, "invalid-twitter-card",
                     "twitter:card must be summary_large_image, got %s" % twitter_card)
        )

    script_opens = list(SCRIPT_OPEN_RE.finditer(text))
    if not script_opens:
        findings.append(_finding(filename, 1, "missing-jsonld", "no application/ld+json script block found"))
    for index, open_match in enumerate(script_opens):
        region_end = script_opens[index + 1].start() if index + 1 < len(script_opens) else len(text)
        region = text[open_match.end():region_end]
        closes = list(SCRIPT_CLOSE_RE.finditer(region))
        if not closes:
            findings.append(
                _finding(filename, _line_of(text, open_match.start()), "invalid-jsonld",
                         "unterminated application/ld+json script block")
            )
            continue
        body = region[:closes[-1].start()]
        if len(closes) > 1 or re.search(r"</script", body, re.IGNORECASE):
            findings.append(
                _finding(filename, _line_of(text, open_match.start()), "jsonld-unescaped-script-close",
                         "unescaped </script> inside JSON-LD payload can break out of the script element")
            )
        if re.search(r"(?<!\\)</", body):
            findings.append(
                _finding(filename, _line_of(text, open_match.start()), "jsonld-unescaped-closing-tag",
                         "unescaped </ sequence in JSON-LD; serialize closing tags as <\\/")
            )
        try:
            payload = json.loads(body.strip())
        except (json.JSONDecodeError, ValueError) as exc:
            findings.append(
                _finding(filename, _line_of(text, open_match.start()), "invalid-jsonld",
                         "JSON-LD does not parse as strict JSON: %s" % exc)
            )
            continue
        if isinstance(payload, dict):
            context = payload.get("@context")
            context_text = json.dumps(context) if not isinstance(context, str) else context
            if "schema.org" not in context_text.lower():
                findings.append(
                    _finding(filename, _line_of(text, open_match.start()), "invalid-jsonld-context",
                             "JSON-LD @context does not reference schema.org")
                )
            types = _schema_types(payload)
            if not any(schema_type in ALLOWED_SCHEMA_TYPES for schema_type in types):
                findings.append(
                    _finding(filename, _line_of(text, open_match.start()), "unsupported-schema-type",
                             "JSON-LD @type must be one of WebSite, DataCatalog, or ItemList; got %s"
                             % (", ".join(types) or "none"))
                )
            if not str(payload.get("name", "")).strip():
                findings.append(
                    _finding(filename, _line_of(text, open_match.start()), "incomplete-jsonld",
                             "JSON-LD payload is missing a name property")
                )
            if "DataCatalog" in types and not str(payload.get("url", "")).strip():
                findings.append(
                    _finding(filename, _line_of(text, open_match.start()), "incomplete-jsonld",
                             "DataCatalog JSON-LD payload is missing a url property")
                )
        elif not isinstance(payload, list):
            findings.append(
                _finding(filename, _line_of(text, open_match.start()), "invalid-jsonld",
                         "JSON-LD payload must be a JSON object or array")
            )

    h1_count = len(re.findall(r"<h1\b", text, re.IGNORECASE))
    if h1_count != 1:
        findings.append(
            _finding(filename, 1, "invalid-h1-count",
                     "expected exactly one <h1> landmark, found %d" % h1_count)
        )

    noscript = NOSCRIPT_RE.search(text)
    if not noscript or not noscript.group(1).strip():
        findings.append(
            _finding(filename, 1, "missing-noscript-fallback",
                     "no non-empty <noscript> static content fallback for JS-hydrated pages")
        )

    sitemap_decl = ROBOTS_SITEMAP_RE.search(text)
    if not sitemap_decl:
        findings.append(
            _finding(filename, 1, "missing-robots-sitemap",
                     "robots.txt declares no Sitemap: URL")
        )
    else:
        sitemap_url = _clean_url(sitemap_decl.group(1))
        if not sitemap_url.lower().startswith("https://"):
            findings.append(
                _finding(filename, _line_of(text, sitemap_decl.start()), "invalid-robots-sitemap-url",
                         "robots.txt Sitemap URL must be absolute HTTPS: %s" % sitemap_url)
            )
    if not ROBOTS_UA_RE.search(text):
        findings.append(
            _finding(filename, 1, "missing-robots-user-agent",
                     "robots.txt snippet declares no User-agent line", blocker=False)
        )

    sitemap_block = SITEMAP_BLOCK_RE.search(text)
    if not sitemap_block:
        findings.append(_finding(filename, 1, "missing-sitemap-xml", "no <urlset> sitemap.xml block found"))
    else:
        snippet = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", sitemap_block.group(0))
        try:
            root = ET.fromstring(snippet)
        except ET.ParseError as exc:
            findings.append(
                _finding(filename, _line_of(text, sitemap_block.start()), "invalid-sitemap-xml",
                         "sitemap.xml is not well-formed XML: %s" % exc)
            )
        else:
            locs: List[str] = []
            for elem in root.iter():
                tag = elem.tag.rsplit("}", 1)[-1].lower()
                if tag == "loc" and elem.text and elem.text.strip():
                    locs.append(elem.text.strip())
            if not locs:
                findings.append(
                    _finding(filename, _line_of(text, sitemap_block.start()), "missing-sitemap-loc",
                             "sitemap.xml contains no <loc> entries")
                )
            for loc in locs:
                if not loc.lower().startswith("https://"):
                    findings.append(
                        _finding(filename, _line_of(text, sitemap_block.start()), "invalid-sitemap-loc",
                                 "sitemap <loc> must be an absolute HTTPS URL: %s" % loc)
                    )
                elif base_url and _origin(loc) != _origin(base_url):
                    findings.append(
                        _finding(filename, _line_of(text, sitemap_block.start()), "sitemap-loc-origin-mismatch",
                                 "sitemap <loc> origin %s differs from base origin %s"
                                 % (_origin(loc), _origin(base_url)), blocker=False)
                    )

    subpath_match = SUBPATH_RE.search(text)
    subpath = _clean_url(subpath_match.group(1)) if subpath_match else ""
    if subpath and subpath != "/":
        root_rel = sorted(set(ROOT_RELATIVE_RE.findall(text) + FETCH_ROOT_RELATIVE_RE.findall(text)))
        if root_rel:
            findings.append(
                _finding(filename, 1, "root-relative-subpath-asset",
                         "root-relative runtime path(s) %s break under subpath hosting %s"
                         % (", ".join(root_rel[:5]), subpath))
            )

    for link in links:
        rel = link.get("rel", "").lower().split()
        href = link.get("href", "").strip()
        if "stylesheet" in rel and re.match(r"(?i)^https?://", href):
            findings.append(
                _finding(filename, 1, "external-render-blocking-css",
                         "render-blocking external stylesheet: %s" % href, blocker=False)
            )

    return findings


def read_file(full: str) -> Tuple[Optional[str], List[Dict]]:
    findings: List[Dict] = []
    try:
        with open(full, "rb") as handle:
            raw = handle.read()
    except OSError:
        findings.append(_finding(full, 1, "unreadable-file", "could not read file: %s" % full))
        return None, findings
    if raw.startswith(BOM):
        findings.append(_finding(full, 1, "utf8-bom", "file contains UTF-8 BOM; must be UTF-8 without BOM"))
        raw = raw[3:]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        findings.append(_finding(full, 1, "invalid-utf8", "invalid UTF-8 encoding: %s" % exc))
        return None, findings
    return text, findings


def audit_path(path: str) -> Tuple[List[Dict], int]:
    findings: List[Dict] = []
    files_audited = 0
    if os.path.isdir(path):
        suffixes = (".md", ".html", ".htm", ".txt", ".xml")
        names = sorted(name for name in os.listdir(path) if name.lower().endswith(suffixes))
        if not names:
            findings.append(
                _finding(path, 1, "no-auditable-files",
                         "directory contains no auditable spec files: %s" % path)
            )
            return findings, 0
        parts: List[str] = []
        for name in names:
            full = os.path.join(path, name)
            if not os.path.isfile(full):
                continue
            text, file_findings = read_file(full)
            findings.extend(file_findings)
            if text is not None:
                parts.append(text)
                files_audited += 1
        if parts:
            findings.extend(audit_text("\n\n".join(parts), path))
    else:
        if not os.path.exists(path):
            findings.append(_finding(path, 1, "target-missing", "target does not exist: %s" % path))
            return findings, 0
        text, file_findings = read_file(path)
        findings.extend(file_findings)
        if text is not None:
            files_audited = 1
            findings.extend(audit_text(text, path))
    return findings, files_audited


def render_text(findings: List[Dict], target: str, dry_run: bool) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    advisories = [item for item in findings if not item.get("blocker")]
    lines = [
        "TECHNICAL SEO AUDIT - audit_technical_seo.py",
        "Target: %s" % target,
        "Dry run: %s" % dry_run,
        "",
    ]
    if blockers:
        lines.append("RESULT: FAIL - %d blocker(s), %d advisor%s"
                     % (len(blockers), len(advisories), "y" if len(advisories) == 1 else "ies"))
    else:
        lines.append("RESULT: PASS - no blockers found (%d advisor%s)"
                     % (len(advisories), "y" if len(advisories) == 1 else "ies"))
    lines.append("")
    if blockers:
        lines.append("Blockers:")
        for number, item in enumerate(blockers, 1):
            lines.append("  %d. [%s] %s:%d - %s"
                         % (number, item["check"], item["file"], item.get("line", 1), item["detail"]))
        lines.append("")
    if advisories:
        lines.append("Advisories:")
        for number, item in enumerate(advisories, 1):
            lines.append("  %d. [%s] %s:%d - %s"
                         % (number, item["check"], item["file"], item.get("line", 1), item["detail"]))
        lines.append("")
    return "\n".join(lines)


def render_json(findings: List[Dict], target: str, dry_run: bool, files_audited: int) -> str:
    blockers = [item for item in findings if item.get("blocker")]
    advisories = [item for item in findings if not item.get("blocker")]
    payload = {
        "tool": "audit_technical_seo.py",
        "target": os.path.abspath(target),
        "dry_run": dry_run,
        "result": "FAIL" if blockers else "PASS",
        "blockers": len(blockers),
        "advisories": len(advisories),
        "files_audited": files_audited,
        "findings": findings,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(prog="audit_technical_seo.py")
    parser.add_argument("target")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    findings, files_audited = audit_path(args.target)
    if args.format == "json":
        print(render_json(findings, args.target, args.dry_run, files_audited))
    else:
        print(render_text(findings, args.target, args.dry_run))
    return 1 if any(item.get("blocker") for item in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
