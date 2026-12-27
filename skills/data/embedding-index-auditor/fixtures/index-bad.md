# Vector search change notes

We switched to a new embedder with 1024-d vectors but kept serving the old 1536-d collection.
There is a dimension mismatch between the query vectors and the stored vectors, and deleted documents still appear in results.
Chunks were re-embedded from source documents.
FIXME: confirm search quality after cutover.
