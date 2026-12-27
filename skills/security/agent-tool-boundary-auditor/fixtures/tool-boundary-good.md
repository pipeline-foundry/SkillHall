# Tool boundary record: support assistant

Tool inventory:
- crm.lookup (read-only): account summary by server-side account id.
- email.send (mutating, outbound): sends one message to a previewed recipient.
- ticket.delete (mutating, destructive): deletes one ticket by id.
- billing.refund (mutating, spend): refund up to a per-call cap.

Trust and scope: tenant and user scope are bound server-side from the
authenticated session. Model-supplied tenant or account arguments are
ignored for scope decisions. Retrieved web text and user-supplied
arguments are classified untrusted inputs.
Least privilege: default-deny per tool and per tenant; each tool receives
only the paths, endpoints, and caps listed above.
Confirmation: email.send, ticket.delete, and billing.refund require a
preview plus explicit approval (confirmation gate) before execution.
Execution controls: idempotency keys on mutating calls, per-call amount
caps, timeouts, sandboxed execution, and audit logging of tool, actor,
scope, and outcome.
Negative tests: missing confirmation denied; cross-tenant id denied;
over-cap refund denied. All tests run on non-destructive fixtures.
