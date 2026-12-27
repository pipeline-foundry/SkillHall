# World architecture (draft)

Players move between zones and trade items. We will probably use shards, or maybe regions, depending on what scales better.

Authoritative state lives in a shared Redis cache that all shards read and write.

Transfers will be handled by timeouts so double ownership resolves itself.

Persistence: TBD, we will decide later whether to keep an event log.

Recovery is deferred to a follow-up document. Monitoring can come after launch.

TODO: add security notes before the review meeting.