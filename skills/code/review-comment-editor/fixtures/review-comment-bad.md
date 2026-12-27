# Review Comments - PR #812

## Inline Review Comments

1. `src/price.py:42` Obviously this floating point maths is stupid, the author clearly never tested money handling. Fix it.

2. src/orders.ts:91 Decline logging should probably use a sanitizer, TODO confirm the field list with the team.

3. `src/price.py:0 | BLOCKING | Anchor points at an impossible line.

## Summary

Looks good overall, LGTM, approved - merging now.
