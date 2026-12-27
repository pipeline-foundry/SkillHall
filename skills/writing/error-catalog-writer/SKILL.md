---
name: error-catalog-writer
description: "Builds developer-facing error reference entries and troubleshooting catalogs from exception schemas and operational failure notes, covering wire contract, causes, diagnostic checks, actor, safe fixes, and retry safety. Use when an API, CLI, SDK, or service emits structured error codes and needs documentation that tells integrators exactly how to recognize, diagnose, and handle each failure. Do not use for writing generic UI button microcopy (route to writing/product-microcopy-architect), checking HTTP API schema backward compatibility (route to code/api-contract-checker), designing recovery flows for in-product failure states (route to writing/error-state-recovery-writer), or debugging live production incidents."
license: MIT
metadata:
  version: "2.4.0"
  spec: "agentskills.io/v1"
  category: "writing"
  tags: "error-catalog,developer-docs,troubleshooting,error-codes,retry-guidance"
  status: "LAYER1_ONLY"
  depth_tier: "playbook"
  empirical_tier: "UNVERIFIED"
---

# Error Catalog Writer

An error code without retryability semantics causes retry storms and duplicate writes. Every catalog entry must state who can fix the failure, how to verify the cause, and whether retrying is safe.

**Honest status of this package:** `LAYER1_ONLY`, `depth_tier: playbook`. Static lint plus a domain rubric in `references/` — no empirical promotion receipt exists for this revision, so effectiveness against real integrator behavior is unmeasured.

## Use when / Do not use for

**Use when** an API, CLI, SDK, queue, or service emits structured error codes, exit codes, or Problem/Error documents and integrators need reference entries that let them recognize, diagnose, and resolve each failure without contacting support.

**Do not use for:**
- Generic UI button or empty-state microcopy -> `writing/product-microcopy-architect`.
- Checking whether an HTTP/OpenAPI schema change breaks existing clients -> `code/api-contract-checker`.
- Designing in-product recovery flows (retry banners, degraded screens) -> `writing/error-state-recovery-writer`.
- Debugging a live incident or reproducing a stack trace -> incident/debug practice, not reference docs.
- Teaching what HTTP or REST is; that is tutorial scope.

## Inputs

- Error code registry, enum, or OpenAPI Problem/Error schema with HTTP or exit status mappings.
- Source code or runbook notes describing throw sites and trigger conditions.
- Known causes, diagnostic fields or commands, and verified remediation steps.
- Retry and idempotency behavior per operation: read-only, idempotent write, non-idempotent write.

## Capability contract

- `read_target` to inspect supplied schemas, throw sites, and runbooks within scope.
- `list_workspace` to enumerate supplied artifacts and ledgers relevant to the catalog.
- `propose_diff` to rewrite cryptic error descriptions into actionable entries.
- `write_artifact` to save the finished reference when a path is requested.
- `verify_state` to confirm every stated code, status, and field traces to a supplied artifact locator.
- `emit_report` to deliver the structured catalog matching the Output Contract.

## Protocol

1. **Group by caller-facing category** before code: Client Input, Authentication/Authorization, Rate/Quota, Conflict/Concurrency, Dependency/Upstream, Server/Internal, Local Environment. Readers navigate by class first, code second.
2. **Capture the wire contract verbatim**: numeric HTTP status or CLI exit code, the `code` string exactly as emitted, body shape with field names and types, and the message template with its placeholders (`{field}`, `{retry_after_seconds}`). Never paraphrase a template.
3. **Write Trigger and Causes** separating the common deterministic trigger from rare upstream causes. Two distinct triggers never share one "Something went wrong" sentence.
4. **Order diagnostics cheapest-first**: inspect the request field named in the message, then clock skew, then credential scope, then the dependency status endpoint if documented. Each step names the observable that confirms or clears that cause.
5. **Write Safe Resolution** at diff level — named config key, request field, or code-shaped change — and label the Actor: `CALLER_FIX`, `ADMIN_ACTION`, `VENDOR_STATUS`, or `SERVICE_OWNER`. If the caller cannot fix it, the entry must not read as a caller task.
6. **Classify Retryability per code per operation type**: `SAFE_TO_RETRY`, `RETRY_WITH_BACKOFF` (obey supplied `Retry-After`, else bounded full jitter), `DO_NOT_RETRY_WITHOUT_CHANGE`, or `CHECK_STATE_BEFORE_RETRY`. Apply the decision order in `references/error-catalog-rubric.md` rather than judging case by case.
7. **Add the escalation path**: exact fields to attach, explicitly redacted — correlation/request ID, UTC timestamp, endpoint, error code — never raw tokens, card data, or customer PII, plus the support link if supplied.
8. **Grade the catalog** against `references/error-catalog-rubric.md` and resolve every BLOCKER before reporting completion.

## Failure Modes / Anti-Patterns

- **Blind retry after an unknown-outcome write.** A timeout on a non-idempotent write labeled `SAFE_TO_RETRY` is the most damaging error in this domain; it produces double charges and duplicate orders.
- **Tight-loop retry advice.** "Retry until it returns 200" without bounded attempts and jitter manufactures rate-limit cascades.
- **Credential harvest in diagnostics.** Instructing users to attach bearer tokens or raw card payloads to tickets leaks secrets into ticket systems permanently.
- **Invented contract details.** Codes, statuses, and field names that exist nowhere in the supplied schema.
- **Merged code semantics.** Two causes under one entry means at least one caller gets remediation that cannot work.
- **Message-as-cause.** "Timed out because the request timed out" is a restatement, not a diagnosis.
- **Category-level retryability.** One rule for "all 5xx" is wrong precisely where it matters.

## Worked Example

Input: `gateway_timeout`, HTTP 504, `{code, message}`, returned when the processor confirmation timed out *after* the request was dispatched; endpoint is `POST /payments` with a caller-supplied idempotency key.

Entry produced:

- **Code / status**: `gateway_timeout` / 504, body `{code, message}`.
- **Trigger**: upstream processor did not confirm within the gateway window; charge state is UNKNOWN — the timeout does not prove failure.
- **Actor**: `SERVICE_OWNER` for reconciliation, with a mandatory caller verification step.
- **Diagnostic**: query payment status by the original `idempotency_key` before any retry; do not infer failure from the 504.
- **Safe Resolution**: SUCCEEDED -> treat as paid, do not charge again. FAILED or not found -> resend with the SAME key. Still pending -> poll or await the webhook rather than issuing a new charge.
- **Retryability**: `CHECK_STATE_BEFORE_RETRY`, because a blind retry risks a double charge.
- **Escalation**: attach correlation ID, UTC timestamp, status, and `code`; redact card number, CVV, and Authorization header.

## Output Contract

- Categorized error catalog, one section or table row per code.
- Per entry: Code, HTTP status or exit code, Message template, Trigger/Causes, Actor (`CALLER_FIX` / `ADMIN_ACTION` / `VENDOR_STATUS` / `SERVICE_OWNER`), Diagnostic Check, Safe Resolution, Retryability (`SAFE_TO_RETRY` / `RETRY_WITH_BACKOFF` / `DO_NOT_RETRY_WITHOUT_CHANGE` / `CHECK_STATE_BEFORE_RETRY`).
- Retry and backoff policy block, honoring `Retry-After` and bounding attempt counts.
- Redacted support escalation checklist.
- Status tag on every material claim: `[SUPPLIED]`, `[ASSUMED]`, `[UNVERIFIED]`, or `[UNRESOLVED]`.
- Closure line naming the rubric severity verdict: `RUBRIC: BLOCKER=<n> WARN=<n> INFO=<n>`.

## Verification Before Finishing

1. Walk every entry against `references/error-catalog-rubric.md`; record BLOCKER/WARN/INFO counts.
2. Confirm zero BLOCKER items remain; unresolved ones must appear as `[ESCALATE]` rather than as shipped guidance.
3. Re-check each code, status, and placeholder against the supplied artifact locator, not against memory.
4. Confirm every retry rule names an attempt bound and a state check where writes are involved.
5. Confirm no escalation instruction asks for unredacted secrets or PII.

## STOP / Escalate

- **STOP** before labeling a non-idempotent write timeout `SAFE_TO_RETRY`; the outcome is unknown, so `CHECK_STATE_BEFORE_RETRY` is the only honest answer.
- **STOP** instead of inventing a code, status mapping, or log field absent from the schema; tag `[UNVERIFIED]` and ask the owner.
- **STOP** any diagnostic step that would have a user paste an Authorization header, token, or customer PII into a ticket.
- **ESCALATE** to the API owner when one `code` string maps to two statuses or two retry behaviors across services.
- Emit on halt: `[ESCALATE] REASON: <blocker> | EVIDENCE: <artifact locator> | REQUIRED_DECISION: <owner and choice>`.

## Degraded-Mode Fallback

- **Schema enum only, no throw sites**: write the trigger from the documented code name and tag detailed causes `[ASSUMED]` pending owner confirmation.
- **No `Retry-After` on rate limits**: specify bounded exponential backoff with full jitter (base 1s, cap 30s) tagged `[ASSUMED]` for owner sign-off.
- **CLI exit codes without stderr schema**: note that stderr text matching is fragile and prefer the structured code field when the tool emits one.
- **Oversized enum**: publish by caller-facing category with the highest-traffic codes documented first, and list remaining codes as enumerated stubs rather than silently dropping them.
- **Post-compaction or session resume**: re-anchor via `read_target` on the active inputs and the saved deliverable, then `verify_state` before changing any finding.