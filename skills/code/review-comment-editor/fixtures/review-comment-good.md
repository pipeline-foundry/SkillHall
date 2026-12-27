# Review Comments - PR #812

## Inline Review Comments

1. `src/price.py:42 | BLOCKING | Floating-point maths before int() truncates fractional cents
   Observation: amount is integer cents, and int(amount * 0.9) converts to binary float then truncates toward zero.
   Impact: a 1-cent mischarge for inputs where the float product lands just below the integer boundary.
   Minimal fix:
   ```diff
   -    return int(amount * 0.9)
   +    return (amount * 9) // 10
   ```
   Rounding policy is currently undocumented; the patch preserves the existing truncation behaviour.

2. `src/orders.ts:91 | BLOCKING | Decline logging must not include raw issuer text
   Observation: the proposed log line writes the full issuer response body.
   Impact: card issuer messages can carry personal data into log storage.
   Minimal fix: log order.id and decline.categoryCode only.

3. `src/orders.ts:88 | NEEDS_CONSENSUS | Email validation placement
   Reviewer A asks to inline isValidEmail; Reviewer B asks to extract a shared validator used by three handlers.
   Decision owner: module maintainer. No double-opposite ask is issued until reuse rules are confirmed.

4. `src/utils/helper2.py:10 | NIT | Rename calc to compute_discount
   Observation: the function name is terse. Impact: call sites require the source to understand intent.
   Non-blocking style preference; safe to defer to a follow-up.

## Severity Summary

- BLOCKING: 2
- IMPORTANT: 0
- NIT: 1
- QUESTION: 0
- NEEDS_CONSENSUS: 1

Review text generated locally. Nothing posted to any pull request and no approval or merge action taken.
