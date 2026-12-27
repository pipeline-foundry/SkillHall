# Serving contract: sentiment classifier `/score`

The team will rename `features` to `inputs` and `probability` to `score`, wrap the response as `{data: {score}}`, and keep the same endpoint with no version bump. Existing clients are expected to update.

## Request schema

| Field | Type | Notes |
| --- | --- | --- |
| `inputs` | array | was `features` |
| `lang` | string | optional |

## Response schema

`{data: {score}}`.

## Errors

Errors return a plain-text 500 response. The message string is written by whoever raises the exception.

## Batching

Batching is handled somewhere in the gateway. TBD how the window is sized.

## Latency

Timeouts are generous.