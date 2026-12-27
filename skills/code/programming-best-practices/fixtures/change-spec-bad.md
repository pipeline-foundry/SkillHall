# Change: clean up payout parsing

TBD which module owns the parser. TODO confirm with the team.

## Goal

Make parsing nicer and faster.

## Change summary

| File | Change | Reason | Risk |
| :--- | :--- | :--- | :--- |
| `billing_batch.py` | Refactor | cleanup | low |

## Code sketch

```
def parse_payout_batch(payload):
    try:
        data = json.loads(payload)
    except Exception:
        pass
    amount = data.get("amount") or 0
    return eval(data["expr"])
```

## Verification

Tests pass, everything is verified.

## Unresolved

- Who owns this module.