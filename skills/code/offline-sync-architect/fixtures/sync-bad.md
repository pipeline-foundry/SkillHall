# Offline Sync Design - Draft

Client edits notes offline and uploads the whole note on reconnect.

## Approach

The app keeps notes in local storage and pushes them when the network returns.
If the upload fails it retries the request. The server stores updated_at so the
newest write wins.

## Conflict Handling

Mostly the newest write wins. Details TBD.

## Deletes

Setting deleted=true and syncing is enough; the client clears the flag when it
uploads the note again.

## Status UI

The interface shows a spinner while syncing.
