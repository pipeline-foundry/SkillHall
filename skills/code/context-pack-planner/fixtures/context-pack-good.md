# Context Pack Manifest - VIP Discount Cap Change

## Hard budget

Hard cap of 10,000 tokens. A 15% contingency reserve of 1,500 tokens is held back for follow-up reads, so the initial pack ceiling is 8,500 tokens.

## Selected items and reading order

T0 - target: `billing/discounts.py` excerpt lines 1-110 (module constants plus `apply_discount`) at 1,800 tokens.

T0 - contract: `billing/models.py` excerpt lines 1-60 (`CustomerTier` enum and VIP limit constants) at 700 tokens.

T1 - call site: `api/checkout.py` excerpt lines 120-150 at 600 tokens.

T1 - verification: `tests/test_discounts.py` excerpt lines 200-290 (existing VIP cases) at 1,100 tokens.

T2 - secondary check: `billing/reporting.py` excerpt lines 15-30 (discount label mapping) at 300 tokens.

## Budget arithmetic

Budget arithmetic: 1,800 + 700 + 600 + 1,100 + 300 = 4,500 tokens in excerpts; the target file receives a 300-token header allowance, so Total allocated: 4,800 tokens against the 8,500 pack ceiling and the 10,000 hard cap. Remaining headroom is 5,200 tokens.

## Excluded / deferred

Excluded: `README.md` marketing text (5,000 tokens, no contract value). Deferred: the remainder of `billing/models.py` beyond line 60, the remainder of `api/checkout.py` beyond the call site, and the non-VIP test block. Deferred items are re-read only if a non-VIP assertion fails after the change.

## Re-anchoring pins

Each included file records its git blob sha at pack time:

| File | Blob sha | Excerpt |
| :--- | :--- | :--- |
| billing/discounts.py | 4f2a9c1 | lines 1-110 |
| billing/models.py | 8b7d0e3 | lines 1-60 |
| api/checkout.py | 1c9fe52 | lines 120-150 |

After context compaction the manifest is re-read and every blob sha is verified before any edit is applied.
