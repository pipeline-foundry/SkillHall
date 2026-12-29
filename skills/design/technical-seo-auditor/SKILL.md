---
name: technical-seo-auditor
description: Audit and optimize static and client-rendered web deliverables for search engine and social crawler discoverability, including canonical metadata, raster OpenGraph and Twitter cards, safely serialized JSON-LD structured data, robots.txt and XML sitemaps, non-JS fallback content, and subpath-safe asset hygiene. Use when reviewing HTML templates, build outputs, social preview metadata, structured data blocks, or crawl configuration. Do not use for keyword stuffing, paid ad campaigns, link-building outreach, or long-form marketing copywriting.
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Technical SEO Auditor

Honest status: Layer-1 static contract with verifier-backed depth (deterministic verifier `scripts/audit_technical_seo.py`, domain rubric `references/technical-seo-rubric.md`, and good/bad fixtures). Empirical effectiveness is unmeasured; this revision carries no empirical verification badge.

Audit and optimize static and client-rendered web pages for search engine and social crawler discoverability. Ground every finding in exact file paths, line ranges, tag selectors, and deterministic verification evidence.

## Inputs Expected

- Target web files (HTML templates, static output pages, build generators, robots.txt, sitemap.xml, social image assets) or a technical SEO deliverable spec Markdown file.
- Canonical public site base URL as an absolute HTTPS origin/path, required for canonical, og:url, og:image, robots.txt Sitemap, and sitemap.xml loc entries.
- Deployment path assumptions (root domain or subpath prefix such as /registry/) and rendering mode (static HTML or JS-hydrated).
- Optional brand or schema preferences (WebSite, DataCatalog, ItemList) and title conventions.

## Abstract Capability Contract

- `list_workspace` to enumerate HTML templates, generated pages, crawl files, and social preview assets in scope.
- `read_target` to inspect metadata tags, JSON-LD blocks, robots.txt, sitemap.xml, and build scripts with line numbers.
- `search_corpus` to locate meta tags, canonical links, og:image paths, application/ld+json blocks, headings, and external URLs.
- `check_ref` to validate title/description ranges, Schema.org types, XML well-formedness, escaping rules, and asset paths.
- `propose_diff` to prepare minimal patches for metadata, social tags, structured data, or relative asset paths.
- `write_artifact` to generate missing crawl files (robots.txt, sitemap.xml) or static fallback output only when authorized.
- `run_verifier` to execute `scripts/audit_technical_seo.py` and record deterministic findings or pending checks.
- `verify_state` to assert zero blocker defects, valid escaping, and subpath-safe relative runtime references.
- `emit_report` to deliver the structured technical SEO audit report with severity and evidence.

## Execution Protocol

1. Inventory templates, generated HTML, crawl files, and image assets; locate existing meta, canonical, OpenGraph, and JSON-LD declarations. Record the confirmed canonical base URL and subpath; if absent, STOP before generating absolute URLs.
2. Audit core metadata: verify `<html lang>`, a unique 50-60 character `<title>`, a 120-160 character `<meta name="description">`, an absolute HTTPS `<link rel="canonical">` on the base origin, an intentional `<meta name="robots">` directive, and exactly one `<h1>`.
3. Audit social preview cards: require og:title, og:description, og:type, og:url, and a raster PNG or JPEG og:image (reject SVG) with og:image:width, og:image:height, og:image:alt, plus twitter:card=summary_large_image.
4. Audit structured data: parse every `application/ld+json` block as strict JSON, require schema.org @context and WebSite, DataCatalog, or ItemList @type, require name and DataCatalog url, and confirm closing tags inside strings are escaped as `<\/` (never raw `</script>` or unescaped `</`).
5. Audit crawlability and non-JS fallback: verify robots.txt declares an absolute HTTPS Sitemap URL on the base origin, sitemap.xml parses as well-formed XML with HTTPS loc entries, heading order is coherent, and JS-hydrated catalogs ship a non-empty build-time `<noscript>` static fallback with crawlable links.
6. Audit subpath and performance hygiene: keep runtime CSS, JS, and API fetch paths relative under subpath hosting; flag root-relative /asset paths and render-blocking external CDN stylesheets; record each finding with file:line, observed value, violated rule, severity (`[BLOCKER-SEO]`, `[WARN-SEO]`, `[INFO-SEO]`), and minimal fix.
7. Write the deliverable with the exact sections of the Output Contract, then run the deterministic verifier and paste its result.

## Failure Modes / Anti-Patterns

- Missing canonical base URL or invented placeholder domain in canonical, og:url, robots Sitemap, or sitemap loc: STOP, no guessed origin.
- SVG-only og:image or missing width, height, alt, or twitter:card: rich social previews fail silently.
- Unescaped `</script>` or `</` inside JSON-LD strings, trailing commas, or unknown schema types: script breakout or invalid JSON.
- Missing meta description, relative canonical, multiple or zero h1 elements, or malformed sitemap XML.
- Root-relative runtime asset paths under a subpath deployment like /registry/.
- Keyword stuffing, cloaking, fabricated metrics, or fake review/rating schema presented as optimization.
- Leaving TBD, TODO, or FIXME placeholders, or a UTF-8 BOM, in a deliverable presented as final.

## Worked Example

Raw brief: "Audit our static registry at https://example.org/registry/ (subpath hosting, JS-hydrated catalog). Its page title is short, meta description is missing, assets load from /assets/app.css, social image is preview.svg, JSON-LD has a trailing comma and raw script close, and there is no noscript fallback."

Deliverable excerpt: Scope records base URL https://example.org/registry/, rendering JS-hydrated, deployment path /registry/, evidence STATIC-ONLY. Metadata spec declares lang=en, a 53-character title, a 120-160 character description, canonical https://example.org/registry/, robots index,follow, all OpenGraph tags with a raster PNG card (1200x630, alt text), and twitter:card=summary_large_image. Structured data uses a DataCatalog block with escaped `<\/script>` sequence and valid JSON. Crawlability includes robots.txt with absolute Sitemap URL, well-formed sitemap.xml with HTTPS loc, one h1, and a noscript static links fallback. Runtime CSS and JS use relative assets/app.css and assets/app.js.

Fixture check: given `fixtures/seo-good.md` the verifier emits `RESULT: PASS` with 0 blockers and exit code 0. Given `fixtures/seo-bad.md` (SVG og:image, missing description/canonical/twitter card/dimensions, invalid and unescaped JSON-LD, malformed sitemap, root-relative subpath asset, TODO placeholder) it emits `RESULT: FAIL` with blockers such as `svg-og-image`, `missing-meta-description`, `missing-canonical`, `missing-twitter-card`, `invalid-jsonld`, `jsonld-unescaped-script-close`, `invalid-sitemap-xml`, `root-relative-subpath-asset`, and `placeholder`, exit code 1.

## Output Contract

```markdown
## Technical SEO audit

### Scope and base URL
- Files inspected, canonical base URL, rendering mode, deployment subpath, and STATIC-ONLY marker

### Findings
| ID | Severity | Area / Rule | File:Line | Evidence | Minimal fix |
|---|---|---|---|---|---|

### Crawlability and structured data checklist
- Metadata / OpenGraph raster image / JSON-LD escaping / robots.txt / sitemap.xml / noscript fallback / subpath hygiene

### Verification evidence
- Exact verifier command and raw PASS/FAIL result, or STATIC-ONLY notes

### Escalations and risks
- STOP, ESCALATE, or UNCERTAIN items, or none

### Next step
- One concrete action
```

## Verification Before Finishing

- Run `python scripts/audit_technical_seo.py <deliverable.md> --format text --dry-run` and confirm exit code 0, `RESULT: PASS`, zero blockers, no placeholders, and UTF-8 no BOM.
- Re-run with `--format json` for machine-readable findings; treat any blocker as fail-closed and fix before delivery.
- Smoke-test the shipped fixtures: `fixtures/seo-good.md` must exit 0 and `fixtures/seo-bad.md` must exit 1.
- Confirm every cited path exists: `scripts/audit_technical_seo.py`, `references/technical-seo-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`, `fixtures/seo-good.md`, `fixtures/seo-bad.md`.

## STOP / Escalate Rules

- STOP if the canonical public site base URL is missing; do not invent placeholder URLs for canonical, og:url, robots.txt, or sitemap.xml.
- STOP if fake metrics, fabricated review/rating schema, cloaking, or keyword stuffing are requested.
- STOP if no HTML templates, build outputs, crawl files, or deliverable spec exist in scope.
- ESCALATE if hosting headers, redirects, or CDN rules block crawler access outside owned repository paths; use payload `[ESCALATE] REASON: <text> | BLOCKED_STEP: <n> | EVIDENCE: <raw refs> | REQUIRED_DECISION: <text>`.
- Halt and flag any unresolvable blocker rather than shipping a failing spec.

## Degraded-Mode Fallback

- If live HTTP status, robots directives, or social-card scrapers cannot be queried, run deterministic static parsing and tag live crawler checks `[STATIC-ONLY]`, listing manual preview checks required after deployment.
- If raster image dimensions cannot be inspected without image libraries, mark dimension verification `[UNCERTAIN]` and cite the asset path rather than guessing.
- If compact table rendering fails, emit tagged lines `FINDING: <id> | SEV: <sev> | LOC: <file:line> | RULE: <rule> | FIX: <fix>`.
- After lost session context or compaction, re-read the supplied deliverable and current decisions before continuing; then re-run the verifier to re-anchor state.

## Gotchas

- The verifier checks the delivered spec text; a finding table claiming "raster PNG" while og:image still points to .svg fails the deterministic check.
- An escaped `<\/script>` inside JSON-LD is valid JSON; raw `</script>` truncates the script element in browsers and fails closed.
- Root-relative /assets paths pass on a root domain but break silently under subpath hosting.
