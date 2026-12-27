# BlueDrift Campaign — Triangulated Assessment

Report date: 2026-09-15
Handling: TLP:CLEAR

## Sources

- Source A — Vendor1 blog (independent first-party telemetry, 4 victim incidents): https://vendor1.example.com/research/bluedrift
- Source B — Joint government advisory (separate victim telemetry, 6 incidents): https://agency-example.gov/advisories/bluedrift

## Echo control

- Source A and Source B are treated as independent sources; no vendor cites the other, so no echo cluster is counted twice.
- Corroboration: two independent sources agree on the delivery mechanism and tooling family.

## Indicators

| Indicator | Type | First-seen | Last-seen |
|---|---|---|---|
| cdn-assets-example.net | domain | first-seen: 2026-07-02 | last-seen: 2026-08-20 |
| 203.0.113.44 | IPv4 | first-seen: 2026-08-01 | last-seen: 2026-08-19 |

## Assessment

- Attribution: SUPPORTED_CONSENSUS at moderate confidence; both sources preserve "moderate confidence" wording and neither names a single responsible operator.
- Shared hosting infrastructure supports INFRASTRUCTURE_OVERLAP_ONLY, not actor identity.

## Defensive guidance

- Hunt before block: query proxy and DNS logs for the listed domain over the last-seen window.
- Blast radius: the domain resolves through shared CDN infrastructure, so automatic blocking is not recommended (BLOCK_BLAST_RADIUS_HIGH).
