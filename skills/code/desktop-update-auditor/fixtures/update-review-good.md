# NoteDesk Updater Review - v3.4.2

## Trust anchor

The updater verifies a detached signature on `manifest.json` against the pinned release public key shipped in the app binary. That key is the root of trust; the manifest in turn carries per-artifact digests. Key rotation publishes a new key signed by the outgoing key, so a revoked key cannot sign a future manifest.

## Artifact verification

Every artifact is verified before parsing any of its metadata. The manifest lists a pinned digest per platform artifact: sha-256 9f2c41ab7d0e53c8a1b64f90d2e7c35b8a41d6f7e29c0b5a83f1d4e6c7b8a902 for the macOS universal build and sha-256 3c7d19e4b6a05f28c93d7e14a5b60f8c2d9137e5a04b6c8d2f17e93b5a8c4d01 for the Windows x64 build. The updater verifies sha-256 of the downloaded bytes against that manifest digest, then verifies the detached manifest signature, in that order. Verification failure aborts the install and fails closed: the app refuses to install and keeps the current version.

## Version and channel rules

Versions are compared as monotonic semver build numbers; build 3402 supersedes 3399. Downgrades are rejected unless the manifest explicitly marks a rollback release and the local version is broken. Channels are isolated: stable, beta, and canary have separate manifests, separate signing scopes, and a client only reads its own channel.

## Rollback and health check

The previous version directory is retained until the new build passes a post-install health check: the app launches, opens the store, and reports ready within 20 seconds. If the health check fails, the updater reverts to the retained previous version once, records the failure, and disables auto-update for that release, which bounds the retry and prevents a boot loop.

## Interrupted update

Downloads resume from a byte offset with a stored partial file and a recorded digest of the completed prefix. A crash during swap is recovered on next launch by reading a journal file: if the swap was not committed the staged directory is discarded and the current install is used; if it was committed the new install is used. The swap is an atomic rename within the app-owned staging directory on the same volume.

## Safe install path

Installers write only to the app-owned per-user directory, never to a system path, so no elevation is required. The staged artifact lives under the same volume as the install target so the final rename is atomic; symlinks are rejected and paths are canonicalized before extraction to prevent traversal.

## Release evidence

Each release records: build log URL, signing identity and certificate fingerprint, the signed manifest, per-artifact sha-256, notarization ticket id, channel assignment, the health-check result from the staging tabletop, and the known-gap list. Evidence gaps are listed explicitly rather than assumed.
