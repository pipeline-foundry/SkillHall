# Technical SEO Rubric

## Table of Contents

- [1. Core Metadata Rules](#1-core-metadata-rules)
- [2. Social Preview Card Rules](#2-social-preview-card-rules)
- [3. Structured Data Rules](#3-structured-data-rules)
- [4. Crawlability and Subpath Rules](#4-crawlability-and-subpath-rules)
- [5. Severity Classes](#5-severity-classes)
- [6. Failure Modes and Anti-Patterns](#6-failure-modes-and-antipatterns)
- [7. Edge Cases](#7-edge-cases)

## 1. Core Metadata Rules

- Every page declares `<html lang="...">` with a valid BCP-47 language tag.
- One unique `<title>` of 50-60 characters; one `<meta name="description">` of 120-160 characters.
- Canonical link is absolute HTTPS and shares the confirmed base origin; no invented placeholder domains.
- `<meta name="robots">` states an intentional directive (index,follow or explicit noindex).
- Exactly one semantic `<h1>` per page; headings remain in order.
- Missing title, missing description, missing canonical, or missing base URL is a BLOCKER.
- Title/description length outliers and absent robots directive are WARN unless they break indexing intent.

## 2. Social Preview Card Rules

- OpenGraph tags present: og:title, og:description, og:type, og:url, og:image.
- og:image must be a raster PNG or JPEG asset, never SVG; social crawlers ignore SVG previews.
- og:image:width, og:image:height (at least 600x315; prefer 1200x630), and og:image:alt are required.
- Twitter card declares twitter:card=summary_large_image.
- og:url is absolute HTTPS and matches the canonical base origin.
- SVG og:image, missing raster image, missing dimensions, or missing alt are BLOCKERs.

## 3. Structured Data Rules

- Every application/ld+json block parses as strict JSON and declares @context schema.org.
- Supported @type values: WebSite, DataCatalog, ItemList; DataCatalog includes name and url.
- Closing tags inside JSON-LD strings are escaped (a backslash before the slash, as in <\/script>) to prevent script-tag breakout.
- Unescaped closing script tags or closing-tag sequences, trailing commas, unknown schema type, or missing name/url are BLOCKERs.
- Never fabricate rating, review, price, or metric values in structured data.
- Do not claim schema types or properties the page does not visibly provide.

## 4. Crawlability and Subpath Rules

- robots.txt includes User-agent and an absolute HTTPS Sitemap: URL matching the canonical base.
- sitemap.xml is well-formed XML with a urlset root and absolute HTTPS loc entries on the base origin.
- JS-hydrated catalogs ship a build-time non-empty `<noscript>` static fallback with crawlable links.
- Runtime CSS, JS, and API fetch paths are relative under subpath hosting; root-relative paths break.
- Render-blocking external CDN stylesheets are WARN; remove or self-host when feasible.
- A missing robots.txt Sitemap URL, malformed sitemap.xml, missing noscript fallback, or root-relative runtime asset under a subpath is a BLOCKER.
- UTF-8 BOM and unresolved TBD, TODO, or FIXME placeholders anywhere in the deliverable are BLOCKERs.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing base URL, missing canonical/title/description, SVG or missing og:image, missing OG dimensions/alt, missing Twitter card, invalid or unescaped JSON-LD, missing robots Sitemap, malformed sitemap XML, invalid h1 count, missing noscript fallback, root-relative asset under subpath, BOM, placeholder | FAIL: exit 1, do not publish |
| WARN | Title or description outside length range, absent robots meta directive, undersized OG image, sitemap loc origin mismatch, external render-blocking CSS | Advisory: fix before release, exit stays 0 when no blockers |
| INFO | Naming, ordering, or documentation polish | No gate |

## 6. Failure Modes and Anti-Patterns

- Inventing a base URL or canonical domain when none is configured: STOP instead.
- Shipping an SVG-only og:image or omitting width, height, and alt; previews fail silently.
- Embedding raw closing script tags or unescaped closing-tag sequences in JSON-LD strings; script breakout and invalid JSON.
- Treating keyword stuffing, cloaking, fake review schema, or fabricated metrics as optimization.
- Generating a sitemap with relative loc entries or listing pages outside the confirmed origin.
- Copying root-relative /assets paths into a subpath deployment like /registry/.
- Leaving TODO or TBD placeholders in a deliverable spec presented as finished.

## 7. Edge Cases

- Missing canonical base URL: stop artifact generation, report BLOCKER, request confirmed HTTPS origin.
- JS-hydrated catalog without build-time noscript content: block until static links are emitted.
- Subpath deployment: check every src, href, and fetch path for a leading single slash.
- Multiple locale variants: each locale page needs its own canonical, absolute og:url, and lang tag.
- Static-only audit without network: mark live header and social-crawler checks STATIC-ONLY.
- Directory target: concatenate spec files, flag BOM or placeholders in any file, and audit as one bundle.
