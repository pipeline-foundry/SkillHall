# Cascade Spec: Draft Routing Chain

## Task Contract

Extract invoice fields from the document. Output schema details are still being decided by the owner.

Retry behaviour: keep trying the model until the answer looks right.

## Cascade Steps

Primary model first, then a fallback model if the first one gives up.

Validation gate: JSON schema validation gate runs on a best-effort basis.

## Notes

There is no agreed spend limit for this draft, and the owner has not supplied prices yet.

When everything fails, return the last raw text to the caller.