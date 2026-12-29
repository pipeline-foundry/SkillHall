# Design System Governance Specification

Component and token inventory (lifecycle matrix): stable names, lifecycle state, named owner, and consumer notes per item.

| Item | Kind | State | Owner | Consumer notes |
| :--- | :--- | :--- | :--- | :--- |
| Button | component | stable | owner: Design Systems Lead | sampled consumers: checkout, settings |
| Space-2 | token | stable | owner: Design Tokens Maintainer | 12 product areas |
| Space-sm | token | deprecated | owner: Design Tokens Maintainer | 12 product areas; 2 hard-coded 8px sites |

Lifecycle states: proposed, beta, stable, deprecated, removed.
Entry and exit criteria:
- proposed -> beta: entry criteria are a named owner and a scoped consumer set; exit criteria are docs, states, and baseline accessibility review.
- beta -> stable: entry criteria are successful use in the planned consumers and resolved accessibility findings; exit criteria are naming consistency and complete documentation.
- stable -> deprecated: entry criteria are an approved replacement and a dated deprecation window; exit criteria are all consumers migrated or covered by approved exceptions.
- deprecated -> removed: exit criteria are a clean consumer search for deprecated names and no active exceptions; do not remove until those checks pass.

Supported variant axes: emphasis (flat, raised), density (compact, default), media position (top, side); allowed combinations are fixed in the variant matrix. Reject unsupported combinations, arbitrary padding overrides, and one-off variants; route repeated bespoke demand through a named proposal.

Required documentation per item: purpose, anatomy/props or token intent, states, do/don't guidance, keyboard and screen-reader accessibility behavior, and changelog.

Change process: proposal with impact review of all consumers, version or release note, and migration path for breaking changes to stable items.

Deprecation window: 90 days minimum before removal, with space-2 as the named replacement and removal release boundary 2027-06-30.

Migration checks: consumer search for deprecated names (space-sm), scan for hard-coded 8px spacing values in spacing contexts, and visual review plus accessibility review of migrated screens with keyboard and screen-reader checks.

Exceptions: require a named owner and a concrete expiry, for example checkout migration exception, owner: Checkout Lead, expires 2027-04-15, with documented follow-up; unverified migration remains provisional.
