# Technical SEO Audit - Draft Catalog Page

## Scope and Base URL
- Files inspected: site/index.html
- Canonical base URL: http://example.org/registry/
- Rendering mode: JS-hydrated static catalog
- Deployment path: /registry/

## Metadata Spec

```html
<!doctype html>
<html>
<head>
  <title>Catalog</title>
  <meta property="og:title" content="Catalog">
  <meta property="og:description" content="Draft catalog page">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://example.org/registry/">
  <meta property="og:image" content="https://example.org/assets/card.svg">
  <link rel="stylesheet" href="/assets/app.css">
  <script src="/assets/app.js"></script>
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "DataCatalog",
    "name": "Draft Catalog",
    "description": "Broken </script> breakout </script> payload",
  }
  </script>
</head>
<body>
  <h1>Catalog</h1>
  <h1>Duplicate Heading</h1>
</body>
</html>
```

## Crawlability and Structured Data Checklist

```text
robots.txt:
User-agent: *
Disallow:
```

```xml
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://example.org/registry/</loc>
</urlset>
```

- Metadata: FAIL | Social preview: FAIL | JSON-LD: FAIL | Crawlability: FAIL

## Findings

| ID | Severity | Area / Rule | File:Line | Evidence | Minimal fix |
|---|---|---|---|---|---|
| SEO-1 | [BLOCKER-SEO] | Social preview | site/index.html:1 | og:image is SVG | Replace with raster PNG |

## Verification Evidence
- TODO: rerun deterministic verifier after fixes

## Escalations and Risks
- STOP: canonical base URL is HTTP and meta description is missing.

## Next Step
- Replace SVG image and rerun verifier.
