# Monorepo Build Graph and Cache Spec

## Build

All packages are built by running the build script in every workspace folder in directory order. We assume the cache is always fresh, so the last producer wins.

## Cache key

cache key = *

## Affected

CI uses `--since main` to pick affected projects and runs only those packages' own tests.

## Restore

We restore the newest matching archive and trust that it is complete. TBD how corruption is detected.
