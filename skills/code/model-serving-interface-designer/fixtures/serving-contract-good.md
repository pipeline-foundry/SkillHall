# Serving contract: sentiment classifier `/predict`

## Contract version

`contract_version: v2`. `/predict` remains served for v1 clients during a six-month deprecation window.

## Request schema

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `items[]` | array, 1..32 | yes | each item has `id` (string, client-supplied) and `text` (string, <=4096 chars) |
| `batch_hint` | string | no | `latency` or `throughput` |
| `request_id` | string | no | echoed in the response; generated when absent |

## Response schema

`results[]` returns one entry per input item in input order: `{id, ok, label, score, error}`. `contract_version` and `request_id` are always present.

## Preprocessing boundary

The server owns preprocessing: lowercasing, unicode normalization, and truncation to 256 tokens. Clients must send raw text; client-side preprocessing is out of contract.

## Batching and deadlines

Batching is server-side with a maximum of 32 items and a 50ms batch window. Client deadline is 2s; gateway deadline 1.9s; server deadline 1.8s; queue wait capped at 800ms; model timeout 500ms. Expired queued batches are dropped, not processed.

## Error contract

| Code | Status | Retryable | Meaning |
| --- | --- | --- | --- |
| `invalid_request` | 400 | no | schema or range violation |
| `too_large` | 413 | no | more than 32 items |
| `throttled` | 429 | yes | rate budget exhausted |
| `deadline_exceeded` | 504 | yes | server deadline hit |
| `model_unavailable` | 503 | yes | upstream model failure |

All errors carry `request_id` and a stable `code`. Partial batch failure returns 200 with per-item `ok: false` entries; retry only failed items.

## Retry and idempotency

Retry is permitted only for `retryable: true` errors and only when the request carries an idempotency key; duplicate keys return the original result.

## Compatibility policy

Within v2 only additive optional fields are allowed. Any field rename, type change, or response re-wrapping requires v3 plus an adapter for v2 callers. Breaking changes ship with a published deprecation window.