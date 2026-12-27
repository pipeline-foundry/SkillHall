# Press Kit Factuality Rubric

Domain rubric for grading a review-ready press kit: boilerplate, fact sheet, spokesperson section, proof section, image-rights table, Q&A, and embargo line. Grade the draft, not the product. A kit is good when a comms lead can approve it without re-deriving any fact.

## Severity Model

| Severity | Meaning | Default action |
| :--- | :--- | :--- |
| BLOCKER | A reviewer could send this to press and publish a false, unlicensed, or legally exposed claim | Stop; do not mark review-ready until fixed |
| WARN | Weak craft: true but unpersuasive, unscannable, or vague provenance | Fix before final delivery |
| INFO | Polish and continuity notes | Optional, listed for the editor |

The BLOCKER axis is **source traceability and placeholder discipline**. A kit with a perfect layout and one uncited number fails harder than an ugly kit that cites everything.

## Blocker Criteria

- **B1 Uncited number.** Any metric (users, revenue, growth, savings, funding, headcount) with no supplied source and no placeholder.
- **B2 Invented voice.** A quote, testimonial, or customer name not present in approved inputs.
- **B3 Un-cleared asset as cleared.** Logo, headshot, or screenshot listed without rights status, or marked usable when rights are unknown.
- **B4 Silently resolved conflict.** Two sources disagree and the draft picks one without showing both and flagging the conflict.
- **B5 Asserted embargo.** A release time or "do not publish before" instruction stated when no source supplies it.
- **B6 Derived claim presented as given.** Arithmetic, percentage change, or "first/only/leading" superlative computed by the writer and stated as fact.

## Warning Criteria

- **W1** Boilerplate exceeds roughly 110 words or leads with adjectives instead of what the company does.
- **W2** Fact sheet is prose rather than scannable label/value lines with dates.
- **W3** Spokesperson section omits bio approval status.
- **W4** Q&A outside five to seven questions, or missing the obvious tough question for the domain.
- **W5** Proof point listed without the permission note that makes it usable.
- **W6** Image-rights table missing owner, allowed use, credit, or status.
- **W7** Pricing, security, or roadmap answers given without an approval marker.

## Info Criteria

- Terminology drift between boilerplate, fact sheet, and Q&A (product name casing, "customers" vs "teams").
- Date format inconsistency across artifacts.
- Placeholder wording varies between "[pending]", "TBD", and "needs approval", which hides the gap count from the reviewer.

## Concrete Failure Modes

| Artifact | Failure mode | Detection |
| :--- | :--- | :--- |
| Boilerplate | Superlatives with no evidence ("revolutionary", "seamless") | Adjective audit; each claim maps to a fact sheet line |
| Fact sheet | Numbers with no source note | One source note per row |
| Spokesperson | Bio states a title no input confirms | Title traced to approved input |
| Proof section | Customer logo used as endorsement without permission | Permission column populated |
| Image rights | "Logo available" with no credit line or use limits | Owner/credit/status present |
| Q&A | Confident security or pricing answer marked as fact | Answer tagged approved or pending |

## Anti-Patterns

- Filling a missing metric with a plausible round number to keep the sentence flowing.
- Writing a spokesperson quote "in their voice" and letting a reviewer assume it was approved.
- Collapsing an embargo conflict into the more specific timestamp because it looks more professional.
- Using a real customer screenshot as an illustrative asset after blurring nothing.
- Treating the fact sheet as marketing copy rather than a sourced reference table.
- Producing one undifferentiated document where boilerplate, facts, and Q&A blur together.

## Quality Checklist

- [ ] Every number carries a source note or an explicit placeholder.
- [ ] Every quote and bio carries an approval status.
- [ ] Every asset row has owner, allowed use, credit, and status.
- [ ] Every conflict is shown with both sources and a pending marker.
- [ ] Embargo status is stated, or marked pending with the exact supplied wording.
- [ ] Boilerplate is one paragraph and answers "what does this company do".
- [ ] Fact sheet is scannable and limited to approved facts.
- [ ] Q&A has five to seven entries including one hard question.
- [ ] Placeholder token is used consistently and counted in a gap list.
- [ ] No media were contacted and the draft says so.

## Edge Cases

- **Sources disagree on a metric:** keep both figures with source notes, write "pending reconciliation", never average them.
- **Rights unknown:** asset stays in the table marked not publishable, with the specific release needed.
- **Embargo date already past:** state the supplied date and mark status pending rather than assuming it lifted.
- **Spokesperson unconfirmed:** name and title only if supplied; bio becomes pending, never invented.
- **Screenshot contains customer data:** flag redaction and customer permission as blocking conditions.
- **Partial approval:** approved facts can ship in the fact sheet while unapproved sections stay marked pending; do not withhold the whole kit.
- **No facts supplied at all:** deliver the skeleton with placeholders and a gap list, not a blocked request.