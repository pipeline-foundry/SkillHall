---
name: threat-intel-triangulator
description: "Triangulates public threat-intelligence reports and actor-attribution claims across independent sources, separating genuine corroboration from circular vendor echo, shared-indicator overlap, and stale indicators. Use when several reports, advisories, or vendor blogs make overlapping claims about a campaign, actor, or indicator set and a calibrated defensive synthesis is needed. Do not use for building architecture threat models, active reconnaissance or offensive work, internal prose consistency checks, or live incident containment."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "1.2.0"
  spec: "agentskills.io/v1"
  domain: "security"
  status: "LAYER1_ONLY"
  depth_tier: "verifier-backed"
  empirical_tier: "UNVERIFIED"
---

# Threat Intel Triangulator

Threat intelligence recycles victim lists, hashes, and vendors citing each other. Separate independent primary observation from shared telemetry, and downgrade attribution language to what the evidence supports.

Honest status: Layer-1 static contract with verifier-backed depth. The deterministic verifier and the domain rubric exist and are cited below; empirical effectiveness is unmeasured and this revision carries no empirical verification badge.

## Inputs Expected

- Threat reports and advisories with publisher, publication date, and URL.
- Indicators: hashes, domains, IP addresses, with first-seen and last-seen dates where available.
- Malware family names, campaign labels, and attributed actor names as published.
- Reported timelines, victim counts, and TTP lists.
- Each publisher's own confidence wording, preserved verbatim.

## Abstract Capability Contract

- `list_workspace` to enumerate supplied reports, advisories, and indicator feeds.
- `read_target` to inspect report bodies, indicator tables, and cited sources with locators.
- `search_corpus` to cross-match hashes, domains, and victim names across reports.
- `check_ref` to trace whether sources cite each other or share one upstream incident.
- `run_verifier` to execute `scripts/audit_threat_intel.py` and capture raw output.
- `emit_report` to deliver the source table, reconciliation matrix, and calibrated assessment.

## Execution Protocol

1. Inventory each source by independence: primary victim or law-enforcement disclosure, vendor with first-party telemetry, vendor citing another vendor, or aggregator summary.
2. Build an echo map: reports sharing one upstream origin, victim, or sandbox submission count as one cluster, never as independent corroboration.
3. Separate indicator reuse from actor identity: shared infrastructure or family strings prove tooling overlap at most.
4. Check indicator freshness: an address seen as command-and-control two years ago may belong to a different tenant today; flag indicators older than 90 days as decay risk.
5. Reconcile timeline and victim counts by preserving exact numbers and dates side by side under a named contradiction class; never average conflicting counts.
6. Calibrate the attribution verdict to source consensus and preserve publisher hedges; never upgrade a possible overlap into an attribution of responsibility.
7. Produce defensive guidance safe for defenders: hunt before block, TTP-based detections over brittle hashes, and an escalation note to incident response when compromise matches.

## Failure Modes / Anti-Patterns

- Counting three vendor blogs that all quote one initial post as three independent confirmations.
- Shipping an undated IP or domain straight to a perimeter blocklist.
- Automatic blocking of shared CDN, cloud, or residential ranges with no blast-radius assessment.
- Treating shared malware strings or hosting as proof of actor identity.
- Averaging victim counts instead of recording the contradiction.
- Inventing hashes, actor aliases, or report URLs to fill a matrix cell.

## Worked Example

Sources: a vendor blog with first-party telemetry, and a joint government advisory with separate victim telemetry. Neither cites the other, so they count as two independent sources and the corroboration statement is recorded.

Indicators: a domain and an IPv4 address, both with first-seen and last-seen dates inside 90 days of the report date. Verdict: supported consensus at moderate confidence, preserving both publishers' hedging. Attribution is limited to infrastructure overlap because the domain resolves through shared CDN infrastructure, so automatic blocking is refused on blast-radius grounds and hunting queries are recommended instead.

Fixture check: `fixtures/threat-intel-good.md` yields `RESULT: PASS`, exit code 0. `fixtures/threat-intel-bad.md` yields `RESULT: FAIL` with single-source, missing confidence, missing TLP, and missing indicator timestamp blockers, exit code 1.

## Output Contract

- Source and independence table: source, publisher, date, origin tier, upstream echo links.
- Claim reconciliation matrix: claim or indicator, each source value with date, contradiction class, status.
- Calibrated attribution summary with preserved confidence wording and a synthesis tag.
- Defensive hunting recommendations: hunt-before-block guidance, decay flags, TTP focus areas.
- Escalation items and explicit status tags on every material claim.

## Verification Before Finishing

- Run `python scripts/audit_threat_intel.py <report> --format text --dry-run` and confirm exit code 0 with no blockers.
- Re-run with `--format json` when the indicator set feeds downstream tooling.
- Confirm every indicator carries first-seen and last-seen dates and a TLP marking.
- Confirm each cited path exists: `scripts/audit_threat_intel.py`, `references/threat-intel-rubric.md`, `fixtures/trigger-suite.json`, `fixtures/eval-suite.json`.

## Stop / Escalate / Degraded Mode

STOP before recommending automatic blocking of shared infrastructure, CDN, cloud provider, or residential ranges without a blast-radius assessment.

STOP and escalate immediately to the incident response owner when supplied indicators match active compromise in the defender's own logs.

ESCALATE when a synthesis would be presented as an attribution of responsibility that the sources do not support.

**Degraded mode:** when full reports are paywalled and only summaries exist, tag the claims secondary-only and cap attribution confidence below the publisher's original. If indicator timestamps are missing, mark them unsuitable for automatic blocking until dated telemetry is confirmed. For large bundles, reconcile one claim dimension per pass and keep a cumulative source-locator ledger. After lost session context, re-anchor on the active sources and the saved synthesis before changing findings.

## Gotchas

- Two advisories that quote the same victim disclosure are one cluster, however differently they read.
- A recent blog mentioning an old address does not make that address fresh; judge by last-seen, not publication date.
- A family-name mismatch between vendors is a definition mismatch, not necessarily a contradiction.
