# Module design: CacheManager

## 1. Responsibility

CacheManager handles caching and also manages database connections.

## 3. Public and Internal Boundary

The public API exposes its internal cache dictionary and returns the raw SQL connection directly.

## 4. State Ownership

The module reads global state and writes to the filesystem during construction.
Ownership of the shared mutation is not documented.

## 6. Dependencies

The database client is constructed inside the module at import time.

## 7. Notes

Error handling rules and the test plan are TODO, to be filled in later.
