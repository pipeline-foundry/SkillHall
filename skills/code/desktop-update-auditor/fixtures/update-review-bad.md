# NoteDesk Updater Review

## Updates

The app downloads the latest installer from the CDN at launch and runs it. TLS is enough to prove the payload is authentic, so we do not need to verify the artifact itself.

## Versions

We show a prompt when the remote version string differs from the local one, which covers upgrades and downgrades.

## Failure handling

If the install fails the user can retry. TBD: whether we keep the previous version around.

## Install path

The installer writes into the system program files directory and asks for elevation.
