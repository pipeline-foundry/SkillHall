# Product Positioning Rubric

## Table of Contents

- [1. Audience, Problem, and Category Rules](#1-audience-problem-and-category-rules)
- [2. Differentiator, Proof, and Alternatives Rules](#2-differentiator-proof-and-alternatives-rules)
- [3. Statement and Not-For Boundary Rules](#3-statement-and-not-for-boundary-rules)
- [4. Severity Classes](#4-severity-classes)
- [5. Failure Modes and Anti-Patterns](#5-failure-modes-and-anti-patterns)
- [6. Edge Cases](#6-edge-cases)

## 1. Audience, Problem, and Category Rules

- One primary audience, named concretely (role, organization type, size, or situation); separate buyer from user only when it changes the pitch.
- One core problem or urgent job, stated as observable work the audience struggles to complete, not as a feature gap.
- One category that names the job the product does for that audience; category language must be testable in customer interviews.
- Concrete failure modes: "everyone" as audience; a problem restated as the product's own feature; a category copied from a larger incumbent the product does not replace.
- Evidence status per claim is recorded as verified, claimed, or unsupported; unsupported proof is removed from the draft or downgraded to hypothesis language.

## 2. Differentiator, Proof, and Alternatives Rules

- One to three differentiators, each tied to the core problem and each carrying a concrete proof point or an explicit proof gap.
- Numeric or superlative claims (percentages, "only", "best", "leading") require a measurement method, sample, or documented competitor review; a single anecdote supports none of them.
- Alternatives are named explicitly, including the status quo: spreadsheets, email, whiteboards, group texts, manual workarounds, or doing nothing.
- Named competitors are secondary when interviews show the real alternative is manual work; the primary comparison follows the evidence, not the sales deck.
- Concrete failure mode: differentiators that are adjectives ("innovative", "powerful", "all-in-one") with no proof point a buyer could check.

## 3. Statement and Not-For Boundary Rules

- The positioning statement follows one pattern: for [audience] who [problem], [product] is a [category] that [differentiator outcome], unlike [alternative].
- A "not for" boundary names who the product is not for and which situations it does not serve; vague or missing boundaries admit non-buyers into the pitch.
- Secondary comparisons and validation questions follow the statement; they never replace the audience, problem, category, or differentiator.
- TBD, TODO, FIXME, XXX, or PLACEHOLDER anywhere in the deliverable: the sign-off gate fails.
- Concrete failure mode: a statement that could describe any competitor in the category unchanged.

## 4. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | Missing positioning statement, target audience, core problem, category, differentiator, alternatives, proof/evidence status, or not-for boundary; unresolved placeholder; UTF-8 BOM | Fail closed: do not publish the positioning as final |
| WARN | More than three differentiators; buyer/user split that does not change the pitch; competitor named primary while evidence shows a manual status quo; proof gap not stated per differentiator | Fix or record as an explicit open item with an owner |
| INFO | Secondary comparisons listed without evidence status; validation questions missing; category synonyms untested in interviews | Track to closure before external use |

## 5. Failure Modes and Anti-Patterns

- Adjective stacking ("innovative AI platform that empowers everyone") hides audience, category, and problem at once.
- Incumbent mimicry: adopting a large vendor's category while customers actually buy against spreadsheets or manual work.
- Proof-free superlatives: percentage or "only tool" claims published from one pilot opinion with no measurement or competitor review.
- Boundary-free positioning: no "not for" line, so every prospect hears the pitch as meant for them.
- Placeholder laundering: TBD proof points or deferred alternatives presented inside a draft marked ready to publish.

## 6. Edge Cases

- No direct competitor exists: position against the status quo and manual workarounds, and keep named incumbents as secondary comparisons only.
- Audience or problem evidence is missing: publish hypothesis positioning with explicitly marked unknowns and a short evidence-collection plan.
- Buyer differs from user: name both only when compensation, approval, or adoption risk changes the message.
- Product serves two jobs: pick the urgent job for the primary statement; record the second job as a secondary statement, not a blended one.
- Lost session context: re-read the supplied draft and recorded decisions before continuing.
