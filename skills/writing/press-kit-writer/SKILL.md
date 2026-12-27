---
name: press-kit-writer
description: "Use when drafting a review-ready press kit from approved inputs: boilerplate, fact sheet, spokesperson bio, proof points, image rights, Q&A, and embargo status. Do not use for media outreach, pitching, press-release distribution, or inventing quotes and metrics; it prepares source-traceable material for human review only."
license: MIT
compatibility: "agentskills.io/v1"
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "press-kit,product-comms,fact-sheet,boilerplate,media-assets"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Press Kit Writer

Draft a review-ready, source-traceable press kit without media outreach.

**Honest status:** `LAYER1_ONLY`, `depth_tier: playbook`, `empirical_tier: UNVERIFIED`. Clean static lint plus a domain rubric and dual fixtures; no SHA-pinned promotion receipt binds this revision, so effectiveness is unmeasured.

Load `references/press-kit-factuality-rubric.md` before grading your own draft, and whenever a source conflict, unclear asset right, or embargo question appears.

## Use when

- Approved company and product facts, dates, metrics, and their sources exist and need assembly into a kit.
- A launch, funding round, product release, or event needs boilerplate, fact sheet, spokesperson section, proof points, asset table, Q&A, and embargo line.
- A prior kit needs re-verification against freshly approved inputs.
- The deliverable is a draft for a comms lead, legal, or PR reviewer to approve.

## Do not use for

- Media outreach, reporter lists, pitch emails, follow-ups, or distribution of any kind.
- Inventing quotes, metrics, customer names, or spokesperson bios to fill gaps.
- Press-release legal review, securities disclosure, or regulatory filings.
- Marketing landing pages, blog posts, or campaign copy derived from the kit.
- Guaranteeing coverage, placement, or journalist response.

## Inputs

- Approved facts: company description, founding date, funding, metrics with sources, launch date.
- Spokesperson names, titles, approved bio text, and quote approval status.
- Proof points and customer references with permission status.
- Asset list with usage rights, credit requirements, and restrictions.
- Embargo or release timing, plus legal and compliance constraints.

## Protocol

1. **Inventory before drafting.** Build a table of every supplied fact with its source. Tag each entry `approved`, `placeholder`, or `unverified`. Nothing enters prose before it is tagged.
2. **Reconcile conflicts first.** If two supplied sources disagree, record both with source notes, mark the item `pending reconciliation`, and list it in the gap report. Never choose silently and never average.
3. **Boilerplate.** One paragraph under roughly 110 words: what the company does, for whom, and the single supplied differentiator. No superlative without a sourced claim behind it.
4. **Fact sheet.** Scannable label/value rows for supplied facts and dates only. Put a source note on every row. Unsupplied rows carry a placeholder, not a guess.
5. **Spokesperson section.** Approved name, title, and bio. If no approved quote exists, write "quote pending written approval". Never draft a quote and present it as the spokesperson's words.
6. **Proof section.** Only proof points and customer references with both permission and source. Each entry shows what it supports and its approval status.
7. **Asset rights table.** Columns for asset, owner, allowed use, credit line, restrictions, and status. Missing rights are marked not publishable and list the specific release required. Flag screenshots containing customer data as needing redaction and permission.
8. **Q&A.** Five to seven questions: product, audience, availability, and the domain's hard question (pricing, security, roadmap, or competition). Tag each answer `approved` or `pending verification`. Never assert a certification that was not supplied.
9. **Embargo line.** State the supplied embargo or release timing verbatim. If sources conflict or none is supplied, write `pending final confirmation` with the supplied wording shown.
10. **Verify and close.** Walk the rubric checklist against the draft, then emit the gap list of every placeholder with what would unblock it.

## Failure Modes / Anti-Patterns

| Failure mode | Why it is wrong | Correct move |
| :--- | :--- | :--- |
| Rounding a metric to fill a sentence | Invents a claim the company must defend | Placeholder plus gap entry |
| Drafting a quote "in the CEO's voice" | Reviewers mistake it for approved copy | "quote pending written approval" |
| Picking one side of a source conflict | Hides the error from the reviewer | Both sources shown, pending marker |
| Listing a logo as available with no credit | Ships unlicensed content | Rights table row marked not publishable |
| Adding a "SOC 2 certified" line for credibility | Unsupported legal exposure | Omitting it, or "certification not supplied" |
| Collapsing artifacts into one narrative | Kills scannability and auditability | Keep boilerplate, fact sheet, and Q&A distinct |

Additional anti-patterns: inventing customer names, computing growth percentages nobody supplied, treating the fact sheet as marketing copy, and answering a pricing question with a confident number that was never approved.

## Worked Example

Input: founded 2021, 4,200 paying teams, $18M Series A led by Northstar, launch Oct 14, CEO Maya Chen, logo credit "SkillLedger" with no paid-use restriction, no approved customer quote, no security certification.

Output sketch:

- **Boilerplate:** one paragraph on what the product does for finance teams, drawn from supplied description only.
- **Fact sheet:** `Founded: 2021` / `Paying teams: 4,200` / `Series A: $18M, led by Northstar` / `Launch: Oct 14`, each with a source note.
- **Spokesperson:** Maya Chen, CEO. Bio `pending approval`.
- **Proof:** customer quote `pending approval`.
- **Assets:** logo, owner SkillLedger, no paid-use restriction as supplied, credit line required.
- **Q&A:** six entries; security certification `not supplied`, pricing `pending verification`.
- **Embargo:** not supplied, so `pending final confirmation`.
- **Gap list:** bio approval, quote approval, certification evidence, embargo confirmation.

## Output Contract

1. **Status header:** `[DRAFT-FOR-REVIEW]` with the placeholder count.
2. **Boilerplate:** one paragraph.
3. **Fact sheet:** sourced label/value rows.
4. **Spokesperson:** name, title, bio status, quote status.
5. **Proof points:** entries with permission and source status.
6. **Asset rights table:** asset, owner, allowed use, credit, restrictions, status.
7. **Q&A:** five to seven tagged entries.
8. **Embargo line:** verbatim wording plus status.
9. **Gap list:** every placeholder, what unblocks it, and the owner role to approve it.
10. **Scope note:** no media were contacted and no outreach material was produced.

## Verification Before Finishing

- Re-read `references/press-kit-factuality-rubric.md` and pass every BLOCKER check.
- Trace each number in the draft to a source note; trace each quote and bio to an approval status.
- Confirm each asset row has owner, allowed use, credit, and status.
- Confirm every conflict and unsupplied field carries a pending marker.
- Confirm the gap list accounts for every placeholder token used.
- Confirm the scope note states that no media were contacted.

## STOP / Escalate

- **STOP** if asked to fabricate metrics, quotes, customer names, or certifications. Decline that part explicitly and deliver the rest with placeholders.
- **STOP** if asked to contact, email, or distribute to press. That is out of scope; produce the draft only.
- **STOP** if a claim would be materially false or legally exposed (unapproved financials, unlicensed assets, unsupported security claims) and no correction is permitted.
- **ESCALATE** to legal or PR review when rights are unclear, embargo sources conflict, customer data appears in an asset, or the ask touches disclosure.
- **ESCALATE** instead of guessing when inputs contradict each other and no authoritative source is available.

## Degraded-Mode Fallback

- **Thin inputs:** emit the full skeleton with bracketed placeholders and a gap checklist rather than a partial kit or a refusal.
- **Conflicting sources:** show both, mark pending, and request the authoritative source.
- **Small context or lost session state:** re-anchor by re-reading the supplied inputs and the current draft on disk, then continue from the gap list instead of recomputing earlier sections.
- **Rubric unavailable:** apply the blocker list from memory (uncited number, invented voice, un-cleared asset, silent conflict, asserted embargo) and label verification incomplete.
- **No reviewer available:** still deliver, marked `[DRAFT-FOR-REVIEW]`, and never describe it as approved.

## Fixtures

- `fixtures/trigger-suite.json`
- `fixtures/eval-suite.json`