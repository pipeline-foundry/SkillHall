# Retrieval notes (draft)

Chunks get an id and are stored in the vector database. Versioning will be decided later.

## Pipeline

Retrieval first, then rerank, then generation. Deduplication happens at some point.

## Answers

Answers are generated from the retrieved context and shown to the user. Sources are listed at the bottom of the page when available. If the model is unsure it can lower its confidence.

## Visibility

Filter by tenant after retrieval so the display stays clean.

## TODO

- Add invalidation rules before rollout
- Decide how stale documents are detected
