# Technical SEO Audit - CommonGround Static Registry

## Scope and Base URL
- Files inspected: site/index.html, site/robots.txt, site/sitemap.xml
- Canonical base URL: https://example.org/registry/
- Rendering mode: JS-hydrated static catalog
- Deployment path: /registry/
- Runtime status: [STATIC-ONLY]

## Metadata Spec

```html
<!doctype html>
<html lang="en">
<head>
  <title>CommonGround Research Registry - Open Dataset Catalog</title>
  <meta name="description" content="Browse curated open research datasets and public catalog entries maintained by CommonGround for reproducible research discovery.">
  <link rel="canonical" href="https://example.org/registry/">
  <meta name="robots" content="index,follow">
  <meta property="og:title" content="CommonGround Research Registry">
  <meta property="og:description" content="Curated open research datasets and public catalog entries.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://example.org/registry/">
  <meta property="og:image" content="https://example.org/registry/assets/preview.png">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="CommonGround Research Registry catalog preview">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="stylesheet" href="assets/app.css">
  <script src="assets/app.js" defer></script>
  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "DataCatalog",
    "name": "CommonGround Research Registry",
    "url": "https://example.org/registry/",
    "description": "Open dataset catalog with escaped close tag <\/script>."
  }
  </script>
</head>
<body>
  <h1>CommonGround Research Registry</h1>
  <noscript><p>Static catalog index: <a href="datasets/alpha.html">Alpha Dataset</a></p></noscript>
</body>
</html>
```

## Crawlability and Structured Data Checklist

```text
robots.txt:
User-agent: *
Allow: /
Sitemap: https://example.org/registry/sitemap.xml
```

```xml
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>https://example.org/registry/</loc>
  </url>
</urlset>
```

- Metadata: PASS | Raster OpenGraph image: PASS | JSON-LD escaping: PASS
- robots.txt: PASS | sitemap.xml: PASS | noscript fallback: PASS | relative subpath assets: PASS

## Findings

| ID | Severity | Area / Rule | File:Line | Evidence | Minimal fix |
|---|---|---|---|---|---|
| none | [INFO-SEO] | All checks | site/index.html:1 | Spec matches rubric with relative runtime assets | none |

## Verification Evidence
- Command: python scripts/audit_technical_seo.py fixtures/seo-good.md --format text --dry-run
- Result: RESULT: PASS (0 blockers); live crawler checks [STATIC-ONLY]

## Escalations and Risks
- [STATIC-ONLY] Live HTTP headers and social crawler caches were not fetched; confirm after deployment.

## Next Step
- Deploy metadata spec and rerun the deterministic audit in CI.
