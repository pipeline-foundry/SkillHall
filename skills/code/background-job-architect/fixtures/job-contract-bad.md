# Invoice Email Delivery Contract

## Dispatch

The API handler sends the email directly with a fire and forget call into the queue client and does not persist any record of the send. If the process dies the email is simply lost.

## Retry policy

On failure the worker sleeps and retries forever until the send succeeds. Retries use a fixed delay retry of 30 seconds.

## Timeouts

The queue has a default timeout and the worker usually finishes in time.

## Operators

If something is stuck an engineer can look at the queue. TBD how they requeue messages.
