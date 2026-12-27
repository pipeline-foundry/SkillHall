# Embedding Index Manifest — Support Docs

Embedding model version: embedder-v7 (model version pinned with the index build).
Vector dimension: 1024-d (1024d vector field); query and index dimensions match.
Distance metric: cosine; vectors are unit-normalized at embed time (normalization recorded).
Chunk metadata: every chunk carries chunk metadata with document id, version, and tenant; server-side metadata filter is mandatory on reads.
Delete/update handling: deletes write a tombstone and every read path applies the deleted filter server-side; updates replace vector and metadata atomically.
Rebuild: shadow index validated by counts and deleted-id absence before alias cutover; old index retained for rollback.
