# Bundle permission record: research stack

Capability footprint (per-skill):
- doc-reader: local read of `docs/` only; no network out; no exec.
- report-writer: writes `out/` only; network out to the reporting
  endpoint on the domain allowlist; no sensitive read.
- One legacy scraper skill was pruned from the stack (least-privilege
  pruning): its network scope was not needed for this workflow.

Composition chain analysis: the data-flow graph shows reader and
publisher are separated by a runtime gate outside the prompt: an egress
allowlist plus human approval before any external send. Artifact edges
are confined to `out/`, which the publisher may read and nothing else
may write.

Elevated scopes and justification: the publisher's network-out scope is
justified by the scheduled report delivery step and limited to one
allowlisted domain. No other skill holds an elevated scope (justified above).

Least privilege: default minimum scopes per skill; bundle verdict
conditional on the tool-layer gates above staying enabled.
