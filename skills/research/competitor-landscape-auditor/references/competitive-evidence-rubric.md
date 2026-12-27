# Competitive Evidence Rubric

Severity grading, evidence rules, and failure modes for a competitor landscape
audit. Apply to every matrix cell and every differentiation claim before the
audit is emitted.

## Severity grading

- **BLOCKER** — the audit states or implies a fact its cited source does not
  support, or compares two non-comparable tiers without saying so. Do not ship.
  Downgrade the cell to `[UNVERIFIED]` or normalize the tier, then re-check.
- **WARN** — evidence exists but is stale, indirect, or ambiguously labelled
  (undated price page, docs snapshot older than the claim, benchmark with no
  hardware disclosure). Ship only with the limitation named inline.
- **INFO** — a completeness or wording improvement that changes no claim (no
  snapshot date on a stable license field, inconsistent unit wording). Fix if
  cheap, otherwise list under residual risks.

## Evidence ladder

Rank sources strongest to weakest. A claim may never be asserted above the rank
of its best available source.

1. **Primary artifact inspected directly** — license file, repository manifest,
   release notes, CLI help output.
2. **Primary page with explicit scope** — published pricing table, public docs
   page, public benchmark write-up with a stated method.
3. **Vendor marketing surface** — landing page, comparison badge, slogan.
   Supports only `vendor asserts X`, never fact.
4. **Third-party analysis** — independent benchmark, review, community post.
   Cite author and date; note possible bias.
5. **Inference from adjacent products** — never evidence. Record
   `[UNVERIFIED]` and name the gap.

## Concrete failure modes

- **Tier masking** — free self-hosted OSS core at `$0` against a managed HA
  enterprise cloud tier. Normalize deployment mode, edition, and pricing unit
  before any numeric comparison; operating cost is `[UNVERIFIED]` unless
  measured.
- **Stale snapshot** — pricing or capability taken from an undated page. Every
  cell carries a source locator and a snapshot date.
- **Slogan promotion** — `10x faster` or `zero downtime` copied into a matrix
  cell as verified fact. Downgrade with the reason: no methodology, dataset, or
  reproducible run.
- **Silent gap fill** — a missing cell filled from memory or from a rival's own
  comparison page. An absent value is `[UNVERIFIED]`, not a guess.
- **Unit drift** — per-seat, per-node, and usage-based prices summed into one
  total without conversion.
- **License misclassification** — source-available or BSL labelled "open
  source". Name the actual license class and the restriction that matters.
- **Symmetry collapse** — comparing one tool's feature against a sibling
  feature in another when scope or limits differ.

## Anti-patterns

- Scoring axes that only the target product satisfies.
- One composite score hiding which inputs drove the ranking.
- Ranking on weighted scores while two weights are `[UNVERIFIED]`.
- Advocacy prose: "best", "obviously", "clearly dominates".
- Citing a vendor's own versus-page as neutral evidence about a rival.
- Treating a free developer tier as equivalent to a paid production tier.

## Quality checklist

- [ ] Every matrix cell has a source locator (URL, file path, release tag) or
      `[UNVERIFIED]`.
- [ ] Every row's snapshot date appears in the scope block.
- [ ] Deployment mode, edition tier, and pricing unit stated for every priced
      row.
- [ ] License class named precisely (OSI-approved, source-available, commercial
      SLA).
- [ ] Each differentiation gap cites the specific cells supporting it.
- [ ] No superlative survives without a reproducible public benchmark.
- [ ] Downgrades list the claim, the locator, and the reason.
- [ ] Residual `[UNVERIFIED]` cells listed under escalations and risks.

## Edge cases

- **"Contact sales" enterprise tiers** — record `[UNVERIFIED] (custom quote)`.
  Never interpolate from rumor, community posts, or a rival's comparison page.
- **Gated or authenticated data** — refuse the collection step, stop at that
  cell, escalate. Do not approximate.
- **Benchmarks with hidden method** — usable only as a labelled vendor
  assertion, never as an axis score.
- **Unequal feature scope** — record the limit beside the capability (rows
  processed, retention window, node ceiling), not a bare present or absent.
- **Version drift** — pin the compared version or release tag; a claim about
  "current" is unverifiable.
- **Acquired or sunset products** — note lifecycle status; a deprecated tool is
  not a live alternative.
